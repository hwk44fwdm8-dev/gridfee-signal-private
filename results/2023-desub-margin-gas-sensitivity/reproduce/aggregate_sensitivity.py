"""Aggregate private OPF pieces; no model inputs or plant mappings are changed."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from gridfee.validation.redispatch import hourly_redispatch, read_redispatch

ROOT = Path(__file__).resolve().parent
REPO = Path("/home/ubuntu/repos/gridfee-signal-private")
OUT = ROOT / "sensitivity"
FUELS = ("gas", "hard_coal", "lignite", "nuclear")


def read(path):
    x = pd.read_csv(path, index_col=0)
    x.index = pd.to_datetime(x.index, utc=True)
    assert x.index.is_unique and np.isfinite(x.to_numpy()).all(), path
    return x.sort_index()


def describe(a):
    a = np.asarray(a).ravel()
    return {
        k: float(v)
        for k, v in zip(
            ["min", "p5", "p50", "p90", "p95", "p99", "max", "mean", "std_population"],
            [*np.quantile(a, [0, 0.05, 0.5, 0.9, 0.95, 0.99, 1]), a.mean(), a.std(ddof=0)],
            strict=True,
        )
    }


def spatial(s):
    means = s.mean()
    return describe(means) | {
        "span": float(means.max() - means.min()),
        "p95_minus_p5": float(means.quantile(0.95) - means.quantile(0.05)),
    }


def generation(path):
    first = pd.read_csv(path, nrows=0).columns[0]
    frames = []
    for block in pd.read_csv(
        path,
        index_col=0,
        chunksize=500,
        usecols=lambda c: c == first or c.startswith(tuple(f"{f}:" for f in FUELS)),
    ):
        block.index = pd.to_datetime(block.index, utc=True)
        frames.append(pd.DataFrame({f: block.filter(like=f"{f}:").sum(axis=1) for f in FUELS}))
    return pd.concat(frames).sort_index()


def plant_gap(s, redispatch_hourly, injection):
    ss = s[injection].rename(columns=lambda bus: bus.rsplit("-", 1)[0])
    assert ss.columns.is_unique
    h = redispatch_hourly.reindex(s.index, fill_value=0)
    weighted, energies = {}, {}
    for direction in [-1, 1]:
        energy = h.xs(direction, level="direction", axis=1).reindex(
            columns=ss.columns, fill_value=0
        )
        energies[direction] = energy.sum(axis=1)
        weighted[direction] = (energy * ss).sum(axis=1) / energies[direction].replace(0, np.nan)
    gap = (weighted[-1] - weighted[1]).dropna()
    metrics = {
        "hours": len(gap),
        "down_minus_up_gap": describe(gap),
        "down_mwh": float(energies[-1].sum()),
        "up_mwh": float(energies[1].sum()),
        "separate_energy_weighted_gap": float(
            (weighted[-1] * energies[-1]).sum() / energies[-1].sum()
            - (weighted[1] * energies[1]).sum() / energies[1].sum()
        ),
    }
    return metrics, gap


def aggregate(name, injection, obs, observed_gas, redispatch_hourly):
    target = OUT / "summary" / name
    target.mkdir(parents=True, exist_ok=True)
    if name == "baseline":
        folders = [ROOT / "joined"]
    else:
        folders = [OUT / name / f"piece{i:02}" for i in range(30)]
        for d in folders:
            record = json.loads((d / "execution.json").read_text())
            assert record["returncode"] == 0 or record["outputs_complete_validation_failed"], d
    signals, prices, rent_hourly, shedding, dispatch = [], [], [], [], []
    zones = pd.read_csv(ROOT / "network/zones.csv").set_index("zone_id")
    internal = zones.index[zones.kind == "internal"]
    lines = pd.read_csv(ROOT / "network/lines.csv").set_index("line_id")
    border = ~(lines.from_zone.isin(internal) & lines.to_zone.isin(internal))
    for d in folders:
        s = read(d / "fee_signal.csv")
        p = read(d / "nodal_prices.csv")[internal]
        f, mu = read(d / "flows_mw.csv"), read(d / "shadow_prices.csv")
        shed = read(d / "load_shedding_mw.csv")
        assert p.index.equals(f.index) and p.index.equals(mu.index) and p.index.equals(shed.index)
        assert set(s.columns) == set(internal)
        assert s.index.equals(p.index[shed.sum(axis=1) <= 0.001])
        r = f.abs() * mu.abs()
        rent_hourly.append(
            pd.DataFrame(
                {
                    "total": r.sum(axis=1),
                    "internal": r.loc[:, ~border].sum(axis=1),
                    "border": r.loc[:, border].sum(axis=1),
                }
            )
        )
        signals.append(s)
        prices.append(p)
        shedding.append(
            pd.DataFrame({"total_mw": shed.sum(axis=1), "german_mw": shed[internal].sum(axis=1)})
        )
        dispatch.append(generation(d / "dispatch_mw.csv"))
    s, p, r, shed, gen = [
        pd.concat(x).sort_index() for x in [signals, prices, rent_hourly, shedding, dispatch]
    ]
    assert all(x.index.is_unique for x in [s, p, r, shed, gen])
    assert len(p) == 8756 and gen.index.equals(p.index)
    bad = shed.total_mw > 0.001
    assert s.index.equals(p.index[~bad])
    observed_gas = observed_gas.loc[p.index]
    gap_metrics, gap = plant_gap(s, redispatch_hourly, injection)
    per = pd.DataFrame(
        {
            "mean": s.mean(),
            "mean_abs": s.abs().mean(),
            "positive_population_bus": s.columns.isin(injection),
        }
    )
    per.to_csv(target / "per_bus_means.csv")
    gap.to_csv(target / "plant_gap_by_hour.csv", header=["down_minus_up_eur_mwh"])
    hourly = pd.concat([r.add_suffix("_rent_eur"), shed, gen.add_suffix("_mw")], axis=1)
    hourly["equal_bus_price_eur_mwh"] = p.mean(axis=1)
    hourly["hourly_nodal_spread_eur_mwh"] = p.max(axis=1) - p.min(axis=1)
    hourly["smard_eur_mwh"] = obs.loc[p.index]
    hourly["observed_gas_mw"] = observed_gas
    hourly.to_csv(target / "hourly.csv")
    s.to_csv(target / "fee_signal.csv.gz", compression="gzip")
    metrics = {
        "solved_hours": len(p),
        "signal_hours": len(s),
        "german_buses": len(s.columns),
        "substations_with_positive_population": len(injection),
        "spatial_year_means": spatial(s),
        "injection_bus_year_means": spatial(s[injection]),
        "absolute_signal": describe(s.abs()),
        "plant_signal": gap_metrics,
        "unserved_hours": int(bad.sum()),
        "unserved_gwh": float(shed.total_mw.sum() / 1000),
        "german_unserved_gwh": float(shed.german_mw.sum() / 1000),
        "dispatch_twh": (gen.sum() / 1e6).to_dict(),
        "observed_gas_twh_solved": float(observed_gas.sum() / 1e6),
        "maximum_gas_cap_excess_mw": float((gen.gas - observed_gas).max()),
        "hours_gas_below_observed": int((gen.gas < observed_gas - 0.001).sum()),
        "rent_eur": {},
        "prices_eur_mwh": {},
    }
    for label, mask in [("all", np.ones(len(p), dtype=bool)), ("served", ~bad), ("unserved", bad)]:
        metrics["rent_eur"][label] = r.loc[mask].sum().to_dict()
        metrics["prices_eur_mwh"][label] = {
            "equal_bus_mean": float(p.loc[mask].to_numpy().mean()),
            "smard_mean": float(obs.loc[p.index[mask]].mean()),
            "hourly_nodal_spread": describe((p.max(axis=1) - p.min(axis=1)).loc[mask]),
        }
    metrics["prices_eur_mwh"]["served"]["fee_reference_mean"] = float(
        (p.loc[s.index] + s).to_numpy().mean()
    )
    metrics["reference_identity_max_error"] = float(
        (p.loc[s.index] + s).sub((p.loc[s.index] + s).mean(axis=1), axis=0).abs().to_numpy().max()
    )
    (target / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(name, "aggregation complete", flush=True)
    return metrics


def compare(names, metrics, redispatch_hourly, injection):
    folders = {n: OUT / "summary" / n for n in names}
    signals = {n: read(d / "fee_signal.csv.gz") for n, d in folders.items()}
    common = signals[names[0]].index
    for s in signals.values():
        common = common.intersection(s.index)
    common_metrics = {}
    for n, s in signals.items():
        gap, _ = plant_gap(s.loc[common], redispatch_hourly, injection)
        common_metrics[n] = {
            "hours": len(common),
            "spatial_year_means": spatial(s.loc[common]),
            "absolute_signal": describe(s.loc[common].abs()),
            "plant_signal": gap,
        }
    (OUT / "summary/common_hours.json").write_text(json.dumps(common_metrics, indent=2))
    base_hourly = read(folders["baseline"] / "hourly.csv")
    for n, d in folders.items():
        h = read(d / "hourly.csv")
        metrics[n]["new_shedding_hours_vs_baseline"] = int(
            ((h.total_mw > 0.001) & (base_hourly.total_mw <= 0.001)).sum()
        )
        metrics[n]["resolved_shedding_hours_vs_baseline"] = int(
            ((h.total_mw <= 0.001) & (base_hourly.total_mw > 0.001)).sum()
        )
        metrics[n]["net_shedding_hours_vs_baseline"] = (
            metrics[n]["unserved_hours"] - metrics["baseline"]["unserved_hours"]
        )
        if n in ["gas", "both"]:
            reference = "baseline" if n == "gas" else "margin"
            prior = read(folders[reference] / "hourly.csv")
            metrics[n]["gas_cap_shedding_effect"] = {
                "reference": reference,
                "new_hours": int(((h.total_mw > 0.001) & (prior.total_mw <= 0.001)).sum()),
                "resolved_hours": int(((h.total_mw <= 0.001) & (prior.total_mw > 0.001)).sum()),
                "net_hours": int((h.total_mw > 0.001).sum() - (prior.total_mw > 0.001).sum()),
                "extra_gwh": float((h.total_mw.sum() - prior.total_mw.sum()) / 1000),
            }
    attribution = {}
    measures = {
        "spatial_span": (35.0, {n: m["spatial_year_means"]["span"] for n, m in metrics.items()}),
        "congestion_rent_eur": (
            3.3e9,
            {n: m["rent_eur"]["all"]["total"] for n, m in metrics.items()},
        ),
        "common_hour_spatial_span": (
            35.0,
            {n: m["spatial_year_means"]["span"] for n, m in common_metrics.items()},
        ),
    }
    for label, (benchmark, values) in measures.items():
        v0, va, vb, vab = [values[n] for n in ["baseline", "margin", "gas", "both"]]
        excess = v0 - benchmark
        reductions = {
            "A_alone": v0 - va,
            "B_alone": v0 - vb,
            "both": v0 - vab,
            "A_shapley": 0.5 * ((v0 - va) + (vb - vab)),
            "B_shapley": 0.5 * ((v0 - vb) + (va - vab)),
            "interaction_removal": va + vb - vab - v0,
        }
        assert np.isclose(reductions["A_shapley"] + reductions["B_shapley"], reductions["both"])
        attribution[label] = {
            "benchmark": benchmark,
            "baseline_excess": excess,
            "values": values,
            "reductions": reductions,
            "share_of_excess_removed": {k: v / excess for k, v in reductions.items()},
        }
    (OUT / "summary/attribution.json").write_text(json.dumps(attribution, indent=2))
    (OUT / "summary/all_metrics.json").write_text(json.dumps(metrics, indent=2))
    return attribution


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", nargs="+", default=["baseline", "margin", "gas", "both"])
    parser.add_argument("--compare-only", action="store_true")
    args = parser.parse_args()
    injection = pd.read_csv(ROOT / "shares/population_shares.csv").query("share>0").zone_id.tolist()
    plants = pd.read_csv(REPO / "data/redispatch/plants_2023.csv", comment="#").set_index("plant")
    measures = read_redispatch(ROOT / "joined/redispatch_2023_raw.csv")
    measures = measures[measures.reason == "Strombedingter Redispatch"].join(
        plants[["substation_id"]], on="plant"
    )
    substations = [x.rsplit("-", 1)[0] for x in injection]
    located = measures[measures.substation_id.isin(substations)]
    redispatch_hourly = hourly_redispatch(located, by="substation_id")
    obs = read(ROOT / "smard_price_2023.csv").iloc[:, 0]
    gas = read(ROOT / "data/raw/smard_generation_de_2023.csv").gas
    metrics = {}
    for n in args.runs:
        if args.compare_only:
            metrics[n] = json.loads((OUT / "summary" / n / "metrics.json").read_text())
        else:
            metrics[n] = aggregate(n, injection, obs, gas, redispatch_hourly)
    if {"baseline", "margin", "gas", "both"} <= metrics.keys():
        compare(args.runs, metrics, redispatch_hourly, injection)
    print(
        json.dumps(
            {
                n: {
                    "span": m["spatial_year_means"]["span"],
                    "rent_bn": m["rent_eur"]["all"]["total"] / 1e9,
                    "gas_twh": m["dispatch_twh"]["gas"],
                }
                for n, m in metrics.items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
