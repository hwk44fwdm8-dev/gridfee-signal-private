"""Write the evidence-linked report and compact machine-readable tables."""

import json
import re
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "sensitivity"
DEST = Path(
    "/home/ubuntu/repos/gridfee-signal-sensitivity-results/results/2023-desub-margin-gas-sensitivity"
)
NAMES = ["baseline", "margin", "gas", "both"]
LABELS = ["Baseline", "A: margin 1.0", "B: gas cap", "A+B"]


def table(headers, rows):
    return "\n".join(
        [
            "| " + " | ".join(map(str, headers)) + " |",
            "| " + " | ".join(["---"] * len(headers)) + " |",
            *["| " + " | ".join(map(str, row)) + " |" for row in rows],
        ]
    )


def f(x, digits=2):
    return f"{x:,.{digits}f}"


def main():
    metrics = json.loads((OUT / "summary/all_metrics.json").read_text())
    common = json.loads((OUT / "summary/common_hours.json").read_text())
    attribution = json.loads((OUT / "summary/attribution.json").read_text())
    rows, executions = [], []
    for name in NAMES:
        folders = (
            [OUT / "baseline/piece00"]
            if name == "baseline"
            else [OUT / name / f"piece{i:02}" for i in range(30)]
        )
        for d in folders:
            r = json.loads((d / "execution.json").read_text())
            text = (d / "run.log").read_text()
            rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", text)
            failures = re.search(r"Error: validation failed for (.*)", text)
            executions.append(
                {
                    "scenario": name,
                    "piece": d.name,
                    "commit_at_execution": r["commit"],
                    "started_unix": r["started_unix"],
                    "finished_unix": r["started_unix"] + r["elapsed_seconds"],
                    "elapsed_seconds": r["elapsed_seconds"],
                    "cli_exit_code": r["returncode"],
                    "peak_rss_gib": int(rss[1]) / 1024**2,
                    "failed_observational_checks": failures[1] if failures else "",
                }
            )
        m = metrics[name]
        rows.append(
            {
                "scenario": name,
                "signal_hours": m["signal_hours"],
                "mean_signal_min": m["spatial_year_means"]["min"],
                "mean_signal_max": m["spatial_year_means"]["max"],
                "mean_signal_span": m["spatial_year_means"]["span"],
                "mean_signal_std_population": m["spatial_year_means"]["std_population"],
                "mean_signal_p5": m["spatial_year_means"]["p5"],
                "mean_signal_p95": m["spatial_year_means"]["p95"],
                "mean_abs_signal": m["absolute_signal"]["mean"],
                "plant_gap_mean": m["plant_signal"]["down_minus_up_gap"]["mean"],
                "plant_gap_median": m["plant_signal"]["down_minus_up_gap"]["p50"],
                "rent_total_eur": m["rent_eur"]["all"]["total"],
                "rent_internal_eur": m["rent_eur"]["all"]["internal"],
                "rent_border_eur": m["rent_eur"]["all"]["border"],
                "rent_shedding_eur": m["rent_eur"]["unserved"]["total"],
                "rent_served_eur": m["rent_eur"]["served"]["total"],
                "unserved_hours": m["unserved_hours"],
                "unserved_gwh": m["unserved_gwh"],
                "nodal_price_equal_bus_mean": m["prices_eur_mwh"]["all"]["equal_bus_mean"],
                "smard_price_mean": m["prices_eur_mwh"]["all"]["smard_mean"],
                "gas_twh": m["dispatch_twh"]["gas"],
            }
        )
    frame = pd.DataFrame(rows).set_index("scenario")
    frame.to_csv(OUT / "summary/summary.csv")
    execution = pd.DataFrame(executions)
    execution.to_csv(OUT / "summary/executions.csv", index=False)
    runtime = {}
    for n in NAMES:
        x = execution[execution.scenario == n]
        runtime[n] = {
            "pieces": len(x),
            "wall_seconds": float(x.finished_unix.max() - x.started_unix.min()),
            "sum_piece_seconds": float(x.elapsed_seconds.sum()),
            "median_piece_seconds": float(x.elapsed_seconds.median()),
            "maximum_rss_gib": float(x.peak_rss_gib.max()),
            "pieces_with_failed_observational_checks": int((x.cli_exit_code != 0).sum()),
            "observational_failures": sorted(set(x.failed_observational_checks) - {""}),
        }
    run_rows = execution[execution.scenario != "baseline"]
    runtime["campaign_wall_seconds"] = float(
        run_rows.finished_unix.max() - run_rows.started_unix.min()
    )
    (OUT / "summary/runtime.json").write_text(json.dumps(runtime, indent=2))

    spatial_rows, rent_rows, prices_rows, injection_rows = [], [], [], []
    for n, label in zip(NAMES, LABELS, strict=True):
        m = metrics[n]
        z, inj = m["spatial_year_means"], m["injection_bus_year_means"]
        spatial_rows.append(
            [
                label,
                m["signal_hours"],
                f"{f(z['min'])} .. {f(z['max'])}",
                f(z["span"]),
                f(z["std_population"]),
                f"{f(z['p5'])} .. {f(z['p95'])}",
                f(m["absolute_signal"]["mean"]),
                f(m["plant_signal"]["down_minus_up_gap"]["mean"]),
            ]
        )
        injection_rows.append(
            [
                label,
                f"{f(inj['min'])} .. {f(inj['max'])}",
                f(inj["std_population"]),
                f"{f(inj['p5'])} .. {f(inj['p95'])}",
            ]
        )
        rent_rows.append(
            [
                label,
                *[f(m["rent_eur"]["all"][k] / 1e9, 3) for k in ["total", "internal", "border"]],
                f(m["rent_eur"]["unserved"]["total"] / 1e9, 3),
                f(m["rent_eur"]["served"]["total"] / 1e9, 3),
                m["unserved_hours"],
                f(m["unserved_gwh"]),
                f(m["dispatch_twh"]["gas"], 3),
            ]
        )
        prices_rows.append(
            [
                label,
                f(m["prices_eur_mwh"]["all"]["equal_bus_mean"]),
                f(m["prices_eur_mwh"]["all"]["smard_mean"]),
                f(m["prices_eur_mwh"]["served"]["equal_bus_mean"]),
                f(m["prices_eur_mwh"]["served"]["smard_mean"]),
                f(m["prices_eur_mwh"]["served"]["fee_reference_mean"]),
                f(m["prices_eur_mwh"]["served"]["hourly_nodal_spread"]["mean"]),
            ]
        )
    fuel_rows = [
        [
            label,
            *[
                f(metrics[n]["dispatch_twh"][fuel], 3)
                for fuel in ["gas", "hard_coal", "lignite", "nuclear"]
            ],
        ]
        for n, label in zip(NAMES, LABELS, strict=True)
    ]
    attr_rows = []
    for name, label, scale in [
        ("spatial_span", "Own-sample span (EUR/MWh)", 1),
        ("congestion_rent_eur", "All-hour rent (EUR bn)", 1e9),
        ("common_hour_spatial_span", "Common-sample span (EUR/MWh)", 1),
    ]:
        a = attribution[name]
        attr_rows.append(
            [
                label,
                f(a["baseline_excess"] / scale, 3),
                *[
                    f"{100 * a['share_of_excess_removed'][key]:.2f}%"
                    for key in [
                        "A_alone",
                        "B_alone",
                        "both",
                        "A_shapley",
                        "B_shapley",
                        "interaction_removal",
                    ]
                ],
            ]
        )
    common_rows = []
    for n, label in zip(NAMES, LABELS, strict=True):
        c = common[n]
        common_rows.append(
            [
                label,
                c["hours"],
                f(c["spatial_year_means"]["span"]),
                f(c["spatial_year_means"]["std_population"]),
                f(c["absolute_signal"]["mean"]),
                f(c["plant_signal"]["down_minus_up_gap"]["mean"]),
            ]
        )
    cap_rows = []
    for n in ["gas", "both"]:
        m = metrics[n]
        e = m["gas_cap_shedding_effect"]
        cap_rows.append(
            [
                n,
                e["reference"],
                e["new_hours"],
                e["resolved_hours"],
                e["net_hours"],
                f(e["extra_gwh"]),
                f(m["dispatch_twh"]["gas"], 3),
                f(100 * (1 - m["dispatch_twh"]["gas"] / m["observed_gas_twh_solved"]), 2),
            ]
        )
    runtime_rows = [
        [
            n,
            runtime[n]["pieces"],
            f(runtime[n]["wall_seconds"] / 60, 2),
            f(runtime[n]["median_piece_seconds"], 1),
            f(runtime[n]["maximum_rss_gib"], 2),
            runtime[n]["pieces_with_failed_observational_checks"],
        ]
        for n in NAMES
    ]
    a = attribution["spatial_span"]["share_of_excess_removed"]
    b = attribution["congestion_rent_eur"]["share_of_excess_removed"]
    text = "".join(
        [
            (
                "# 2023 substation-grid: line-margin and gas-cap sensitivity\n"
                "\nEvidence paths below are relative to the private results di"
                "rectory. Locally, summaries are under `/home/ubuntu/work/des"
                "ub_check/sensitivity/summary/`, raw interventions under `sen"
                "sitivity/<run>/pieceNN/`, and the reused baseline under `joi"
                "ned/`.\n\n## Answer\n\nRemoving the 0.7 AC/transformer margin al"
                "one removes **"
            ),
            format(100 * a["A_alone"], ".1f"),
            ("%** of the baseline span excess above the stipulated 35 EUR/MWh benchmark, and **"),
            format(100 * b["A_alone"], ".1f"),
            (
                "%** of rent excess above EUR 3.3bn. The observed-hourly gas "
                "ceiling alone removes **"
            ),
            format(100 * a["B_alone"], ".1f"),
            ("%** and **"),
            format(100 * b["B_alone"], ".1f"),
            ("%**, respectively. Together they remove **"),
            format(100 * a["both"], ".1f"),
            ("%** and **"),
            format(100 * b["both"], ".1f"),
            (
                "%**. These are interventions in this model, not a calibratio"
                "n to observed prices or an identification of real-world caus"
                "es.\n\nThe gas ceiling is **not a gas-output equality constrai"
                "nt**: achieved output and any undershoot of observed generat"
                "ion are reported below. It does not relocate generators. Fee"
                "-hour coverage changes between runs; the common-hour analysi"
                "s below distinguishes that selection effect from repricing.\n"
                "\n**B alone does not shrink either headline excess:** its spa"
                "n rises from "
            ),
            format(f(metrics["baseline"]["spatial_year_means"]["span"]), ""),
            (" to "),
            format(f(metrics["gas"]["spatial_year_means"]["span"]), ""),
            (" EUR/MWh and rent from "),
            format(f(metrics["baseline"]["rent_eur"]["all"]["total"] / 1000000000.0, 3), ""),
            (" to "),
            format(f(metrics["gas"]["rent_eur"]["all"]["total"] / 1000000000.0, 3), ""),
            (" bn. Unserved energy rises from "),
            format(f(metrics["baseline"]["unserved_gwh"]), ""),
            (" to "),
            format(f(metrics["gas"]["unserved_gwh"]), ""),
            (
                " GWh. Thus this experiment supports the margin restriction a"
                "s an inflationary driver, but does **not** support excess na"
                "tional gas volume as a driver of these two baseline excesses"
                " under the prescribed hourly ceiling. The ceiling changes di"
                "spatch and scarcity; it is not an exogenous correction with "
                "all other dispatch held constant.\n\n## Runs and definitions\n\n"
                "- Baseline reuses the attached full-year results. Piece 00 w"
                "as replayed on the private branch: 292 OPF hours / 200 fee h"
                "ours. Flows, duals, prices, shedding and dispatch are identi"
                "cal; maximum fee difference is 2.83e-12 EUR/MWh. Evidence: `"
                "baseline_reproduction.json`, `baseline_verification.log`, `v"
                "erify_baseline.py`, and raw replay outputs.\n- A rescales **8"
                "69 AC lines and 103 transformers** by 1/0.7 in a copy of `li"
                "nes.csv`; **four DC links are unchanged**. Susceptances/topo"
                "logy are unchanged. The original 0.7 is in `scripts/derive_d"
                "esub_network.py::MARGIN`, not a signal multiplier. The optio"
                "nal 0.85 network was prepared but not run, to limit runtime."
                "\n- B adds one national hourly constraint: sum of **all `gas:"
                "` generators, including must-run classes**, <= hourly SMARD "
                "gas. No per-plant relocation, share changes, cost changes, n"
                "ew balancing resources, or demand changes. The cap is enforc"
                "ed inside the LP, not by clipping output afterwards. `gas_ca"
                "p_mw` is passed through `run_backcast` to `run_dc_opf`; CLI "
                "`--cap-gas-to-observed` is opt-in.\n- A also changes the prep"
                "rocessing clipping of fixed cross-border exchanges where bor"
                "der AC capacity was the limiting bound: annual clipped excha"
                "nge decreases from **"
            ),
            format(
                f(pd.read_csv(ROOT / "joined/clipped_exchange.csv").clipped_mwh.sum() / 1000, 3), ""
            ),
            ("** to **"),
            format(
                f(
                    pd.read_csv(OUT / "margin/piece00/clipped_exchange.csv").clipped_mwh.sum()
                    / 1000,
                    3,
                ),
                "",
            ),
            (
                " GWh**. The four DC ratings and their clipping are unchanged"
                ". Thus A is the requested all-AC margin intervention, not an"
                " internal-only margin experiment. Evidence: `raw/*/clipped_e"
                "xchange.csv.gz` (each piece repeats the annual input summary"
                ").\n- All runs solve **8,756** hourly snapshots, in **30 piec"
                "es**, omitting the four supplied missing-data hours (17 June"
                " 20:00–23:00 Europe/Berlin). Times are joined in UTC. There "
                "is no annualisation of the four missing hours.\n- Fee = fixed"
                " demand-share-weighted German reference price minus local no"
                "dal price. It uses all line duals, then keeps only German bu"
                "ses and excludes any hour with total shedding >0.001 MW. No "
                "direct positive-shedding-hour fee is included. Signal averag"
                "es below are over each run's retained hours, **not whole-yea"
                "r prices**.\n- To reproduce the first audit, the main table u"
                "ses all **501 internal buses** (including multiple voltage l"
                "evels/tee nodes). The additional table uses the **372 positi"
                "ve-population-share injection buses**, one per mapped substa"
                "tion. Std is population std (ddof=0) across signed time mean"
                "s; p5/p95 are across those means. Equal bus/hour weights, no"
                "t generation or demand weights.\n- Rent is the requested prox"
                "y sum(abs(flow)*abs(line dual)), including transformers. Int"
                "ernal = both endpoints internal; border = all other lines. T"
                "his is **not realised redispatch expenditure**.\n\n## Spatial "
                "signals and redispatch-location gap (EUR/MWh)\n\n"
            ),
            format(
                table(
                    [
                        "Run",
                        "Fee hours",
                        "Bus mean min .. max",
                        "Span",
                        "Std",
                        "Bus mean p5 .. p95",
                        "Mean abs fee",
                        "Lowered-minus-raised gap",
                    ],
                    spatial_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `summary/all_metrics.json`: `spatial_year_means`"
                ", `absolute_signal.mean`, `plant_signal.down_minus_up_gap.me"
                "an`; `summary/<run>/per_bus_means.csv`. The gap energy-weigh"
                "ts the supplied current-driven redispatch measures within ea"
                "ch direction and hour, then averages lowered-minus-raised ac"
                "ross hours with both directions. It uses the fixed mapping a"
                "t source branch head 5cb84a5, not a new placement analysis. "
                "Full gap distributions, sample hours and per-direction MWh a"
                "re in `plant_signal`; hourly gaps are retained in `plant_gap"
                "_by_hour.csv`. The mapping SHA256 is in `provenance_sha256.j"
                "son`; the raw redispatch export is **not committed**.\n\n### O"
                "ne injection bus per substation\n\n"
            ),
            format(
                table(
                    ["Run", "Substation mean min .. max", "Std", "Substation mean p5 .. p95"],
                    injection_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `injection_bus_year_means` in the same JSON; inj"
                "ection set is `shares/population_shares.csv` rows with posit"
                "ive share. No averaging across disconnected/empty voltage le"
                "vels.\n\n## Rent, unserved load and gas\n\nRent columns are EUR "
                "bn; shedding volumes GWh; gas TWh.\n\n"
            ),
            format(
                table(
                    [
                        "Run",
                        "Total rent",
                        "Internal",
                        "Border",
                        "Shedding-hour rent",
                        "Non-shedding rent",
                        "Unserved hours",
                        "Unserved GWh",
                        "Gas TWh",
                    ],
                    rent_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `rent_eur.all/served/unserved`, `unserved_hours`"
                ", `unserved_gwh`, `dispatch_twh.gas` in `all_metrics.json`; "
                "`summary/<run>/hourly.csv` preserves all hourly totals. Full"
                " internal/border by shedding/non-shedding cross-splits and G"
                "erman-only shedding volumes are in JSON.\n\n### Effect of impo"
                "sing the gas ceiling, conditional on margin\n\n"
            ),
            format(
                table(
                    [
                        "Gas run",
                        "Uncapped comparator",
                        "New shedding hours",
                        "Resolved shedding hours",
                        "Net extra hours",
                        "Extra GWh",
                        "Achieved gas TWh",
                        "Below observed %",
                    ],
                    cap_rows,
                ),
                "",
            ),
            (
                "\n\nObserved gas is **51.089841 TWh** on all cached 2023 hours"
                "; the solved-hour sum is **"
            ),
            format(f(metrics["baseline"]["observed_gas_twh_solved"], 6), ""),
            (
                " TWh**. Evidence: `data/raw/smard_generation_de_2023.csv`, `"
                "observed_gas_twh_solved`, `gas_cap_shedding_effect`. Full SM"
                "ARD time-series provenance is the supplied cache archive, ha"
                "shed in `provenance_sha256.json`. `maximum_gas_cap_excess_mw"
                "` records the numerical ceiling residual; `hours_gas_below_o"
                "bserved` shows that a ceiling does not force observed genera"
                "tion in otherwise cheaper/constraint-limited hours. **Do not"
                " describe B as an exact 63.1-to-51.1 TWh experiment if its a"
                "chieved total is below 51.1.** It is the requested observed-"
                "hourly ceiling experiment; attribution includes its hourly p"
                "rofile and any undershoot. Coal/lignite/nuclear totals are a"
                "lso retained in `dispatch_twh` to show substitution.\n\n"
            ),
            format(
                table(["Run", "Gas TWh", "Hard coal TWh", "Lignite TWh", "Nuclear TWh"], fuel_rows),
                "",
            ),
            (
                "\n\n**The two interventions are not independent in their dispa"
                "tch effects:** A alone already lowers gas to **"
            ),
            format(f(metrics["margin"]["dispatch_twh"]["gas"], 3), ""),
            (
                " TWh**, without a gas constraint. Consequently their standal"
                "one improvements must not simply be added. The order-average"
                "d allocation below is an explicit attribution convention, no"
                "t a unique structural decomposition of two independent physi"
                "cal errors.\n\n## German nodal price against actual SMARD (EUR"
                "/MWh)\n\n"
            ),
            format(
                table(
                    [
                        "Run",
                        "Equal-bus mean all",
                        "SMARD same hours",
                        "Equal-bus mean fee hours",
                        "SMARD fee hours",
                        "Demand-reference fee hours",
                        "Mean max-min fee hours",
                    ],
                    prices_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `prices_eur_mwh.all/served` in JSON. The referen"
                "ce column is the common value of nodal price + fee in each r"
                "etained hour; `reference_identity_max_error` tests that iden"
                "tity. All-hour equal-bus means are comparable across runs; f"
                "ee-only means and fee-hour SMARD means use different samples"
                ". Full-calendar SMARD mean **95.175452 EUR/MWh** (95.18 publ"
                "ished), versus **95.152121** on the common solved hours. Pub"
                "lic source: https://www.smard.de/page/home/topic-article/444"
                "/211756/der-strommarkt-im-jahr-2023 , statistics table; cach"
                "ed hourly filter 4169, `smard_price_2023.csv` and `benchmark"
                "s.json` from the first audit.\n\n## Common non-shedding hours:"
                " sample-selection check\n\nTake the intersection of fee hours "
                "across the four runs; recompute each run's time means on exa"
                "ctly that intersection.\n\n"
            ),
            format(
                table(
                    ["Run", "Common hours", "Span", "Std", "Mean abs fee", "Plant gap"], common_rows
                ),
                "",
            ),
            (
                "\n\nEvidence: `summary/common_hours.json`. Do not attribute th"
                "e own-sample span change entirely to repricing: changing sca"
                "rcity exclusions can change the composition of hours. The re"
                "nt comparison always includes all solved hours and is not su"
                "bject to that fee-hour exclusion.\n\n## Excess removed and int"
                "eraction\n\nLet M0, MA, MB, MAB be baseline, margin, gas, both"
                ". Excess E=M0-benchmark. Standalone shares: (M0-MA)/E and (M"
                "0-MB)/E; combined: (M0-MAB)/E. Negative values mean worsenin"
                "g; values are not clipped to 0–100%.\n\nOrder-averaged (Shaple"
                "y) reductions:\n\n- A = 0.5 * [(M0-MA) + (MB-MAB)]\n- B = 0.5 *"
                " [(M0-MB) + (MA-MAB)]\n- Removal interaction = MA+MB-MAB-M0 ="
                " combined reduction minus standalone reductions. Positive me"
                "ans super-additive removal. Equivalently the conventional ou"
                "tcome interaction MAB-MA-MB+M0 has the opposite sign. Each S"
                "hapley allocation assigns half the removal interaction to it"
                "s cause.\n\n"
            ),
            format(
                table(
                    [
                        "Metric",
                        "Baseline excess",
                        "A alone",
                        "B alone",
                        "Together",
                        "A order-average",
                        "B order-average",
                        "Removal interaction",
                    ],
                    attr_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `summary/attribution.json` includes unrounded in"
                "puts, absolute reductions and all fractions, and asserts tha"
                "t order-averaged reductions sum to combined removal.\n\n**Benc"
                "hmark caveats.** The requested **35 EUR/MWh** comparator is "
                "used literally. Agora/Fraunhofer's *Local electricity prices"
                " in Germany*, English summary, PDF p11–12 / Figure B, gives "
                "**69 to 104 EUR/MWh for price plus redispatch charges**, hen"
                "ce a 35 spread. It is not a pure nodal energy-price spread a"
                "nd it covers broad regions rather than individual bus extrem"
                "a. The earlier same-year example-region pure-price gap was 3"
                "0 (PDF p10), not 35. Source: https://www.agora-energiewende."
                "org/fileadmin/Projekte/2023/2023-15_DE_Nodal_Agorameter/EN_S"
                "ummary/A-EW_380_Local_electricity_prices_in_Germany_WEB.pdf "
                ". The **EUR 3.3bn** comparator is also used as stipulated (r"
                "ounded revised 2023 expenditure EUR 3.335bn): https://www.sm"
                "ard.de/page/home/topic-article/444/216636/volumen-und-kosten"
                "-gesunken , annual-cost section. Rent versus remedial spendi"
                "ng is not an economic identity; these percentages quantify r"
                "emoval of a **numerical model excess**, not proven shares of"
                " an observed calibration error.\n\n## Runtime and validation\n\n"
                "Fresh subprocesses were used (no inherited HiGHS state or fo"
                "rk-based worker pool), at most **three OPFs concurrently**. "
                "Environment: 31 GiB RAM, 8 cores; OMP_NUM_THREADS=2, OPENBLA"
                "S_NUM_THREADS=1, MKL_NUM_THREADS=1, POLARS_MAX_THREADS=2. Pe"
                "r-solve peak RSS below is from `/usr/bin/time -v`, not an in"
                "ferred whole-machine high-water mark. Three-run campaign wal"
                "l time was **"
            ),
            format(f(runtime["campaign_wall_seconds"] / 60, 2), ""),
            (" minutes**; baseline replay is separate. No optional 0.85 solve.\n\n"),
            format(
                table(
                    [
                        "Run",
                        "Pieces",
                        "Wall minutes",
                        "Median seconds/piece",
                        "Max RSS GiB/process",
                        "Pieces failing observational checks",
                    ],
                    runtime_rows,
                ),
                "",
            ),
            (
                "\n\nEvidence: `summary/executions.csv`, `summary/runtime.json`"
                ", and every piece's `execution.json`/`run.log`. **CLI exit c"
                "ode 1 is not silently called success**: the CLI writes solve"
                "d outputs first, then returns 1 if its observed-flow/wind ch"
                "ecks fail. Piece 00 baseline itself fails FR and SE4 export "
                "checks (18.8% and 36.4% deviation; raw `validation.md`) desp"
                "ite numerically reproducing the attachment. The runner accep"
                "ts exit 1 only with the exact final `Error: validation faile"
                "d for ...` signature and all six output tables present; it p"
                "reserves that exit code and the observational failure. Aggre"
                "gation additionally checks all 8,756 unique solved hours, fi"
                "nite values, exact fee/non-shedding-hour correspondence and "
                "matching tables. Other solver/process failures stop the runn"
                "er. The intervention is **not observationally validated** si"
                "mply because the LP solved. All failed-check descriptions ar"
                "e in `runtime.json` and `executions.csv`.\n\nSoftware checks o"
                "n the committed code:\n\n```text\n$ .venv/bin/ruff check .\nAll "
                "checks passed!\n$ .venv/bin/ruff format --check .\n69 files al"
                "ready formatted\n$ .venv/bin/pytest\n================== 279 pa"
                "ssed, 1 skipped, 1 warning in 36.98s ==================\n```\n"
                "\nThe test warning is the existing zero-observed-energy divis"
                "ion in `validation/checks.py:236`. PyPSA's pandas-3 string-d"
                "type FutureWarning is a library compatibility notice, not an"
                " unloaded environment; editable private-package installation"
                " completed before the successful tests. An initial pytest st"
                "arted during installation failed to import `gridfee`; that e"
                "nvironment-timing failure was resolved before this passing r"
                "un. Tests cover combined national hourly cap, zero cap, gene"
                "rator placement, shedding, invalid values, missing hours, em"
                "pty/unknown/duplicate generator selection. No UI changed or "
                "visual check needed.\n\n## Reproduce / private branches\n\n- Cod"
                "e: **`devin/1795373811-margin-gas-sensitivity`**, commit **`"
                "9603da0`**, branched from private substation head **`5cb84a5"
                "7c67ce92c2d2f79db66993390295d86e4`**. The baseline replay st"
                "arted on its then-uncommitted cap patch (recorded HEAD 5cb84"
                "a5); that exact patch became 9603da0 with no source edits be"
                "tween replay/tests/commit. Cap disabled for replay. All sens"
                "itivity pieces record committed 9603da0.\n- Results: **`devin"
                "/1795374039-margin-gas-results`**, based on private `main` c"
                "ommit **`4569055`**, directory `results/2023-desub-margin-ga"
                "s-sensitivity/`.\n- Local report: `/home/ubuntu/work/desub_ch"
                "eck/sensitivity.md`. See results `RUN.md` for the commands a"
                "nd files. No public repository edits, commits or pushes; no "
                "PR opened.\n- Plant placement inputs and redispatch mapping w"
                "ere not changed. SHA256 manifests pin archives, input tables"
                " and mapping; source-table differences already present befor"
                "e this experiment are not attributed to A/B.\n\nEvery model nu"
                "mber above is derived by `aggregate_sensitivity.py` / `repor"
                "t_sensitivity.py`; JSON/CSV outputs are kept at full precisi"
                "on. `prepare_sensitivity.py`, `run_sensitivity.py`, `verify_"
                "baseline.py` and `package_sensitivity.py` are retained along"
                "side. CSV outputs are included on the private results branch"
                " per `results/README.md`, deterministically gzipped; the reu"
                "sed baseline dispatch is split into 292-row CSV parts to sta"
                "y under GitHub's file-size cap. Raw netztransparenz measures"
                " remain outside Git and are hash-referenced only.\n"
            ),
        ]
    )
    (ROOT / "sensitivity.md").write_text(text)
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "sensitivity.md").write_text(text)
    shutil.copytree(OUT / "summary", DEST / "summary", dirs_exist_ok=True)
    for filename in [
        "input_sha256.json",
        "provenance_sha256.json",
        "baseline_reproduction.json",
        "baseline_verification.log",
        "requirements-frozen.txt",
    ]:
        shutil.copy2(OUT / filename, DEST / filename)
    for filename in [
        "prepare_sensitivity.py",
        "run_sensitivity.py",
        "aggregate_sensitivity.py",
        "verify_baseline.py",
        "package_sensitivity.py",
        "report_sensitivity.py",
        "verify_sensitivity.py",
    ]:
        (DEST / "reproduce").mkdir(exist_ok=True)
        shutil.copy2(ROOT / filename, DEST / "reproduce" / filename)
    shutil.copytree(OUT / "hours", DEST / "inputs/hours", dirs_exist_ok=True)
    for margin in ["0.70", "0.85", "1.00"]:
        shutil.copytree(
            OUT / f"network_{margin}", DEST / f"inputs/network_{margin}", dirs_exist_ok=True
        )
    print(frame.to_string())
    print("Wrote", ROOT / "sensitivity.md")


if __name__ == "__main__":
    main()
