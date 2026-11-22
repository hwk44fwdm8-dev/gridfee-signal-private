# 2023 substation-grid: line-margin and gas-cap sensitivity

Evidence paths below are relative to the private results directory. Locally, summaries are under `/home/ubuntu/work/desub_check/sensitivity/summary/`, raw interventions under `sensitivity/<run>/pieceNN/`, and the reused baseline under `joined/`.

## Answer

Removing the 0.7 AC/transformer margin alone removes **25.9%** of the baseline span excess above the stipulated 35 EUR/MWh benchmark, and **88.4%** of rent excess above EUR 3.3bn. The observed-hourly gas ceiling alone removes **-7.2%** and **-27.8%**, respectively. Together they remove **28.4%** and **80.9%**. These are interventions in this model, not a calibration to observed prices or an identification of real-world causes.

The gas ceiling is **not a gas-output equality constraint**: achieved output and any undershoot of observed generation are reported below. It does not relocate generators. Fee-hour coverage changes between runs; the common-hour analysis below distinguishes that selection effect from repricing.

**B alone does not shrink either headline excess:** its span rises from 139.58 to 147.09 EUR/MWh and rent from 10.934 to 13.053 bn. Unserved energy rises from 540.55 to 1,082.14 GWh. Thus this experiment supports the margin restriction as an inflationary driver, but does **not** support excess national gas volume as a driver of these two baseline excesses under the prescribed hourly ceiling. The ceiling changes dispatch and scarcity; it is not an exogenous correction with all other dispatch held constant.

## Runs and definitions

- Baseline reuses the attached full-year results. Piece 00 was replayed on the private branch: 292 OPF hours / 200 fee hours. Flows, duals, prices, shedding and dispatch are identical; maximum fee difference is 2.83e-12 EUR/MWh. Evidence: `baseline_reproduction.json`, `baseline_verification.log`, `verify_baseline.py`, and raw replay outputs.
- A rescales **869 AC lines and 103 transformers** by 1/0.7 in a copy of `lines.csv`; **four DC links are unchanged**. Susceptances/topology are unchanged. The original 0.7 is in `scripts/derive_desub_network.py::MARGIN`, not a signal multiplier. The optional 0.85 network was prepared but not run, to limit runtime.
- B adds one national hourly constraint: sum of **all `gas:` generators, including must-run classes**, <= hourly SMARD gas. No per-plant relocation, share changes, cost changes, new balancing resources, or demand changes. The cap is enforced inside the LP, not by clipping output afterwards. `gas_cap_mw` is passed through `run_backcast` to `run_dc_opf`; CLI `--cap-gas-to-observed` is opt-in.
- A also changes the preprocessing clipping of fixed cross-border exchanges where border AC capacity was the limiting bound: annual clipped exchange decreases from **519.384** to **414.248 GWh**. The four DC ratings and their clipping are unchanged. Thus A is the requested all-AC margin intervention, not an internal-only margin experiment. Evidence: `raw/*/clipped_exchange.csv.gz` (each piece repeats the annual input summary).
- All runs solve **8,756** hourly snapshots, in **30 pieces**, omitting the four supplied missing-data hours (17 June 20:00–23:00 Europe/Berlin). Times are joined in UTC. There is no annualisation of the four missing hours.
- Fee = fixed demand-share-weighted German reference price minus local nodal price. It uses all line duals, then keeps only German buses and excludes any hour with total shedding >0.001 MW. No direct positive-shedding-hour fee is included. Signal averages below are over each run's retained hours, **not whole-year prices**.
- To reproduce the first audit, the main table uses all **501 internal buses** (including multiple voltage levels/tee nodes). The additional table uses the **372 positive-population-share injection buses**, one per mapped substation. Std is population std (ddof=0) across signed time means; p5/p95 are across those means. Equal bus/hour weights, not generation or demand weights.
- Rent is the requested proxy sum(abs(flow)*abs(line dual)), including transformers. Internal = both endpoints internal; border = all other lines. This is **not realised redispatch expenditure**.

## Spatial signals and redispatch-location gap (EUR/MWh)

| Run | Fee hours | Bus mean min .. max | Span | Std | Bus mean p5 .. p95 | Mean abs fee | Lowered-minus-raised gap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 6406 | -57.79 .. 81.80 | 139.58 | 15.58 | -14.39 .. 29.87 | 14.20 | 49.28 |
| A: margin 1.0 | 8056 | -39.21 .. 73.24 | 112.45 | 8.80 | -7.03 .. 13.24 | 6.49 | 20.22 |
| B: gas cap | 6249 | -63.31 .. 83.78 | 147.09 | 15.64 | -14.58 .. 30.56 | 14.27 | 50.97 |
| A+B | 7863 | -35.67 .. 74.17 | 109.84 | 8.69 | -6.50 .. 12.98 | 6.36 | 20.29 |

