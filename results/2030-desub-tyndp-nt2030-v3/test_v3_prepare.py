import importlib.util
from pathlib import Path

import pandas as pd


def test_distribution_path_after_voltage_before_shares(tmp_path, monkeypatch):
    grid, work = tmp_path / "grid", tmp_path / "work"
    for name, path in [("GRID", grid), ("WORK", work), ("CONVERTER", tmp_path / "converter")]:
        monkeypatch.setenv(name, str(path))
    network = grid / "results/2023-desub-sector-demand/inputs/network"
    network.mkdir(parents=True)
    (network / "lines.csv").write_text("line_id\noriginal\n")
    (work / "raw2030").mkdir(parents=True)
    pd.DataFrame({"hour": pd.date_range("2030-01-01", periods=30, freq="h", tz="UTC")}).to_csv(
        work / "raw2030/smard_load_tso_2030.csv", index=False
    )
    spec = importlib.util.spec_from_file_location(
        "pipeline_v3", Path(__file__).with_name("pipeline.py")
    )
    pipeline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pipeline)
    calls = []
    monkeypatch.setattr(pipeline, "call", lambda args, **kwargs: calls.append(args))
    pipeline.prepare()
    assert Path(calls[0][1]).name == "add_voltage.py"
    assert calls[1][1] == "scripts/add_distribution_paths.py"
    assert calls[2][1] == "scripts/build_substation_load.py"
    assert calls[3][1] == "scripts/build_desub_shares.py"
    assert len(list((work / "hours").glob("*.csv"))) == 30
    assert (work / "network/lines.csv").read_bytes() == (network / "lines.csv").read_bytes()
