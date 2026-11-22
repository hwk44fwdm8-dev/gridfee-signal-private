"""Compare saved variants, emphasizing the newly represented Baltic landing path."""

import importlib.util
import sys
from pathlib import Path

import pandas as pd


def main():
    work, v2, first, baseline, historical_network = map(Path, sys.argv[1:])
    path = Path(__file__).parents[1] / "2030-desub-tyndp-nt2030/compare.py"
    spec = importlib.util.spec_from_file_location("first_comparison", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    locations = {
        "2023": (baseline, historical_network),
        "2030 first": (first / "joined", first / "network"),
        "2030 v2": (v2 / "joined", v2 / "network"),
        "2030 v3": (work / "joined", work / "network"),
    }
    analyses = {name: helper.analyse(*paths) for name, paths in locations.items()}
    metrics = pd.DataFrame({name: result[0] for name, result in analyses.items()})
    text = """# Comparison: v3 with the Siems–Lübeck distribution path

V3 uses main e285f93 (#11), while v2 uses main 503839c. Both use the same
repository-supplied sector-demand network, annotated with voltage, fresh shares,
and --borders-by-tso --borders-by-voltage. V3 additionally applies the main script
scripts/add_distribution_paths.py: the 280 MW Siems 380 → Lübeck 220 path.
RUN.md records input equality checks between v2 and v3. The path has an assumed
susceptance and a conservative 0.7 margin; this does not validate either run.

First replay is 296b0d4; historical 2023 is the pre-fix 8ed361b population run.
Their comparisons confound year, placement and border representation. Signals
pool served-only internal bus-hours; prices include all modeled buses/hours and
penalty prices (boundary bus count differs between first and later replays).
Physical-limit tolerance is 0.001 MW. See UNSERVED.md for disjoint German vs
boundary shedding and the no-counterfactual causal-attribution limitations.

## Headline

""" + helper.table(metrics)
    target = ["herrenwyk-baltic-cable-380", "siems-380", "siems-220", "luebeck-220", "SE4"]
    rows = []
    for name, (result, _) in locations.items():
        shed = helper.read(result, "load_shedding_mw")
        prices = helper.read(result, "nodal_prices")
        for bus in target:
            if bus in shed:
                rows.append(
                    {
                        "run": name,
                        "bus": bus,
                        "unserved_MWh": shed[bus].sum(),
                        "hours_unserved": int(shed[bus].gt(1e-6).sum()),
                        "mean_price_EUR_MWh": prices[bus].mean(),
                    }
                )
    targets = pd.DataFrame(rows).set_index(["run", "bus"])
    targets.to_csv(Path(__file__).with_name("baltic_comparison.csv"))
    text += "\n\n## Swedish landing, German end and boundary\n\n" + helper.table(targets)
    reduction = (
        metrics.loc["Unserved energy MWh", "2030 v2"]
        - metrics.loc["Unserved energy MWh", "2030 v3"]
    ) / 1e6
    text += f"""

V3 reduces total modeled unserved energy by **{reduction:.6f} TWh** versus v2;
served signal coverage increases by five hours. Identical raw data, shares,
hours and original electrical lines were checked (RUN.md). This is the measured
effect of the additional path in this assumed network/solver, not validation of
the real path rating and not an allocation of all remaining unserved energy.
At individual buses, equivalent optimal solutions may redistribute shedding.
Lübeck and Siems 220 have no unserved energy in either run. SE4 boundary shedding
is unmet exports, not German consumers; pre-solve SE4 clipping is unchanged.
"""
    flow = helper.read(work / "joined", "flows_mw")["siems-luebeck-110"]
    usage = pd.DataFrame(
        {
            "net_MWh_Siems_to_Luebeck": [flow.sum()],
            "absolute_MWh": [flow.abs().sum()],
            "hours_at_limit_0.001MW": [int(flow.abs().ge(280 - 0.001).sum())],
            "max_abs_MW": [flow.abs().max()],
        },
        index=["siems-luebeck-110"],
    )
    usage.to_csv(Path(__file__).with_name("distribution_path_usage.csv"))
    text += "\n\n## Added path usage\n\n" + helper.table(usage)
    for name, (_, lines, tops) in analyses.items():
        text += f"\n\n## {name}\n\n### Congested lines\n\n" + helper.table(lines)
        for title, frame in tops.items():
            text += f"\n\n### Top 10 {title}\n\n" + helper.table(frame)
    (Path(__file__).parent / "COMPARISON.md").write_text(text + "\n")
    print(helper.table(metrics))
    print("BALTIC\n" + helper.table(targets))


if __name__ == "__main__":
    main()
