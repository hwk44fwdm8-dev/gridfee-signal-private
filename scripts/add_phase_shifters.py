"""Add comment-mapped JAO phase shifters to an external network, once per line.

    python scripts/add_phase_shifters.py --workbook FILE.xlsx --network DIR

The workbook and derived electrical parameters must stay outside the repository.
Lines with a positive max_shift_deg are already configured and are left unchanged.
"""

from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

import pandas as pd
from derive_desub_network import MARGIN

from gridfee.network import ZoneNetwork, jao, load_zones

ROOT = Path(__file__).resolve().parents[1]
MAPPING = ROOT / "data/networks/desub/phase_shifters.csv"


def angle_limit(unit: pd.Series) -> float | None:
    """Maximum absolute UCTE-DEF angle in degrees; None without usable taps."""
    taps = unit["taps"]
    if pd.isna(taps) or str(taps).strip() in ("", "0"):
        return None
    match = re.fullmatch(r"\s*<?\s*([+-]?\d+)\s*[;/]\s*([+-]?\d+)\s*>?\s*", str(taps))
    if match is None:
        raise ValueError(f"{unit['eic']}: invalid taps {taps!r}")
    low, high = map(int, match.groups())
    if low > high:
        raise ValueError(f"{unit['eic']}: reversed tap range")
    n = max(abs(low), abs(high))
    if n == 0:
        return None
    delta = float(unit["angle_regulation"])
    if not math.isfinite(delta) or delta <= 0:
        raise ValueError(f"{unit['eic']}: angle_regulation must be positive and finite")
    flag = str(unit["symmetrical"]).strip().lower()
    theta = float(unit["theta"])
    if flag not in ("symmetrical", "asymmetrical", "nan", "none", ""):
        raise ValueError(f"{unit['eic']}: unknown symmetrical flag {flag!r}")
    symmetric = flag == "symmetrical" or (flag != "asymmetrical" and math.isclose(theta, 90))
    if symmetric:
        angle = 2 * math.atan(n * delta / 200)
    else:
        if not math.isfinite(theta):
            raise ValueError(f"{unit['eic']}: theta must be finite")
        theta = math.radians(theta)
        angle = math.atan(n * delta * math.sin(theta) / (100 + n * delta * math.cos(theta)))
    return abs(math.degrees(angle))


def with_phase_shifters(
    lines: pd.DataFrame, units: pd.DataFrame, mapping: pd.DataFrame
) -> pd.DataFrame:
    """Return lines with mapped PSTs in series; positive existing shifts are untouched."""
    if mapping.empty:
        return lines.copy()
    if mapping["pst_eic"].duplicated().any():
        raise ValueError("mapping has duplicate pst_eic")
    units = units[units["eic"].isin(mapping["pst_eic"])]
    if lines["line_id"].duplicated().any() or units["eic"].duplicated().any():
        raise ValueError("line and transformer EICs must be unique")
    unknown_lines = sorted(set(mapping["line_id"]) - set(lines["line_id"]))
    unknown_units = sorted(set(mapping["pst_eic"]) - set(units["eic"]))
    if unknown_lines or unknown_units:
        raise ValueError(f"unknown lines {unknown_lines}; unknown PSTs {unknown_units}")
    out = lines.copy().set_index("line_id")
    if "max_shift_deg" not in out:
        out["max_shift_deg"] = float("nan")
    by_eic = units.set_index("eic", drop=False)
    for line_id, group in mapping.groupby("line_id", sort=False):
        if pd.notna(out.at[line_id, "max_shift_deg"]) and out.at[line_id, "max_shift_deg"] > 0:
            print(f"{line_id}: already configured")
            continue
        selected = []
        angles = []
        for eic in group["pst_eic"]:
            unit = by_eic.loc[eic]
            if line_id not in str(unit["comment"]):
                raise ValueError(f"{eic}: comment does not name {line_id}")
            angle = angle_limit(unit)
            if angle is None:
                print(f"Skipped {eic} {unit['name']}: no taps")
                continue
            selected.append(unit)
            angles.append(angle)
        if not selected:
            continue
        bank = pd.DataFrame(selected)
        current = bank["i_max"].fillna(bank["i_fixed"])
        for label, values in (
            ("current", current),
            ("primary_kv", bank["primary_kv"]),
            ("x", bank["x"]),
        ):
            if not values.map(lambda v: pd.notna(v) and math.isfinite(v) and v > 0).all():
                raise ValueError(f"{line_id}: {label} must be positive and finite")
        if bank["primary_kv"].nunique() != 1:
            raise ValueError(f"{line_id}: parallel units have different primary voltages")
        voltage = bank["primary_kv"].iloc[0]
        b_pst = (voltage**2 / bank["x"]).sum()
        old_b = out.at[line_id, "susceptance_mw_per_rad"]
        old_capacity = out.at[line_id, "capacity_mw"]
        out.at[line_id, "susceptance_mw_per_rad"] = 1 / (1 / old_b + 1 / b_pst)
        out.at[line_id, "capacity_mw"] = min(
            old_capacity, MARGIN * math.sqrt(3) * voltage * current.sum() / 1000
        )
        out.at[line_id, "max_shift_deg"] = min(angles)
        print(
            f"{line_id}: b {old_b:g} -> {out.at[line_id, 'susceptance_mw_per_rad']:.6f}, "
            f"capacity {old_capacity:g} -> {out.at[line_id, 'capacity_mw']:.6f}, "
            f"max_shift_deg {min(angles):.6f}"
        )
    return out.reset_index()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--network", type=Path, required=True)
    args = parser.parse_args()
    target = args.network / "lines.csv"
    mapping = pd.read_csv(MAPPING, comment="#", dtype=str)
    units = jao.read_transformers(args.workbook, german_only=False)
    pst_names = units["name"].str.contains("PST", case=False)
    for unit in units[pst_names & ~units["eic"].isin(mapping["pst_eic"])].itertuples():
        reason = (
            "no taps"
            if pd.isna(unit.taps) or str(unit.taps).strip() == "0"
            else ("not mapped: comment does not specify an unambiguous line in this network")
        )
        print(f"Skipped {unit.eic} {unit.name}: {reason}")
    try:
        lines = pd.read_csv(target, comment="#", dtype={"line_id": str})
        out = with_phase_shifters(lines, units, mapping)
        ZoneNetwork(
            zones=load_zones(args.network / "zones.csv"),
            lines=[{k: v for k, v in row.items() if pd.notna(v)} for row in out.to_dict("records")],
        )
    except ValueError as err:
        raise SystemExit(str(err)) from err
    if not out.equals(lines):
        out.to_csv(target, index=False)
    count = int((out.get("max_shift_deg", pd.Series(dtype=float)).fillna(0) > 0).sum())
    print(f"{count} PST lines -> {target}")


if __name__ == "__main__":
    main()
