import argparse
import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).parent
REPO = Path("/home/ubuntu/repos/gridfee-signal-private")
OUT = ROOT / "sensitivity"


def run(task):
    name, piece = task
    margin = {"baseline": 0.7, "margin": 1.0, "gas": 0.7, "both": 1.0, "margin085": 0.85}[name]
    target = OUT / name / f"piece{piece:02}"
    target.mkdir(parents=True, exist_ok=True)
    marker = target / "execution.json"
    if marker.exists():
        previous = json.loads(marker.read_text())
        if previous["returncode"] == 0 or previous.get("outputs_complete_validation_failed"):
            return f"{name}/{piece:02} already complete"
    cmd = [
        str(REPO / ".venv/bin/gridfee"),
        "backcast",
        "--year",
        "2023",
        "--data",
        str(ROOT / "data/raw"),
        "--network",
        str(OUT / f"network_{margin:.2f}"),
    ]
    for option, filename in [
        ("population-shares", "population_shares.csv"),
        ("capacity-shares", "capacity_shares.csv"),
        ("capacity-factors", "capacity_factors_2023.csv"),
        ("generation-shares", "generation_shares.csv"),
        ("plant-efficiency", "plant_efficiency.csv"),
        ("report-zones", "report_zones.csv"),
        ("report-weights", "report_weights.csv"),
    ]:
        cmd += ["--" + option, str(ROOT / "shares" / filename)]
    cmd += [
        "--generation-costs",
        str(REPO / "data/costs/generation_costs_2023.csv"),
        "--fuel-prices",
        str(REPO / "data/costs/fuel_prices_2023.csv"),
        "--plant-window",
        "year",
        "--borders-by-tso",
        "--hours",
        str(OUT / "hours" / f"{piece:02}.csv"),
        "--out",
        str(target),
    ]
    if name in ["gas", "both"]:
        cmd += ["--cap-gas-to-observed"]
    start = time.time()
    env = os.environ | {
        "OMP_NUM_THREADS": "2",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "POLARS_MAX_THREADS": "2",
    }
    with (target / "run.log").open("w") as log:
        result = subprocess.run(
            ["/usr/bin/time", "-v", *cmd], cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT
        )
    validation_failed = (
        result.returncode == 1
        and "Error: validation failed for " in (target / "run.log").read_text()
        and all(
            (target / f"{file}.csv").exists()
            for file in [
                "dispatch_mw",
                "fee_signal",
                "flows_mw",
                "shadow_prices",
                "load_shedding_mw",
                "nodal_prices",
            ]
        )
    )
    record = {
        "command": cmd,
        "started_unix": start,
        "elapsed_seconds": time.time() - start,
        "returncode": result.returncode,
        "outputs_complete_validation_failed": validation_failed,
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True
        ).strip(),
    }
    marker.write_text(json.dumps(record, indent=2))
    if result.returncode and not validation_failed:
        raise RuntimeError(f"{name}/{piece:02} failed; see {target}/run.log")
    return (
        f"{name}/{piece:02} completed in {record['elapsed_seconds']:.1f}s; "
        f"CLI validation failed={validation_failed}"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--pieces", nargs="+", type=int, default=list(range(30)))
    p.add_argument("--workers", type=int, default=2)
    a = p.parse_args()
    # Each solve is a fresh executable, never a forked process inheriting HiGHS state.
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        futures = [pool.submit(run, (name, piece)) for name in a.runs for piece in a.pieces]
        for f in as_completed(futures):
            print(f.result(), flush=True)
