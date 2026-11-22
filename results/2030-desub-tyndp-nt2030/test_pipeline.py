import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


def module(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_join(tmp_path, monkeypatch):
    for key in ["GRID", "WORK", "CONVERTER"]:
        monkeypatch.setenv(key, str(tmp_path))
    pipeline = module("pipeline")
    for i in range(30):
        piece = tmp_path / f"piece{i:02d}"
        piece.mkdir()
        index = pd.date_range("2030-01-01", periods=30, freq="h")[i : i + 1]
        signal = pd.DataFrame({"bus": [i]}, index=index)
        for stem in ["fee_signal", "fee_signal_report"]:
            signal.to_csv(piece / f"{stem}.csv")
            pd.DataFrame({"bus": ["positive" if i else "neutral"]}, index=index).to_csv(
                piece / f"{stem}_class.csv"
            )
        pd.DataFrame({"bus": [1]}, index=["line"]).to_csv(piece / "ptdf.csv")
    pipeline.join()
    signal = pd.read_csv(tmp_path / "joined/fee_signal.csv", index_col=0)
    summary = pd.read_csv(tmp_path / "joined/fee_signal_summary.csv", index_col=0)
    assert len(signal) == 30
    assert summary.loc["bus", "positive_hours"] == 29
    assert summary.loc["bus", "mean_signal"] == 14.5


def test_unexpected_failure_rejected(tmp_path, monkeypatch):
    for key in ["GRID", "WORK", "CONVERTER"]:
        monkeypatch.setenv(key, str(tmp_path))
    (tmp_path / "piece00.log").write_text("Solver infeasible\n")
    with pytest.raises(RuntimeError, match="command failed"):
        module("pipeline").validate_piece("piece00", tmp_path / "hours.csv", 1)


def test_comparison(tmp_path):
    network = tmp_path / "network"
    network.mkdir()
    pd.DataFrame({"line_id": ["line"], "capacity_mw": [10]}).to_csv(
        network / "lines.csv", index=False
    )
    index = pd.date_range("2030-01-01", periods=2, freq="h", tz="UTC")
    for stem, values, column in [
        ("fee_signal", [0, 2], "bus"),
        ("fee_signal_report", [0, 2], "report"),
        ("load_shedding_mw", [0, 3], "bus"),
        ("flows_mw", [5, 10], "line"),
        ("nodal_prices", [20, 40], "bus"),
        ("shadow_prices", [0, 2], "line"),
    ]:
        pd.DataFrame({column: values}, index=index).to_csv(tmp_path / f"{stem}.csv")
    metrics, lines, _ = module("compare").analyse(tmp_path, network)
    assert metrics["Unserved energy MWh"] == 3
    assert metrics["Mean signed signal EUR/MWh"] == 1
    assert lines.loc["line", "hours_at_limit"] == 1
    assert np.isfinite(list(metrics.values())).all()


def test_archive_split(tmp_path, monkeypatch):
    package = module("package")
    monkeypatch.setattr(package, "MAX_GIT_FILE_BYTES", 10)
    monkeypatch.setattr(package, "CHUNK_BYTES", 4)
    archive = tmp_path / "dispatch.csv.gz"
    archive.write_bytes(b"")
    package.split_archive(archive)
    assert archive.exists()
    payload = bytes(range(23))
    archive.write_bytes(payload)
    package.split_archive(archive)
    assert not archive.exists()
    parts = sorted(tmp_path.glob("dispatch.csv.gz.parts/part*"))
    assert b"".join(p.read_bytes() for p in parts) == payload
    assert all(p.stat().st_size <= 4 for p in parts)
    archive.write_bytes(payload[:11])
    package.split_archive(archive)
    parts = sorted(tmp_path.glob("dispatch.csv.gz.parts/part*"))
    assert b"".join(p.read_bytes() for p in parts) == payload[:11]
    with pytest.raises(FileNotFoundError):
        package.split_archive(archive)
