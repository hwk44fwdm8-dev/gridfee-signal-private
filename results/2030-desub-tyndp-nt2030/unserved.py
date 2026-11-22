"""Diagnose saved outputs using reconstructed inputs, without running an optimizer."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from gridfee import backcast as bc
from gridfee.data import smard
from gridfee.injections import build_historical_injections, read_shares
from gridfee.network import load_network


def read(path, name):
    frame = pd.read_csv(path / f"{name}.csv", index_col=0)
    frame.index = pd.to_datetime(frame.index, utc=True)
    return frame


def table(frame):
    columns = [frame.index.name or "item", *frame.columns]
    rows = [
        "| " + " | ".join(map(str, columns)) + " |",
        "| " + " | ".join(["---"] * len(columns)) + " |",
    ]
    for key, row in frame.iterrows():
        values = [f"{v:,.3f}" if isinstance(v, (float, np.floating)) else str(v) for v in row]
        rows.append("| " + " | ".join([str(key), *values]) + " |")
    return "\n".join(rows)


def bucket(values, shed):
    if not values.index.equals(shed.index):
        raise ValueError("bucket inputs must share timestamps")
    groups = (
        pd.qcut(values, 5, duplicates="drop")
        if values.nunique() > 1
        else pd.Series("all", index=values.index)
    )
    return (
        pd.DataFrame(
            {"value": values, "unserved_MWh": shed, "hours_unserved": shed.gt(1e-6).astype(int)}
        )
        .groupby(groups, observed=True)
        .agg(
            hours=("value", "size"),
            level_min_MW=("value", "min"),
            level_max_MW=("value", "max"),
            unserved_MWh=("unserved_MWh", "sum"),
            hours_unserved=("hours_unserved", "sum"),
        )
    )


def reconstruct(args):
    raw = args.work / "raw2030"
    shares = args.work / "shares"
    physical = smard.read_table(raw, "physical_flows_tso", 2030)
    network = bc.split_borders_by_tso(load_network(args.work / "network"), physical)
    if args.voltage:
        network = bc.split_borders_by_voltage(network)
    internal = [z for z in network.zones if z.kind == "internal"]
    zonal = build_historical_injections(
        internal,
        smard.read_table(raw, "load_tso", 2030),
        {tech: smard.read_table(raw, f"{tech}_tso", 2030) for tech in smard.TSO_RES_FILTERS},
        read_shares(shares / "population_shares.csv"),
        read_shares(shares / "capacity_shares.csv", "technology"),
    )
    plants = bc.PlantCosts(
        bc.read_cost_parameters(args.converter / "data/costs/generation_costs_2030.csv"),
        bc.read_plant_efficiency(shares / "plant_efficiency.csv"),
        bc.read_fuel_prices(args.converter / "data/costs/fuel_prices_2030.csv"),
        "year",
    )
    inputs = bc.build_backcast_inputs(
        network,
        zonal,
        smard.read_table(raw, "generation_de", 2030),
        physical,
        generation_shares=bc.read_generation_shares(shares / "generation_shares.csv"),
        plant_costs=plants,
    )
    return network, zonal, inputs, physical


def main(args):
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    network, zonal, inputs, physical = reconstruct(args)
    shed = read(args.work / "joined", "load_shedding_mw").clip(lower=0)
    hours = shed.index
    load = inputs.load_mw.copy()
    load.index = load.index.tz_convert("UTC")
    load = load.loc[hours, shed.columns]
    flow = read(args.work / "joined", "flows_mw")
    shadow = read(args.work / "joined", "shadow_prices")
    zones = pd.DataFrame([z.model_dump() for z in network.zones]).set_index("zone_id")
    buses = pd.read_csv(args.grid / "data/networks/desub/buses.csv", comment="#").set_index(
        "zone_id"
    )
    subs = pd.read_csv(args.grid / "data/networks/desub/substations.csv", comment="#").set_index(
        "substation_id"
    )
    stats = zones[["name", "kind", "tso_zone"]].copy()
    stats["voltage_kv"] = buses.voltage_kv.reindex(stats.index)
    stats["substation"] = buses.substation_id.reindex(stats.index)
    stats["region"] = stats.substation.map(subs.nuts2)
    stats.loc[stats.kind.eq("boundary"), ["voltage_kv", "region"]] = [np.nan, "foreign boundary"]
    stats["tso_zone"] = stats.tso_zone.fillna("boundary/multiple")
    stats["unserved_MWh"] = shed.sum()
    stats["hours_unserved"] = shed.gt(1e-6).sum()
    stats["load_MWh"] = load.sum()
    stats["peak_load_MW"] = load.max()
    stats["shed_pct_load"] = 100 * stats.unserved_MWh / stats.load_MWh.replace(0, np.nan)
    edges = pd.DataFrame([line.model_dump() for line in network.lines]).set_index("line_id")
    cap = edges.capacity_mw
    full = flow.abs().ge(cap - 1e-3)
    lower = pd.DataFrame(0.0, index=hours, columns=shed.columns)
    available = inputs.availability.copy()
    available.index = available.index.tz_convert("UTC")
    available = (
        available.loc[hours]
        .reindex(columns=inputs.generators.index, fill_value=1)
        .mul(inputs.generators.p_nom_mw)
    )
    bybus = (
        available.T.groupby(inputs.generators.zone)
        .sum()
        .T.reindex(columns=shed.columns, fill_value=0)
    )
    res_columns = inputs.generators.index.str.split(":").str[0].isin(smard.TSO_RES_FILTERS)
    resbus = (
        available.loc[:, res_columns]
        .T.groupby(inputs.generators.loc[res_columns, "zone"])
        .sum()
        .T.reindex(columns=shed.columns, fill_value=0)
    )
    localrows = []
    for bus in stats.index:
        connected = edges[(edges.from_zone == bus) | (edges.to_zone == bus)]
        capacity = connected.capacity_mw.sum()
        stats.loc[bus, "incident_capacity_MW"] = capacity
        stats.loc[bus, "load_gt_incident_capacity_hours"] = load[bus].gt(capacity + 1e-6).sum()
        lower[bus] = (load[bus] - bybus[bus] - capacity).clip(lower=0)
        stats.loc[bus, "local_capacity_lower_bound_MWh"] = lower[bus].sum()
        stats.loc[bus, "wind_solar_available_MWh"] = resbus[bus].sum()
        stats.loc[bus, "wind_solar_local_export_excess_MWh"] = (
            (resbus[bus] - load[bus] - capacity).clip(lower=0).sum()
        )
        for line, edge in connected.iterrows():
            incoming = flow[line] * (1 if edge.to_zone == bus else -1)
            missing = shed[bus].gt(1e-6)
            localrows.append(
                {
                    "bus": bus,
                    "line_id": line,
                    "other_bus": edge.to_zone if edge.from_zone == bus else edge.from_zone,
                    "capacity_MW": edge.capacity_mw,
                    "limit_hours": int(full[line].sum()),
                    "limit_hours_with_bus_shed": int((full[line] & missing).sum()),
                    "import_limit_hours_with_bus_shed": int(
                        (incoming.ge(edge.capacity_mw - 1e-3) & missing).sum()
                    ),
                    "priced_hours_with_bus_shed": int(
                        (shadow[line].abs().gt(1e-6) & missing).sum()
                    ),
                }
            )
    stats = stats.sort_values("unserved_MWh", ascending=False)
    stats.to_csv(out / "unserved_bus.csv")
    stations = (
        stats[stats.kind.eq("internal")]
        .groupby("substation")
        .agg(unserved_MWh=("unserved_MWh", "sum"), load_MWh=("load_MWh", "sum"))
    )
    stations["hours_unserved"] = [
        int(shed[stats.index[stats.substation.eq(s)]].sum(axis=1).gt(1e-6).sum())
        for s in stations.index
    ]
    stations.sort_values("unserved_MWh", ascending=False).to_csv(out / "unserved_substation.csv")
    corridors = pd.DataFrame(localrows)
    corridors.to_csv(out / "unserved_incident_lines.csv", index=False)
    grouped = []
    for kind, members in stats.groupby("kind"):
        grouped.append(
            {
                "kind": kind,
                "unserved_MWh": members.unserved_MWh.sum(),
                "hours_unserved": int(shed[members.index].sum(axis=1).gt(1e-6).sum()),
            }
        )
    kind = pd.DataFrame(grouped).set_index("kind")
    kind.to_csv(out / "unserved_kind.csv")
    tso = stats.groupby(["kind", "tso_zone"], dropna=False).unserved_MWh.sum().to_frame()
    tso["hours_unserved"] = [
        int(
            shed[stats.index[(stats.kind == k) & stats.tso_zone.fillna("").eq(t or "")]]
            .sum(axis=1)
            .gt(1e-6)
            .sum()
        )
        for k, t in tso.index
    ]
    tso.to_csv(out / "unserved_tso.csv")
    total = shed.sum(axis=1)
    local = hours.tz_convert("Etc/GMT-1")
    time = pd.DataFrame(
        {
            "month": local.month,
            "hour_CET": local.hour,
            "unserved_MWh": total,
            "hours_unserved": total.gt(1e-6).astype(int),
        }
    )
    for name in ["month", "hour_CET"]:
        time.groupby(name).agg(
            unserved_MWh=("unserved_MWh", "sum"),
            hours_unserved=("hours_unserved", "sum"),
            hours=("month", "size"),
        ).to_csv(out / f"unserved_{name}.csv")
    rawload = smard.read_table(args.work / "raw2030", "load_tso", 2030).sum(axis=1)
    renewable = sum(
        smard.read_table(args.work / "raw2030", f"{tech}_tso", 2030).sum(axis=1)
        for tech in smard.TSO_RES_FILTERS
    )
    for name, series in [("load", rawload), ("wind_solar", renewable)]:
        series.index = series.index.tz_convert("UTC")
        bucket(series.loc[hours], total).to_csv(out / f"unserved_{name}_quintile.csv")
    border = []
    exports = bc.boundary_net_export(network, physical)
    exports.index = exports.index.tz_convert("UTC")
    for bus in network.boundary_zone_ids:
        links = edges[(edges.from_zone == bus) | (edges.to_zone == bus)]
        series = exports[bus].loc[hours]
        capacity = links.capacity_mw.sum()
        adjacent = set(links.from_zone) | set(links.to_zone)
        adjacent = [b for b in adjacent if b in network.internal_zone_ids]
        excess = (series.abs() - capacity).clip(lower=0)
        border.append(
            {
                "boundary": bus,
                "capacity_MW": capacity,
                "scheduled_net_export_TWh": series.sum() / 1e6,
                "max_export_MW": series.max(),
                "max_import_MW": -series.min(),
                "schedule_gt_capacity_hours": int(excess.gt(1e-6).sum()),
                "absolute_schedule_clipped_TWh": excess.sum() / 1e6,
                "boundary_unserved_TWh": shed[bus].sum() / 1e6,
                "boundary_unserved_hours": int(shed[bus].gt(1e-6).sum()),
                "adjacent_internal_unserved_TWh_nonadditive": shed[adjacent].sum().sum() / 1e6,
                "boundary_local_lower_bound_TWh": lower[bus].sum() / 1e6,
            }
        )
    border = pd.DataFrame(border).set_index("boundary")
    border.to_csv(out / "unserved_border.csv")
    dispatch = pd.Series(0.0, index=inputs.generators.index)
    curtailed = dispatch.copy()
    zero_while_available = dispatch.copy()
    for chunk in pd.read_csv(args.work / "joined/dispatch_mw.csv", index_col=0, chunksize=512):
        chunk.index = pd.to_datetime(chunk.index, utc=True)
        chunk = chunk.reindex(columns=dispatch.index, fill_value=0)
        avail = available.loc[chunk.index]
        dispatch += chunk.sum()
        curtailed += (avail - chunk).clip(lower=0).sum()
        zero_while_available += (chunk.abs().lt(1e-6) & avail.gt(1e-6)).sum()
    gens = inputs.generators.copy()
    gens["technology"] = gens.index.str.split(":").str[0]
    gens["available_MWh"] = available.sum()
    gens["dispatched_MWh"] = dispatch
    gens["unused_available_MWh"] = curtailed
    gens["zero_dispatch_available_hours"] = zero_while_available
    tech = gens.groupby("technology")[
        ["available_MWh", "dispatched_MWh", "unused_available_MWh"]
    ].sum()
    tech.to_csv(out / "unserved_generation.csv")
    must = gens.loc[gens.index.str.endswith("@must_run")]
    must.to_csv(out / "unserved_must_run.csv")
    references = []
    for label, directory in [("2023", args.baseline), ("winter2023", args.winter)]:
        other = read(directory, "load_shedding_mw").clip(lower=0)
        frame = pd.DataFrame(
            {
                "replay_MWh": shed.sum(),
                f"{label}_MWh": other.sum(),
                f"{label}_hours": other.gt(1e-6).sum(),
            }
        ).fillna(0)
        frame["replay_hours"] = shed.gt(1e-6).sum()
        frame["replay_first292_MWh"] = shed.iloc[:292].sum()
        frame["replay_first292_hours"] = shed.iloc[:292].gt(1e-6).sum()
        frame.sort_values("replay_MWh", ascending=False).to_csv(out / f"unserved_vs_{label}.csv")
        old = set(other.columns[other.sum().gt(1e-6)])
        shared = [b for b in stats.index if b in old]
        references.append(
            f"{label}: {other.sum().sum() / 1e6:.6f} TWh in "
            f"{int(other.sum(axis=1).gt(1e-6).sum())} h; "
            f"{shed[shared].sum().sum() / 1e6:.6f} TWh of annual replay shedding "
            "is on buses with any shedding in that reference. Unequal periods/"
            "placements: not causal attribution. The per-bus CSV additionally "
            "compares the first 292 replay hours with winter2023."
        )
        references.append(
            table(
                frame.loc[top_ids]
                if (top_ids := stats[stats.kind.eq("internal")].head(10).index)
                .isin(frame.index)
                .all()
                else frame.head(10)
            )
        )
    # Reconstruct per-bus generation and enforce nodal conservation independently.
    actual_bus = pd.DataFrame(0.0, index=hours, columns=shed.columns)
    for chunk in pd.read_csv(args.work / "joined/dispatch_mw.csv", index_col=0, chunksize=512):
        chunk.index = pd.to_datetime(chunk.index, utc=True)
        grouped = chunk.T.groupby(inputs.generators.zone).sum().T
        actual_bus.loc[chunk.index, grouped.columns] = grouped
    net = pd.DataFrame(0.0, index=hours, columns=shed.columns)
    for line, edge in edges.iterrows():
        net[edge.from_zone] -= flow[line]
        net[edge.to_zone] += flow[line]
    error = (actual_bus + net + shed - load).abs().to_numpy().max()
    assert error < 0.01, error
    assert (lower - shed).to_numpy().max() < 0.01
    total_twh = total.sum() / 1e6
    internal_twh = kind.loc["internal", "unserved_MWh"] / 1e6
    boundary_twh = kind.loc["boundary", "unserved_MWh"] / 1e6
    lower_twh = lower.sum().sum() / 1e6
    national_deficit_twh = (load.sum(axis=1) - available.sum(axis=1)).clip(lower=0).sum() / 1e6
    res_excess_twh = stats.wind_solar_local_export_excess_MWh.sum() / 1e6
    res_unused_twh = tech.loc[list(smard.TSO_RES_FILTERS), "unused_available_MWh"].sum() / 1e6
    conclusion = f"""## Ranked conclusion

