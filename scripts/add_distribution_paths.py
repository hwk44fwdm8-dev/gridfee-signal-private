"""Add the 110 kV paths of distribution_paths.csv to the lines.csv of the substation network.

    python scripts/add_distribution_paths.py --network <dir with zones.csv and lines.csv>

The substation network knows the 220 and 380 kV grid only. Where the transmission
grid relies on a path through the 110 kV grid (Baltic Cable's landing point, see
data/networks/desub/distribution_paths.csv), that path becomes one more line: its
limit is systems x mw_per_system x the 0.7 margin, and its susceptance is chosen so
that it shares a flow with the branches it runs parallel to in proportion to their
limits (ASSUMPTION: its reactance is not published). Running it again changes nothing.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from gridfee.network import load_network

ROOT = Path(__file__).resolve().parents[1]
PATHS = ROOT / "data/networks/desub/distribution_paths.csv"
MARGIN = 0.7  # as on every branch of the network


def with_distribution_paths(lines: pd.DataFrame, paths: pd.DataFrame) -> pd.DataFrame:
    """``lines`` with one line per row of ``paths`` that it does not hold yet."""
    by_id = lines.set_index(lines["line_id"].astype(str))
    rows = []
    for path in paths.itertuples():
        if path.line_id in by_id.index:
            continue
        missing = sorted(set(path.parallel_to.split()) - set(by_id.index))
        if missing:
            raise SystemExit(f"{path.line_id}: parallel_to names unknown lines {missing}")
        beside = by_id.loc[path.parallel_to.split()]
        # in series the reactances add up and the weakest branch sets the limit
        susceptance = 1.0 / (1.0 / beside["susceptance_mw_per_rad"]).sum()
        capacity = MARGIN * path.systems * path.mw_per_system
        rows.append(
            {
                "line_id": path.line_id,
                "from_zone": path.from_zone,
                "to_zone": path.to_zone,
                "susceptance_mw_per_rad": round(
                    susceptance * capacity / beside["capacity_mw"].min(), 1
                ),
                "capacity_mw": round(capacity, 1),
                "voltage_kv": path.voltage_kv,
            }
        )
    if not rows:
        return lines
    added = pd.DataFrame(rows)
    return pd.concat([lines, added[[c for c in added if c in lines]]], ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--network", type=Path, required=True)
    parser.add_argument("--paths", type=Path, default=PATHS)
    args = parser.parse_args()

    target = args.network / "lines.csv"
    lines = pd.read_csv(target, dtype={"line_id": str})
    paths = pd.read_csv(args.paths, comment="#")
    # checked before lines.csv is written: a path that is in the file is not added again
    zones = set(pd.read_csv(args.network / "zones.csv", comment="#")["zone_id"])
    unknown = sorted((set(paths["from_zone"]) | set(paths["to_zone"])) - zones)
    if unknown:
        raise SystemExit(
            f"{args.paths.name} names zones that {args.network} does not have: {unknown}"
        )
    out = with_distribution_paths(lines, paths)
    out.to_csv(target, index=False)
    load_network(args.network)
    print(f"{len(out) - len(lines)} paths added, {len(out)} lines -> {target}")


if __name__ == "__main__":
    main()
