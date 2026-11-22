"""Tests for scripts/add_distribution_paths.py."""

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import add_distribution_paths  # noqa: E402
from add_distribution_paths import PATHS, with_distribution_paths  # noqa: E402

LINES = pd.DataFrame(
    {
        "line_id": ["T", "C", "other"],
        "from_zone": ["a-380", "a-220", "b-220"],
        "to_zone": ["a-220", "b-220", "c-220"],
        "susceptance_mw_per_rad": [2000.0, 6000.0, 500.0],
        "capacity_mw": [300.0, 250.0, 320.0],
        "voltage_kv": [380.0, 220.0, 220.0],
    }
)
PATH = pd.DataFrame(
    {
        "line_id": ["a-b-110"],
        "name": ["A - B (110 kV)"],
        "from_zone": ["a-380"],
        "to_zone": ["b-220"],
        "voltage_kv": [110],
        "systems": [4],
        "mw_per_system": [100],
        "parallel_to": ["T C"],
    }
)


def test_a_path_shares_the_flow_with_its_parallel_branches_by_limit():
    lines = with_distribution_paths(LINES, PATH)

    assert lines["line_id"].tolist() == ["T", "C", "other", "a-b-110"]
    path = lines.iloc[-1]
    assert (path["from_zone"], path["to_zone"]) == ("a-380", "b-220")
    assert path["capacity_mw"] == pytest.approx(280.0)  # 4 x 100 MW x 0.7
    assert path["voltage_kv"] == 110
    # T and C in series: 1 / (1/2000 + 1/6000) = 1500 MW/rad, limited by C's 250 MW
    assert path["susceptance_mw_per_rad"] == pytest.approx(1500.0 * 280.0 / 250.0)
    # both paths are at their limit at the same angle difference
    assert 280.0 / path["susceptance_mw_per_rad"] == pytest.approx(250.0 / 1500.0)
    pd.testing.assert_frame_equal(lines.iloc[:3], LINES)


def test_adding_paths_twice_changes_nothing_and_unknown_branches_are_an_error():
    once = with_distribution_paths(LINES, PATH)
    assert with_distribution_paths(once, PATH) is once

    with pytest.raises(SystemExit, match="unknown lines"):
        with_distribution_paths(LINES, PATH.assign(parallel_to="T missing"))


def test_lines_without_voltage_levels_get_none():
    lines = with_distribution_paths(LINES.drop(columns="voltage_kv"), PATH)
    assert "voltage_kv" not in lines


def test_the_paths_of_the_substation_network_join_its_buses():
    paths = pd.read_csv(PATHS, comment="#")
    buses = pd.read_csv(ROOT / "data/networks/desub/buses.csv", comment="#")
    branches = pd.read_csv(ROOT / "data/networks/desub/branches.csv", comment="#")
    connected = set(buses.loc[buses["connected"], "zone_id"])

    assert paths["line_id"].is_unique
    assert not set(paths["line_id"]) & set(branches["line_id"])
    assert set(paths["from_zone"]) | set(paths["to_zone"]) <= connected
    for path in paths.itertuples():
        assert set(path.parallel_to.split()) <= set(branches["line_id"])


def test_a_path_to_an_unknown_zone_leaves_lines_csv_untouched(tmp_path, monkeypatch):
    LINES.to_csv(tmp_path / "lines.csv", index=False)
    pd.DataFrame({"zone_id": ["a-380", "a-220", "b-220", "c-220"]}).to_csv(
        tmp_path / "zones.csv", index=False
    )
    PATH.assign(to_zone="nowhere").to_csv(tmp_path / "paths.csv", index=False)
    before = (tmp_path / "lines.csv").read_text()
    argv = ["x", "--network", str(tmp_path), "--paths", str(tmp_path / "paths.csv")]
    monkeypatch.setattr(sys, "argv", argv)

    with pytest.raises(SystemExit, match="nowhere"):
        add_distribution_paths.main()

    assert (tmp_path / "lines.csv").read_text() == before
