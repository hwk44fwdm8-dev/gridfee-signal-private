"""Compare replay results with the supplied historical population backcast."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def read(path, name):
    frame = pd.read_csv(path / f"{name}.csv", index_col=0)
    frame.index = pd.to_datetime(frame.index, utc=True)
    return frame


def table(frame):
    def fmt(value):
        return f"{value:,.4f}" if isinstance(value, (float, np.floating)) else str(value)

    rows = [[str(i), *[fmt(v) for v in row]] for i, row in frame.iterrows()]
    cols = [frame.index.name or "Metric", *map(str, frame.columns)]
    return "\n".join(
        [
            "| " + " | ".join(cols) + " |",
            "| " + " | ".join(["---"] * len(cols)) + " |",
            *["| " + " | ".join(row) + " |" for row in rows],
        ]
    )


def analyse(path, network):
    signal = read(path, "fee_signal")
    values = signal.to_numpy().ravel()
    shed = read(path, "load_shedding_mw")
    flow = read(path, "flows_mw")
    capacities = pd.read_csv(network / "lines.csv", comment="#").set_index("line_id").capacity_mw
    full = flow.abs().ge(capacities.reindex(flow.columns) - 1e-3)
    prices = read(path, "nodal_prices").to_numpy().ravel()
    priced = read(path, "shadow_prices").abs().gt(1e-6)
    metrics = {
        "Solved hours": len(flow),
        "Signal hours (served only)": len(signal),
        "Hours with any nonzero signal (>1e-6 EUR/MWh)": int(
            signal.abs().gt(1e-6).any(axis=1).sum()
        ),
        "Mean signed signal EUR/MWh": float(values.mean()),
        "Mean absolute signal EUR/MWh": float(np.abs(values).mean()),
        **{f"Signal p{q} EUR/MWh": float(np.percentile(values, q)) for q in [1, 5, 50, 95, 99]},
        "Unserved-load hours (>1e-6 MW total)": int(shed.sum(axis=1).gt(1e-6).sum()),
        "Unserved energy MWh": float(shed.sum().sum()),
        "Hours with >=1 line at limit (1e-3 MW tolerance)": int(full.any(axis=1).sum()),
        "Hours with >=1 priced constraint (>1e-6)": int(priced.any(axis=1).sum()),
        "Mean nodal price EUR/MWh (all buses/hours)": float(prices.mean()),
        **{
            f"Nodal price p{q} EUR/MWh": float(np.percentile(prices, q)) for q in [1, 5, 50, 95, 99]
        },
        "Minimum nodal price EUR/MWh": float(prices.min()),
        "Maximum nodal price EUR/MWh": float(prices.max()),
    }
    lines = (
        pd.DataFrame({"hours_at_limit": full.sum(), "priced_hours": priced.sum()})
        .sort_values(["hours_at_limit", "priced_hours"], ascending=False)
        .head(10)
    )
    tops = {
        "Substation buses": signal.mean().nlargest(10).to_frame("mean_signal_EUR_MWh"),
        "Report zones": read(path, "fee_signal_report")
        .mean()
        .nlargest(10)
        .to_frame("mean_signal_EUR_MWh"),
    }
    return metrics, lines, tops


def main():
    work = Path(sys.argv[1])
    baseline = Path(sys.argv[2])
    target = Path(sys.argv[3])
    results = {
        "2023 baseline": analyse(baseline, work / "network"),
        "2030 NT replay": analyse(work / "joined", work / "network"),
    }
    metrics = pd.DataFrame({label: row[0] for label, row in results.items()})
    text = """# 2030 NT replay versus 2023 population backcast

**Indicative only until the 2023 backcast is validated.** This is not a clean year-only comparison.
The supplied 2023 baseline ran solver commit `8ed361b` with the capacity-table overlay from
`568500b` (per its command notes), pre-fix placement, and 2023 weather capacity factors.
2030 ran grid commit `296b0d44d83d7a8b19aa445028bcac707c445f46`, including PR #3
(Neurath F/G to Rommerskirchen and load split across voltage levels) and PR #1
(industry placement data), without weather capacity factors. The command remains
population-load based; PR #1's sector-demand industry allocation is **not activated**
because no `--sector-demand` flag is added. Plant-to-380-kV and eGon-110-kV fixes are not included.
Differences mix scenario, costs, weather treatment, placement and coverage (2023 has 8,756
solved hours; 2030 has 8,736 fixed-CET hours ending December 30).

Signals are signed EUR/MWh across internal substation voltage buses, equally weighted
over available bus-hours; served hours only. Top lists rank largest signed mean, not
absolute values. Report zones use the CLI's supplied population weights. A physical
line is at limit when abs(flow) >= capacity - 0.001 MW; counts include unserved hours
and boundary branches, unlike viewer congestion charts restricted to signal hours.
Nodal-price statistics include all modeled buses and solved hours, including unserved
hours and penalty prices. Energy is MW summed over one-hour snapshots.

## Headline comparison

""" + table(metrics)
    for label, (_, lines, tops) in results.items():
        text += f"\n\n## {label}\n"
        for name, top in tops.items():
            text += f"\n### Top 10 {name.lower()} by mean signal\n\n" + table(top)
        text += "\n\n### Most congested lines (physical limit hours)\n\n" + table(lines)
    winter = work / "winter2023"
    if winter.exists():
        winter_result = analyse(winter, work / "network")
        first_result = analyse(work / "piece00", work / "network")
        text += (
            "\n\n## Same-grid winter diagnostic\n\n"
            "First 292 hours, each year, on the same new grid placement and with no "
            "capacity factors in either run. This isolates neither weather nor scenario: "
            "native 2023 series and 2030 CY2009 dispatch still differ. "
            "Historical 2023 fuel costs are used for 2023.\n\n"
        )
        text += table(
            pd.DataFrame(
                {"2023 new-grid winter": winter_result[0], "2030 new-grid winter": first_result[0]}
            )
        )
    target.write_text(text + "\n")
    print(table(metrics))
    (work / "comparison_metrics.json").write_text(
        json.dumps({label: row[0] for label, row in results.items()}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
