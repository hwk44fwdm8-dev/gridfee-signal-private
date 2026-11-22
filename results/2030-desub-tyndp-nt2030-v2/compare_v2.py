"""Compare existing v2, first replay and historical result tables without solves."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd


def main():
    work, first, baseline, network2023 = map(Path, sys.argv[1:])
    helper = Path(__file__).parents[1] / "2030-desub-tyndp-nt2030/compare.py"
    spec = importlib.util.spec_from_file_location("first_compare", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    analyses = {
        "2023 baseline": module.analyse(baseline, network2023),
        "2030 first": module.analyse(first / "joined", first / "network"),
        "2030 v2": module.analyse(work / "joined", work / "network"),
    }
    metrics = pd.DataFrame({name: result[0] for name, result in analyses.items()})
    text = """# Comparison: 2030 v2 vs first replay and 2023

V2 uses private main `503839c` (#1 #3 #5 #7 #8), fresh population/plant shares
and TSO+voltage-split borders, with the repository's sector-demand result network
annotated by add_voltage.py. First replay uses `296b0d4` (#1 #3), the supplied
network and TSO-only borders. 2023 is the supplied `8ed361b` pre-fix population
baseline with its capacity overlay. Several changes occur together: this is NOT
an isolated test of voltage splitting or a year-only comparison. No 2023 rerun
was made on v2; winter2023 in UNSERVED.md is the earlier 296b0d4 diagnostic.

Signal statistics pool internal bus-hours on served-only snapshots; nodal prices
include penalty/unserved hours. Physical line limits use 0.001 MW tolerance and
include boundary branches and all solved hours. Published replay has 8,736 hours,
fixed CET, ends December 30. Source 2023 has 8,756 solved hours. Boundary shedding
is unmet modeled export, not German consumer demand (see UNSERVED.md).

## Headline

""" + module.table(metrics)
    for label, (_, lines, tops) in analyses.items():
        text += f"\n\n## {label}\n\n### Most congested lines\n\n" + module.table(lines)
        for title, frame in tops.items():
            text += f"\n\n### Top 10 {title}\n\n" + module.table(frame)
    (Path(__file__).parent / "COMPARISON.md").write_text(text + "\n")
    print(module.table(metrics))


if __name__ == "__main__":
    main()