1. **Measured location:** {total_twh:.6f} TWh is unserved:
   {internal_twh:.6f} TWh at German internal buses and {boundary_twh:.6f} TWh
   at foreign boundary buses (unmet modeled exports, not German consumer demand).
   These are disjoint categories, not counterfactual causal shares.
2. **Network/placement mismatch:** wind+solar curtailment is {res_unused_twh:.6f} TWh;
   at least {res_excess_twh:.6f} TWh of renewable availability exceeds its own bus
   load plus all incident export ratings. The hourly copperplate availability
   deficit is only {national_deficit_twh:.6f} TWh. Thus a national shortage alone
   does not explain the result; large surpluses are stranded while other buses
   shed. Curtailment is already allowed, not a missing solver feature.
3. **Borders:** boundary shedding above is unmet *clipped* exports. Scheduled
   exchanges are clipped before optimization; imports are curtailable. UK+NO2
   share the 1,400 MW NordLink boundary. Pre-solve clipped energy must NOT be
   added to shedding. Voltage splitting and floating exchanges change the border
   constraints; their isolated TWh benefit is not measured by these saved outputs.
4. **Weak local connections:** even with all local generators at their ceilings
   and every incident line importing at rating, {lower_twh:.6f} TWh cannot reach
   its bus ({100 * lower_twh / total_twh:.2f}% of shedding). This conservative per-bus
   lower bound is additive across buses, but overlaps the location categories
   above. Kirchhoff restrictions can make usable import capacity much smaller.
