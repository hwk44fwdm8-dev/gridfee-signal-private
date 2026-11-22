"""Synthetic workbook and network tests for scripts/add_phase_shifters.py."""

import math
import sys
from pathlib import Path

import pandas as pd
import pytest

from gridfee.network import jao

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import add_phase_shifters as pst  # noqa: E402


def unit(eic="p1", **changes):
    values = dict.fromkeys(jao.TRANSFORMER_COLUMNS, float("nan"))
    values.update(
        name="PST synthetic",
        eic=eic,
        tso="CEPS",
        primary_kv=400.0,
        secondary_kv=400.0,
        x=20.0,
        i_max=1000.0,
        taps="-5;5",
        theta=90.0,
        symmetrical="Symmetrical",
        angle_regulation=2.0,
        comment="line L",
    )
    values.update(changes)
    return pd.Series(values)


def lines():
    return pd.DataFrame(
        [
            dict(
                line_id="L",
                from_zone="A",
                to_zone="B",
                susceptance_mw_per_rad=8000.0,
                capacity_mw=1000.0,
            )
        ]
    )


def mapping(*eics):
    return pd.DataFrame(
        [dict(pst_eic=eic, name=eic, line_id="L", basis="synthetic comment") for eic in eics],
        columns=["pst_eic", "name", "line_id", "basis"],
    )


@pytest.mark.parametrize("taps", ["-5;5", "<-5;5>", "-5/5", "-5; +5"])
def test_symmetric_tap_syntax(taps):
    assert pst.angle_limit(unit(taps=taps)) == pytest.approx(math.degrees(2 * math.atan(0.05)))


def test_asymmetric_and_theta_fallback():
    assert pst.angle_limit(unit(symmetrical="Asymmetrical", theta=60)) == pytest.approx(
        math.degrees(math.atan(10 * math.sin(math.pi / 3) / 105))
    )
    assert pst.angle_limit(unit(symmetrical=float("nan"))) == pst.angle_limit(unit())


@pytest.mark.parametrize("taps", [None, "", "0", "0;0"])
def test_missing_taps(taps):
    assert pst.angle_limit(unit(taps=taps)) is None


@pytest.mark.parametrize(
    "changes",
    [
        dict(taps="bad"),
        dict(taps="5;-5"),
        dict(angle_regulation=float("nan")),
        dict(angle_regulation=-1),
        dict(symmetrical="unknown"),
    ],
)
def test_invalid_angles_rejected(changes):
    with pytest.raises(ValueError):
        pst.angle_limit(unit(**changes))


def test_parallel_units_series_reactance_minimum_range_and_fixed_current(capsys):
    units = pd.DataFrame(
        [unit(i_max=float("nan"), i_fixed=100.0), unit("p2", x=40.0, i_max=100.0, taps="-3;3")]
    )
    result = pst.with_phase_shifters(lines(), units, mapping("p1", "p2"))
    assert result.susceptance_mw_per_rad.iloc[0] == pytest.approx(4800)
    assert result.capacity_mw.iloc[0] == pytest.approx(pst.MARGIN * math.sqrt(3) * 400 * 0.2)
    assert result.max_shift_deg.iloc[0] == pytest.approx(pst.angle_limit(units.iloc[1]))
    pd.testing.assert_frame_equal(
        result, pst.with_phase_shifters(result, units, mapping("p1", "p2"))
    )
    assert "already configured" in capsys.readouterr().out


def test_no_taps_and_empty_mapping(capsys):
    result = pst.with_phase_shifters(lines(), pd.DataFrame([unit(taps=None)]), mapping("p1"))
    assert result.max_shift_deg.isna().all()
    assert "Skipped p1 PST synthetic: no taps" in capsys.readouterr().out
    pd.testing.assert_frame_equal(
        lines(), pst.with_phase_shifters(lines(), pd.DataFrame(), mapping())
    )


def test_unmapped_duplicate_eics_do_not_affect_selection():
    units = pd.DataFrame([unit(), unit("unmapped"), unit("unmapped")])
    result = pst.with_phase_shifters(lines(), units, mapping("p1"))
    assert result.max_shift_deg.iloc[0] == pytest.approx(pst.angle_limit(unit()))


@pytest.mark.parametrize(
    "change",
    ["unknown_line", "unknown_unit", "duplicate", "comment", "current", "reactance", "voltage"],
)
def test_mapping_and_electrical_errors(change):
    mapped = mapping("p1")
    units = pd.DataFrame([unit()])
    if change == "unknown_line":
        mapped["line_id"] = "missing"
    elif change == "unknown_unit":
        mapped["pst_eic"] = "missing"
    elif change == "duplicate":
        mapped = pd.concat([mapped, mapped])
    elif change == "comment":
        units["comment"] = "unspecified"
    elif change == "current":
        units["i_max"] = float("nan")
    elif change == "reactance":
        units["x"] = -1.0
    else:
        units["primary_kv"] = float("nan")
    with pytest.raises(ValueError):
        pst.with_phase_shifters(lines(), units, mapped)


def test_cli_uses_foreign_transformers_and_is_byte_idempotent(tmp_path, monkeypatch):
    workbook = tmp_path / "synthetic.xlsx"
    units = pd.DataFrame([unit(), unit("skip", taps=None)])
    units.to_excel(workbook, sheet_name="Transformers", startrow=2, index=False, header=False)
    assert jao.read_transformers(workbook).empty
    assert len(jao.read_transformers(workbook, german_only=False)) == 2
    lines().to_csv(tmp_path / "lines.csv", index=False)
    pd.DataFrame([dict(zone_id=z, name=z, tso_zone="TenneT") for z in "AB"]).to_csv(
        tmp_path / "zones.csv", index=False
    )
    mapped = tmp_path / "mapping.csv"
    mapping("p1").to_csv(mapped, index=False)
    monkeypatch.setattr(pst, "MAPPING", mapped)
    monkeypatch.setattr(
        sys, "argv", ["add_phase_shifters", "--workbook", str(workbook), "--network", str(tmp_path)]
    )
    pst.main()
    first = (tmp_path / "lines.csv").read_bytes()
    pst.main()
    assert (tmp_path / "lines.csv").read_bytes() == first