Evidence: `summary/all_metrics.json`: `spatial_year_means`, `absolute_signal.mean`, `plant_signal.down_minus_up_gap.mean`; `summary/<run>/per_bus_means.csv`. The gap energy-weights the supplied current-driven redispatch measures within each direction and hour, then averages lowered-minus-raised across hours with both directions. It uses the fixed mapping at source branch head 5cb84a5, not a new placement analysis. Full gap distributions, sample hours and per-direction MWh are in `plant_signal`; hourly gaps are retained in `plant_gap_by_hour.csv`. The mapping SHA256 is in `provenance_sha256.json`; the raw redispatch export is **not committed**.

### One injection bus per substation

| Run | Substation mean min .. max | Std | Substation mean p5 .. p95 |
| --- | --- | --- | --- |
| Baseline | -57.79 .. 81.80 | 15.86 | -16.53 .. 29.87 |
| A: margin 1.0 | -36.97 .. 73.24 | 8.73 | -7.30 .. 13.79 |
| B: gas cap | -63.31 .. 83.78 | 15.93 | -16.52 .. 30.56 |
| A+B | -33.64 .. 74.17 | 8.61 | -7.04 .. 13.46 |

Evidence: `injection_bus_year_means` in the same JSON; injection set is `shares/population_shares.csv` rows with positive share. No averaging across disconnected/empty voltage levels.

## Rent, unserved load and gas

Rent columns are EUR bn; shedding volumes GWh; gas TWh.

| Run | Total rent | Internal | Border | Shedding-hour rent | Non-shedding rent | Unserved hours | Unserved GWh | Gas TWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 10.934 | 7.385 | 3.550 | 6.167 | 4.768 | 2350 | 540.55 | 63.123 |
| A: margin 1.0 | 4.185 | 2.728 | 1.456 | 0.806 | 3.379 | 700 | 75.49 | 54.482 |
| B: gas cap | 13.053 | 9.109 | 3.944 | 8.327 | 4.727 | 2507 | 1,082.14 | 49.363 |
| A+B | 4.756 | 3.187 | 1.569 | 1.480 | 3.276 | 893 | 143.16 | 46.286 |

Evidence: `rent_eur.all/served/unserved`, `unserved_hours`, `unserved_gwh`, `dispatch_twh.gas` in `all_metrics.json`; `summary/<run>/hourly.csv` preserves all hourly totals. Full internal/border by shedding/non-shedding cross-splits and German-only shedding volumes are in JSON.

### Effect of imposing the gas ceiling, conditional on margin

| Gas run | Uncapped comparator | New shedding hours | Resolved shedding hours | Net extra hours | Extra GWh | Achieved gas TWh | Below observed % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gas | baseline | 164 | 7 | 157 | 541.58 | 49.363 | 3.33 |
| both | margin | 193 | 0 | 193 | 67.67 | 46.286 | 9.35 |

Observed gas is **51.089841 TWh** on all cached 2023 hours; the solved-hour sum is **51.061259 TWh**. Evidence: `data/raw/smard_generation_de_2023.csv`, `observed_gas_twh_solved`, `gas_cap_shedding_effect`. Full SMARD time-series provenance is the supplied cache archive, hashed in `provenance_sha256.json`. `maximum_gas_cap_excess_mw` records the numerical ceiling residual; `hours_gas_below_observed` shows that a ceiling does not force observed generation in otherwise cheaper/constraint-limited hours. **Do not describe B as an exact 63.1-to-51.1 TWh experiment if its achieved total is below 51.1.** It is the requested observed-hourly ceiling experiment; attribution includes its hourly profile and any undershoot. Coal/lignite/nuclear totals are also retained in `dispatch_twh` to show substitution.

| Run | Gas TWh | Hard coal TWh | Lignite TWh | Nuclear TWh |
| --- | --- | --- | --- | --- |
| Baseline | 63.123 | 36.585 | 80.073 | 6.977 |
| A: margin 1.0 | 54.482 | 27.610 | 89.466 | 7.742 |
| B: gas cap | 49.363 | 43.232 | 86.505 | 7.066 |
| A+B | 46.286 | 31.082 | 94.110 | 7.743 |