5. **Plant-window hypothesis partly disproved:** annual maxima cap availability,
   but `must_run` generators have no positive minimum output; they cannot force
   generation into overloaded buses. Moving plants or relaxing local ceilings
   could help, but their separate TWh benefit is unmeasured. No additive causal
   allocation of the remaining {total_twh - lower_twh:.6f} TWh is justified without
   controlled counterfactuals. Binding-line coincidences and timing buckets are
   evidence of association, not proof of a single corridor's causal contribution.
"""
    top = stats[stats.kind.eq("internal")].head(20)[
        [
            "tso_zone",
            "voltage_kv",
            "region",
            "unserved_MWh",
            "hours_unserved",
            "load_MWh",
            "incident_capacity_MW",
            "local_capacity_lower_bound_MWh",
        ]
    ]
    top_lines = (
        corridors[corridors.bus.isin(stats.head(20).index)]
        .sort_values("import_limit_hours_with_bus_shed", ascending=False)
        .head(30)
        .set_index("line_id")
    )
    balance_added = load[network.internal_zone_ids].sum(axis=1).sum() - rawload.sum()
    raw_tso = physical.sum().groupby(physical.columns.str.split("_").str[0]).sum()
    text = f"""# Unserved-load diagnosis (saved-output analysis; no solves)

