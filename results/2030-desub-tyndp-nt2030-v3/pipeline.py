"""Reproduce the private replay; all intermediate state stays under WORK."""

import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

GRID = Path(os.environ["GRID"])
WORK = Path(os.environ["WORK"])
CONVERTER = Path(os.environ["CONVERTER"])
SOURCE = Path(os.environ.get("SOURCE", str(Path.home() / "work/desub2030")))
PYTHON = GRID / ".venv/bin/python"
SHARES = WORK / "shares"


def call(args, **kwargs):
    subprocess.run([str(a) for a in args], check=True, **kwargs)


def prepare():
    WORK.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        GRID / "results/2023-desub-sector-demand/inputs/network",
        WORK / "network",
        dirs_exist_ok=True,
    )
    call([PYTHON, Path(__file__).with_name("add_voltage.py"), WORK / "network/lines.csv"], cwd=GRID)
    call([PYTHON, "scripts/add_distribution_paths.py", "--network", WORK / "network"], cwd=GRID)
    call([PYTHON, "scripts/build_substation_load.py", "--out", WORK / "load_shares.csv"], cwd=GRID)
    call(
        [
            PYTHON,
            "scripts/build_desub_shares.py",
            "--network",
            WORK / "network",
            "--out",
            SHARES,
            "--load-shares",
            WORK / "load_shares.csv",
        ],
        cwd=GRID,
    )
    tyndp = Path(os.environ.get("TYNDP", str(Path.home() / "work/tyndp2024")))
    market_name = "MMStandardOutputFile_NT2030_Plexos_CY2009_2.5_v40.xlsx"
    call(
        [
            PYTHON,
            CONVERTER / "scripts/build_tyndp_inputs.py",
            "--market",
            tyndp / market_name / market_name,
            "--plants",
            tyndp / "selected/PEMMDB2/2030/PEMMDB_DE00_NationalTrends_2030.xlsx",
            "--raw",
            SOURCE / "raw2023",
            "--scenario",
            "NT",
            "--year",
            "2030",
            "--climate-year",
            "2009",
            "--out",
            WORK / "raw2030",
        ],
        cwd=CONVERTER,
        env={**os.environ, "PYTHONPATH": str(CONVERTER / "src")},
    )
    hours = pd.read_csv(WORK / "raw2030/smard_load_tso_2030.csv", usecols=[0]).iloc[:, 0]
    (WORK / "hours").mkdir(exist_ok=True)
    for i, part in enumerate(np.array_split(hours, 30)):
        pd.DataFrame({"hour": part}).to_csv(WORK / f"hours/{i:02d}.csv", index=False)
    print(
        "Prepared 30 consecutive pieces:", [len(p) for p in np.array_split(hours, 30)], flush=True
    )