**The two interventions are not independent in their dispatch effects:** A alone already lowers gas to **54.482 TWh**, without a gas constraint. Consequently their standalone improvements must not simply be added. The order-averaged allocation below is an explicit attribution convention, not a unique structural decomposition of two independent physical errors.

## German nodal price against actual SMARD (EUR/MWh)

| Run | Equal-bus mean all | SMARD same hours | Equal-bus mean fee hours | SMARD fee hours | Demand-reference fee hours | Mean max-min fee hours |
| --- | --- | --- | --- | --- | --- | --- |
| Baseline | 120.55 | 95.15 | 105.07 | 93.03 | 108.32 | 288.81 |
| A: margin 1.0 | 109.68 | 95.15 | 109.86 | 100.74 | 111.20 | 183.80 |
| B: gas cap | 146.89 | 95.15 | 108.14 | 91.96 | 111.52 | 284.71 |
| A+B | 120.11 | 95.15 | 111.18 | 98.88 | 112.49 | 179.87 |

Evidence: `prices_eur_mwh.all/served` in JSON. The reference column is the common value of nodal price + fee in each retained hour; `reference_identity_max_error` tests that identity. All-hour equal-bus means are comparable across runs; fee-only means and fee-hour SMARD means use different samples. Full-calendar SMARD mean **95.175452 EUR/MWh** (95.18 published), versus **95.152121** on the common solved hours. Public source: https://www.smard.de/page/home/topic-article/444/211756/der-strommarkt-im-jahr-2023 , statistics table; cached hourly filter 4169, `smard_price_2023.csv` and `benchmarks.json` from the first audit.

## Common non-shedding hours: sample-selection check

Take the intersection of fee hours across the four runs; recompute each run's time means on exactly that intersection.

| Run | Common hours | Span | Std | Mean abs fee | Plant gap |
| --- | --- | --- | --- | --- | --- |
| Baseline | 6242 | 141.90 | 14.97 | 13.32 | 47.91 |
| A: margin 1.0 | 6242 | 113.81 | 7.71 | 4.86 | 17.43 |
| B: gas cap | 6242 | 146.45 | 15.62 | 14.25 | 50.96 |
| A+B | 6242 | 113.08 | 7.70 | 4.90 | 17.65 |

Evidence: `summary/common_hours.json`. Do not attribute the own-sample span change entirely to repricing: changing scarcity exclusions can change the composition of hours. The rent comparison always includes all solved hours and is not subject to that fee-hour exclusion.

## Excess removed and interaction

Let M0, MA, MB, MAB be baseline, margin, gas, both. Excess E=M0-benchmark. Standalone shares: (M0-MA)/E and (M0-MB)/E; combined: (M0-MAB)/E. Negative values mean worsening; values are not clipped to 0–100%.

Order-averaged (Shapley) reductions:

- A = 0.5 * [(M0-MA) + (MB-MAB)]
- B = 0.5 * [(M0-MB) + (MA-MAB)]
- Removal interaction = MA+MB-MAB-M0 = combined reduction minus standalone reductions. Positive means super-additive removal. Equivalently the conventional outcome interaction MAB-MA-MB+M0 has the opposite sign. Each Shapley allocation assigns half the removal interaction to its cause.

| Metric | Baseline excess | A alone | B alone | Together | A order-average | B order-average | Removal interaction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Own-sample span (EUR/MWh) | 104.583 | 25.94% | -7.18% | 28.44% | 30.78% | -2.34% | 9.68% |
| All-hour rent (EUR bn) | 7.634 | 88.41% | -27.75% | 80.93% | 98.55% | -17.62% | 20.27% |
| Common-sample span (EUR/MWh) | 106.904 | 26.28% | -4.25% | 26.96% | 28.75% | -1.79% | 4.93% |

Evidence: `summary/attribution.json` includes unrounded inputs, absolute reductions and all fractions, and asserts that order-averaged reductions sum to combined removal.

**Benchmark caveats.** The requested **35 EUR/MWh** comparator is used literally. Agora/Fraunhofer's *Local electricity prices in Germany*, English summary, PDF p11–12 / Figure B, gives **69 to 104 EUR/MWh for price plus redispatch charges**, hence a 35 spread. It is not a pure nodal energy-price spread and it covers broad regions rather than individual bus extrema. The earlier same-year example-region pure-price gap was 30 (PDF p10), not 35. Source: https://www.agora-energiewende.org/fileadmin/Projekte/2023/2023-15_DE_Nodal_Agorameter/EN_Summary/A-EW_380_Local_electricity_prices_in_Germany_WEB.pdf . The **EUR 3.3bn** comparator is also used as stipulated (rounded revised 2023 expenditure EUR 3.335bn): https://www.smard.de/page/home/topic-article/444/216636/volumen-und-kosten-gesunken , annual-cost section. Rent versus remedial spending is not an economic identity; these percentages quantify removal of a **numerical model excess**, not proven shares of an observed calibration error.