Grid `{args.grid.name}`; reconstructed inputs using recorded shares, annual window
and costs. Nodal conservation checked against actual dispatch and flows: maximum
absolute residual {error:.8f} MW. The local-capacity lower bound never exceeds
actual bus shedding by 0.01 MW. One-hour snapshots, shedding threshold 1e-6 MW;
fixed CET for time buckets.

## Where: top 20 German internal buses

{table(top)}

Complete bus/substation tables and TSO totals are adjacent CSVs. Bus hours are not
additive. Region is NUTS2 from the private registry. Boundary voltage/region are
undefined; split names identify TSO/voltage where relevant.

{table(kind)}

{table(tso)}

## Borders

{table(border)}

Scheduled net exports by raw TSO (TWh):

{table(raw_tso.div(1e6).to_frame("net_export_TWh"))}

Adjacent-internal values are non-additive: buses may touch several border groups.
Capacity is the sum of incident ratings, NOT simultaneous feasible transfer.
Export/import maxima and clipping are before optimization; boundary shedding is
after clipping. Clipping also creates {balance_added / 1e6:.6f} TWh additional
internal balancing load (signed; code balances the clipped national exchange).

## When

"""
    for name in ["month", "hour_CET", "load_quintile", "wind_solar_quintile"]:
        text += (
            f"### {name}\n\n"
            + table(pd.read_csv(out / f"unserved_{name}.csv", index_col=0))
            + "\n\n"
        )
    renewable_top = stats.nlargest(10, "wind_solar_local_export_excess_MWh")
    renewable_top = renewable_top[
        [
            "tso_zone",
            "wind_solar_available_MWh",
            "load_MWh",
            "incident_capacity_MW",
            "wind_solar_local_export_excess_MWh",
        ]
    ]
    text += (
        f"""## Generation ceilings and curtailment