def piece(i, year=2030):
    name = f"piece{i:02d}" if year == 2030 else "winter2023"
    hours = WORK / f"hours/{i:02d}.csv"
    if year == 2023:
        pd.Series(
            pd.date_range("2023-01-01", periods=292, freq="h", tz="Europe/Berlin"), name="hour"
        ).to_csv(WORK / "winter2023-hours.csv", index=False)
        hours = WORK / "winter2023-hours.csv"
    costs = CONVERTER if year == 2030 else GRID
    raw = WORK / "raw2030" if year == 2030 else SOURCE / "raw2023"
    args = [
        "/usr/bin/time",
        "-v",
        "-o",
        WORK / f"{name}.time",
        GRID / ".venv/bin/gridfee",
        "backcast",
        "--year",
        str(year),
        "--data",
        raw,
        "--network",
        WORK / "network",
        "--population-shares",
        SHARES / "population_shares.csv",
        "--capacity-shares",
        SHARES / "capacity_shares.csv",
        "--generation-shares",
        SHARES / "generation_shares.csv",
        "--generation-costs",
        costs / f"data/costs/generation_costs_{year}.csv",
        "--plant-efficiency",
        SHARES / "plant_efficiency.csv",
        "--fuel-prices",
        costs / f"data/costs/fuel_prices_{year}.csv",
        "--plant-window",
        "year",
        "--borders-by-tso",
        "--borders-by-voltage",
        "--hours",
        hours,
        "--report-zones",
        SHARES / "report_zones.csv",
        "--report-weights",
        SHARES / "report_weights.csv",
        "--out",
        WORK / name,
    ]
    (WORK / f"{name}.command.json").write_text(json.dumps([str(a) for a in args], indent=2) + "\n")
    with (WORK / f"{name}.log").open("w") as log:
        process = subprocess.run(
            [str(a) for a in args],
            cwd=GRID,
            stdout=log,
            stderr=subprocess.STDOUT,
            env={**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"},
        )
    validate_piece(name, hours, process.returncode)


def validate_piece(name, hours, returncode):
    text = (WORK / f"{name}.log").read_text()
    if returncode and not (returncode == 1 and "Error: validation failed for " in text):
        raise RuntimeError(f"{name}: command failed with {returncode}; inspect its log")
    expected = pd.to_datetime(pd.read_csv(hours).iloc[:, 0], utc=True)
    for stem in ["flows_mw", "nodal_prices", "dispatch_mw", "shadow_prices", "load_shedding_mw"]:
        frame = pd.read_csv(WORK / name / f"{stem}.csv", index_col=0)
        assert pd.DatetimeIndex(expected).equals(pd.to_datetime(frame.index, utc=True)), (
            name,
            stem,
        )
        assert np.isfinite(frame.to_numpy()).all(), (name, stem)
    (WORK / f"{name}.status.json").write_text(
        json.dumps(
            {
                "exit_code": returncode,
                "solved_hours": len(expected),
                "validation_only_failure": bool(returncode),
            },
            indent=2,
        )
        + "\n"
    )
    print(
        f"{name}: {len(expected)} finite solved hours; exit {returncode} "
        "(validation-only if nonzero)",
        flush=True,
    )


def join():
    out = WORK / "joined"
    out.mkdir(exist_ok=True)
    pieces = [WORK / f"piece{i:02d}" for i in range(30)]
    static = {"ptdf.csv", "clipped_exchange.csv", "skipped_hours.csv"}
    names = {p.name for p in pieces[0].glob("*.csv")} - {"validation.csv"}
    for name in sorted(names):
        if name.endswith("_summary.csv"):
            continue
        if name in static:
            original = (pieces[0] / name).read_bytes()
            assert all((p / name).read_bytes() == original for p in pieces)
            shutil.copy2(pieces[0] / name, out / name)
        else:
            frames = [pd.read_csv(p / name, index_col=0) for p in pieces]
            frame = pd.concat(frames)
            assert frame.index.is_unique, name
            frame.to_csv(out / name)
    for stem in ["fee_signal", "fee_signal_report"]:
        signal = pd.read_csv(out / f"{stem}.csv", index_col=0)
        labels = pd.read_csv(out / f"{stem}_class.csv", index_col=0)
        summary = pd.DataFrame(
            {
                **{
                    f"{label}_hours": labels.eq(label).sum()
                    for label in ["positive", "negative", "neutral"]
                },
                "mean_signal": signal.mean(),
            }
        )
        summary.rename_axis("zone_id").to_csv(out / f"{stem}_summary.csv")
    shutil.copy2(Path(__file__).with_name("run.sh"), out / "run_piece.sh")
    print("Joined", len(pieces), "pieces to", out, flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode in {"all", "prepare"}:
        prepare()
    if mode in {"all", "first"}:
        piece(0)
    if mode in {"all", "remaining"}:
        with concurrent.futures.ThreadPoolExecutor(
            max_workers=int(os.environ.get("JOBS", "3"))
        ) as pool:
            list(pool.map(piece, range(1, 30)))
    if mode in {"all", "join"}:
        join()
    if mode == "winter":
        piece(0, 2023)