## Runtime and validation

Fresh subprocesses were used (no inherited HiGHS state or fork-based worker pool), at most **three OPFs concurrently**. Environment: 31 GiB RAM, 8 cores; OMP_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1, POLARS_MAX_THREADS=2. Per-solve peak RSS below is from `/usr/bin/time -v`, not an inferred whole-machine high-water mark. Three-run campaign wall time was **38.99 minutes**; baseline replay is separate. No optional 0.85 solve.

| Run | Pieces | Wall minutes | Median seconds/piece | Max RSS GiB/process | Pieces failing observational checks |
| --- | --- | --- | --- | --- | --- |
| baseline | 1 | 1.17 | 70.0 | 6.63 | 1 |
| margin | 30 | 12.08 | 71.8 | 6.67 | 28 |
| gas | 30 | 13.84 | 82.0 | 6.78 | 30 |
| both | 30 | 13.47 | 79.2 | 6.75 | 29 |

Evidence: `summary/executions.csv`, `summary/runtime.json`, and every piece's `execution.json`/`run.log`. **CLI exit code 1 is not silently called success**: the CLI writes solved outputs first, then returns 1 if its observed-flow/wind checks fail. Piece 00 baseline itself fails FR and SE4 export checks (18.8% and 36.4% deviation; raw `validation.md`) despite numerically reproducing the attachment. The runner accepts exit 1 only with the exact final `Error: validation failed for ...` signature and all six output tables present; it preserves that exit code and the observational failure. Aggregation additionally checks all 8,756 unique solved hours, finite values, exact fee/non-shedding-hour correspondence and matching tables. Other solver/process failures stop the runner. The intervention is **not observationally validated** simply because the LP solved. All failed-check descriptions are in `runtime.json` and `executions.csv`.

Software checks on the committed code:

```text
$ .venv/bin/ruff check .
All checks passed!
$ .venv/bin/ruff format --check .
69 files already formatted
$ .venv/bin/pytest
================== 279 passed, 1 skipped, 1 warning in 36.98s ==================
```

The test warning is the existing zero-observed-energy division in `validation/checks.py:236`. PyPSA's pandas-3 string-dtype FutureWarning is a library compatibility notice, not an unloaded environment; editable private-package installation completed before the successful tests. An initial pytest started during installation failed to import `gridfee`; that environment-timing failure was resolved before this passing run. Tests cover combined national hourly cap, zero cap, generator placement, shedding, invalid values, missing hours, empty/unknown/duplicate generator selection. No UI changed or visual check needed.

## Reproduce / private branches

- Code: **`devin/1795373811-margin-gas-sensitivity`**, commit **`9603da0`**, branched from private substation head **`5cb84a57c67ce92c2d2f79db66993390295d86e4`**. The baseline replay started on its then-uncommitted cap patch (recorded HEAD 5cb84a5); that exact patch became 9603da0 with no source edits between replay/tests/commit. Cap disabled for replay. All sensitivity pieces record committed 9603da0.
- Results: **`devin/1795374039-margin-gas-results`**, based on private `main` commit **`4569055`**, directory `results/2023-desub-margin-gas-sensitivity/`.
- Local report: `/home/ubuntu/work/desub_check/sensitivity.md`. See results `RUN.md` for the commands and files. No public repository edits, commits or pushes; no PR opened.
- Plant placement inputs and redispatch mapping were not changed. SHA256 manifests pin archives, input tables and mapping; source-table differences already present before this experiment are not attributed to A/B.

Every model number above is derived by `aggregate_sensitivity.py` / `report_sensitivity.py`; JSON/CSV outputs are kept at full precision. `prepare_sensitivity.py`, `run_sensitivity.py`, `verify_baseline.py` and `package_sensitivity.py` are retained alongside. CSV outputs are included on the private results branch per `results/README.md`, deterministically gzipped; the reused baseline dispatch is split into 292-row CSV parts to stay under GitHub's file-size cap. Raw netztransparenz measures remain outside Git and are hash-referenced only.