{table(tech)}

Unused wind/solar/import/zero-cost profile availability is curtailment; unused
thermal flexible availability is headroom, not dumped energy. There is no dump
decision variable; the converter's published Dump is already in replay load.
`@must_run` availability: {must.available_MWh.sum() / 1e6:.6f} TWh; unused:
{must.unused_available_MWh.sum() / 1e6:.6f} TWh;
{int(must.zero_dispatch_available_hours.sum())} generator-hours are zero despite
positive availability. `flows/opf.py` sets only p_max_pu, no positive minimum.
Forced thermal output is absent from the actual solver path, not just undetected.

Copperplate hourly availability deficit: {national_deficit_twh:.6f} TWh. This
does not disprove local shortages or economic effects. Wind+solar unused:
{res_unused_twh:.6f} TWh; at least {res_excess_twh:.6f} TWh exceeds its bus load
plus ALL incident export ratings, before Kirchhoff restrictions. This is a lower
bound on locally stranded renewable availability, not a shedding attribution.

{table(renewable_top)}

## Binding lines near top-20 buses (including boundary buses)

{table(top_lines)}

## References

"""
        + "\n\n".join(references)
        + "\n\n"
        + conclusion
    )
    (out / "UNSERVED.md").write_text(text)
    print(conclusion)
    print("TOP 10\n" + table(top.head(10)))
    print("BORDER\n" + table(border))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["grid", "work", "out", "converter", "baseline", "winter"]:
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--voltage", action="store_true")
    main(parser.parse_args())
