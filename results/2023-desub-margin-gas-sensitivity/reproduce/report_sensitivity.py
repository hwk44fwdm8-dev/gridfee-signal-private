"""Write the evidence-linked report and compact machine-readable tables."""
from pathlib import Path
import json
import re
import shutil

import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'sensitivity'
DEST = Path('/home/ubuntu/repos/gridfee-signal-sensitivity-results/results/2023-desub-margin-gas-sensitivity')
NAMES = ['baseline', 'margin', 'gas', 'both']
LABELS = ['Baseline', 'A: margin 1.0', 'B: gas cap', 'A+B']


def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(map(str, headers)) + ' |',
                      '| ' + ' | '.join(['---'] * len(headers)) + ' |',
                      *['| ' + ' | '.join(map(str, row)) + ' |' for row in rows]])


def f(x, digits=2):
    return f'{x:,.{digits}f}'


def main():
    metrics = json.loads((OUT / 'summary/all_metrics.json').read_text())
    common = json.loads((OUT / 'summary/common_hours.json').read_text())
    attribution = json.loads((OUT / 'summary/attribution.json').read_text())
    rows, executions = [], []
    for name in NAMES:
        folders = [OUT / 'baseline/piece00'] if name == 'baseline' else [OUT / name / f'piece{i:02}' for i in range(30)]
        for d in folders:
            r = json.loads((d / 'execution.json').read_text())
            text = (d / 'run.log').read_text()
            rss = re.search(r'Maximum resident set size \(kbytes\): (\d+)', text)
            failures = re.search(r'Error: validation failed for (.*)', text)
            executions.append({'scenario': name, 'piece': d.name, 'commit_at_execution': r['commit'],
                               'started_unix': r['started_unix'],
                               'finished_unix': r['started_unix'] + r['elapsed_seconds'],
                               'elapsed_seconds': r['elapsed_seconds'], 'cli_exit_code': r['returncode'],
                               'peak_rss_gib': int(rss[1]) / 1024**2,
                               'failed_observational_checks': failures[1] if failures else ''})
        m = metrics[name]
        rows.append({'scenario': name, 'signal_hours': m['signal_hours'],
                     'mean_signal_min': m['spatial_year_means']['min'],
                     'mean_signal_max': m['spatial_year_means']['max'],
                     'mean_signal_span': m['spatial_year_means']['span'],
                     'mean_signal_std_population': m['spatial_year_means']['std_population'],
                     'mean_signal_p5': m['spatial_year_means']['p5'],
                     'mean_signal_p95': m['spatial_year_means']['p95'],
                     'mean_abs_signal': m['absolute_signal']['mean'],
                     'plant_gap_mean': m['plant_signal']['down_minus_up_gap']['mean'],
                     'plant_gap_median': m['plant_signal']['down_minus_up_gap']['p50'],
                     'rent_total_eur': m['rent_eur']['all']['total'],
                     'rent_internal_eur': m['rent_eur']['all']['internal'],
                     'rent_border_eur': m['rent_eur']['all']['border'],
                     'rent_shedding_eur': m['rent_eur']['unserved']['total'],
                     'rent_served_eur': m['rent_eur']['served']['total'],
                     'unserved_hours': m['unserved_hours'], 'unserved_gwh': m['unserved_gwh'],
                     'nodal_price_equal_bus_mean': m['prices_eur_mwh']['all']['equal_bus_mean'],
                     'smard_price_mean': m['prices_eur_mwh']['all']['smard_mean'],
                     'gas_twh': m['dispatch_twh']['gas']})
    frame = pd.DataFrame(rows).set_index('scenario')
    frame.to_csv(OUT / 'summary/summary.csv')
    execution = pd.DataFrame(executions)
    execution.to_csv(OUT / 'summary/executions.csv', index=False)
    runtime = {}
    for n in NAMES:
        x = execution[execution.scenario == n]
        runtime[n] = {'pieces': len(x), 'wall_seconds': float(x.finished_unix.max() - x.started_unix.min()),
                      'sum_piece_seconds': float(x.elapsed_seconds.sum()),
                      'median_piece_seconds': float(x.elapsed_seconds.median()),
                      'maximum_rss_gib': float(x.peak_rss_gib.max()),
                      'pieces_with_failed_observational_checks': int((x.cli_exit_code != 0).sum()),
                      'observational_failures': sorted(set(x.failed_observational_checks) - {''})}
    run_rows = execution[execution.scenario != 'baseline']
    runtime['campaign_wall_seconds'] = float(run_rows.finished_unix.max() - run_rows.started_unix.min())
    (OUT / 'summary/runtime.json').write_text(json.dumps(runtime, indent=2))

    spatial_rows, rent_rows, prices_rows, injection_rows = [], [], [], []
    for n, label in zip(NAMES, LABELS, strict=True):
        m = metrics[n]
        z, inj = m['spatial_year_means'], m['injection_bus_year_means']
        spatial_rows.append([label, m['signal_hours'], f'{f(z["min"])} .. {f(z["max"])}', f(z['span']),
                             f(z['std_population']), f'{f(z["p5"])} .. {f(z["p95"])}',
                             f(m['absolute_signal']['mean']), f(m['plant_signal']['down_minus_up_gap']['mean'])])
        injection_rows.append([label, f'{f(inj["min"])} .. {f(inj["max"])}', f(inj['std_population']),
                               f'{f(inj["p5"])} .. {f(inj["p95"])}'])
        rent_rows.append([label, *[f(m['rent_eur']['all'][k] / 1e9, 3) for k in ['total', 'internal', 'border']],
                          f(m['rent_eur']['unserved']['total'] / 1e9, 3),
                          f(m['rent_eur']['served']['total'] / 1e9, 3), m['unserved_hours'],
                          f(m['unserved_gwh']), f(m['dispatch_twh']['gas'], 3)])
        prices_rows.append([label, f(m['prices_eur_mwh']['all']['equal_bus_mean']),
                            f(m['prices_eur_mwh']['all']['smard_mean']),
                            f(m['prices_eur_mwh']['served']['equal_bus_mean']),
                            f(m['prices_eur_mwh']['served']['smard_mean']),
                            f(m['prices_eur_mwh']['served']['fee_reference_mean']),
                            f(m['prices_eur_mwh']['served']['hourly_nodal_spread']['mean'])])
    fuel_rows = [[label, *[f(metrics[n]['dispatch_twh'][fuel], 3) for fuel in
                            ['gas', 'hard_coal', 'lignite', 'nuclear']]]
                 for n, label in zip(NAMES, LABELS, strict=True)]
    attr_rows = []
    for name, label, scale in [('spatial_span', 'Own-sample span (EUR/MWh)', 1),
                               ('congestion_rent_eur', 'All-hour rent (EUR bn)', 1e9),
                               ('common_hour_spatial_span', 'Common-sample span (EUR/MWh)', 1)]:
        a = attribution[name]
        attr_rows.append([label, f(a['baseline_excess'] / scale, 3),
                          *[f'{100*a["share_of_excess_removed"][key]:.2f}%' for key in
                            ['A_alone', 'B_alone', 'both', 'A_shapley', 'B_shapley', 'interaction_removal']]])
    common_rows = []
    for n, label in zip(NAMES, LABELS, strict=True):
        c = common[n]
        common_rows.append([label, c['hours'], f(c['spatial_year_means']['span']),
                            f(c['spatial_year_means']['std_population']),
                            f(c['absolute_signal']['mean']), f(c['plant_signal']['down_minus_up_gap']['mean'])])
    cap_rows = []
    for n in ['gas', 'both']:
        m = metrics[n]
        e = m['gas_cap_shedding_effect']
        cap_rows.append([n, e['reference'], e['new_hours'], e['resolved_hours'], e['net_hours'],
                         f(e['extra_gwh']), f(m['dispatch_twh']['gas'], 3),
                         f(100 * (1 - m['dispatch_twh']['gas'] / m['observed_gas_twh_solved']), 2)])
    runtime_rows = [[n, runtime[n]['pieces'], f(runtime[n]['wall_seconds'] / 60, 2),
                     f(runtime[n]['median_piece_seconds'], 1), f(runtime[n]['maximum_rss_gib'], 2),
                     runtime[n]['pieces_with_failed_observational_checks']] for n in NAMES]
    a = attribution['spatial_span']['share_of_excess_removed']
    b = attribution['congestion_rent_eur']['share_of_excess_removed']
    text = f'''# 2023 substation-grid: line-margin and gas-cap sensitivity

Evidence paths below are relative to the private results directory. Locally, summaries are under `/home/ubuntu/work/desub_check/sensitivity/summary/`, raw interventions under `sensitivity/<run>/pieceNN/`, and the reused baseline under `joined/`.

## Answer

Removing the 0.7 AC/transformer margin alone removes **{100*a['A_alone']:.1f}%** of the baseline span excess above the stipulated 35 EUR/MWh benchmark, and **{100*b['A_alone']:.1f}%** of rent excess above EUR 3.3bn. The observed-hourly gas ceiling alone removes **{100*a['B_alone']:.1f}%** and **{100*b['B_alone']:.1f}%**, respectively. Together they remove **{100*a['both']:.1f}%** and **{100*b['both']:.1f}%**. These are interventions in this model, not a calibration to observed prices or an identification of real-world causes.

The gas ceiling is **not a gas-output equality constraint**: achieved output and any undershoot of observed generation are reported below. It does not relocate generators. Fee-hour coverage changes between runs; the common-hour analysis below distinguishes that selection effect from repricing.

**B alone does not shrink either headline excess:** its span rises from {f(metrics['baseline']['spatial_year_means']['span'])} to {f(metrics['gas']['spatial_year_means']['span'])} EUR/MWh and rent from {f(metrics['baseline']['rent_eur']['all']['total']/1e9, 3)} to {f(metrics['gas']['rent_eur']['all']['total']/1e9, 3)} bn. Unserved energy rises from {f(metrics['baseline']['unserved_gwh'])} to {f(metrics['gas']['unserved_gwh'])} GWh. Thus this experiment supports the margin restriction as an inflationary driver, but does **not** support excess national gas volume as a driver of these two baseline excesses under the prescribed hourly ceiling. The ceiling changes dispatch and scarcity; it is not an exogenous correction with all other dispatch held constant.

## Runs and definitions

- Baseline reuses the attached full-year results. Piece 00 was replayed on the private branch: 292 OPF hours / 200 fee hours. Flows, duals, prices, shedding and dispatch are identical; maximum fee difference is 2.83e-12 EUR/MWh. Evidence: `baseline_reproduction.json`, `baseline_verification.log`, `verify_baseline.py`, and raw replay outputs.
- A rescales **869 AC lines and 103 transformers** by 1/0.7 in a copy of `lines.csv`; **four DC links are unchanged**. Susceptances/topology are unchanged. The original 0.7 is in `scripts/derive_desub_network.py::MARGIN`, not a signal multiplier. The optional 0.85 network was prepared but not run, to limit runtime.
- B adds one national hourly constraint: sum of **all `gas:` generators, including must-run classes**, <= hourly SMARD gas. No per-plant relocation, share changes, cost changes, new balancing resources, or demand changes. The cap is enforced inside the LP, not by clipping output afterwards. `gas_cap_mw` is passed through `run_backcast` to `run_dc_opf`; CLI `--cap-gas-to-observed` is opt-in.
- A also changes the preprocessing clipping of fixed cross-border exchanges where border AC capacity was the limiting bound: annual clipped exchange decreases from **{f(pd.read_csv(ROOT/'joined/clipped_exchange.csv').clipped_mwh.sum()/1000, 3)}** to **{f(pd.read_csv(OUT/'margin/piece00/clipped_exchange.csv').clipped_mwh.sum()/1000, 3)} GWh**. The four DC ratings and their clipping are unchanged. Thus A is the requested all-AC margin intervention, not an internal-only margin experiment. Evidence: `raw/*/clipped_exchange.csv.gz` (each piece repeats the annual input summary).
- All runs solve **8,756** hourly snapshots, in **30 pieces**, omitting the four supplied missing-data hours (17 June 20:00–23:00 Europe/Berlin). Times are joined in UTC. There is no annualisation of the four missing hours.
- Fee = fixed demand-share-weighted German reference price minus local nodal price. It uses all line duals, then keeps only German buses and excludes any hour with total shedding >0.001 MW. No direct positive-shedding-hour fee is included. Signal averages below are over each run's retained hours, **not whole-year prices**.
- To reproduce the first audit, the main table uses all **501 internal buses** (including multiple voltage levels/tee nodes). The additional table uses the **372 positive-population-share injection buses**, one per mapped substation. Std is population std (ddof=0) across signed time means; p5/p95 are across those means. Equal bus/hour weights, not generation or demand weights.
- Rent is the requested proxy sum(abs(flow)*abs(line dual)), including transformers. Internal = both endpoints internal; border = all other lines. This is **not realised redispatch expenditure**.

## Spatial signals and redispatch-location gap (EUR/MWh)

{table(['Run','Fee hours','Bus mean min .. max','Span','Std','Bus mean p5 .. p95','Mean abs fee','Lowered-minus-raised gap'], spatial_rows)}

Evidence: `summary/all_metrics.json`: `spatial_year_means`, `absolute_signal.mean`, `plant_signal.down_minus_up_gap.mean`; `summary/<run>/per_bus_means.csv`. The gap energy-weights the supplied current-driven redispatch measures within each direction and hour, then averages lowered-minus-raised across hours with both directions. It uses the fixed mapping at source branch head 5cb84a5, not a new placement analysis. Full gap distributions, sample hours and per-direction MWh are in `plant_signal`; hourly gaps are retained in `plant_gap_by_hour.csv`. The mapping SHA256 is in `provenance_sha256.json`; the raw redispatch export is **not committed**.

### One injection bus per substation

{table(['Run','Substation mean min .. max','Std','Substation mean p5 .. p95'], injection_rows)}

Evidence: `injection_bus_year_means` in the same JSON; injection set is `shares/population_shares.csv` rows with positive share. No averaging across disconnected/empty voltage levels.

## Rent, unserved load and gas

Rent columns are EUR bn; shedding volumes GWh; gas TWh.

{table(['Run','Total rent','Internal','Border','Shedding-hour rent','Non-shedding rent','Unserved hours','Unserved GWh','Gas TWh'], rent_rows)}

Evidence: `rent_eur.all/served/unserved`, `unserved_hours`, `unserved_gwh`, `dispatch_twh.gas` in `all_metrics.json`; `summary/<run>/hourly.csv` preserves all hourly totals. Full internal/border by shedding/non-shedding cross-splits and German-only shedding volumes are in JSON.

### Effect of imposing the gas ceiling, conditional on margin

{table(['Gas run','Uncapped comparator','New shedding hours','Resolved shedding hours','Net extra hours','Extra GWh','Achieved gas TWh','Below observed %'], cap_rows)}

Observed gas is **51.089841 TWh** on all cached 2023 hours; the solved-hour sum is **{f(metrics['baseline']['observed_gas_twh_solved'], 6)} TWh**. Evidence: `data/raw/smard_generation_de_2023.csv`, `observed_gas_twh_solved`, `gas_cap_shedding_effect`. Full SMARD time-series provenance is the supplied cache archive, hashed in `provenance_sha256.json`. `maximum_gas_cap_excess_mw` records the numerical ceiling residual; `hours_gas_below_observed` shows that a ceiling does not force observed generation in otherwise cheaper/constraint-limited hours. **Do not describe B as an exact 63.1-to-51.1 TWh experiment if its achieved total is below 51.1.** It is the requested observed-hourly ceiling experiment; attribution includes its hourly profile and any undershoot. Coal/lignite/nuclear totals are also retained in `dispatch_twh` to show substitution.

{table(['Run','Gas TWh','Hard coal TWh','Lignite TWh','Nuclear TWh'], fuel_rows)}

**The two interventions are not independent in their dispatch effects:** A alone already lowers gas to **{f(metrics['margin']['dispatch_twh']['gas'], 3)} TWh**, without a gas constraint. Consequently their standalone improvements must not simply be added. The order-averaged allocation below is an explicit attribution convention, not a unique structural decomposition of two independent physical errors.

## German nodal price against actual SMARD (EUR/MWh)

{table(['Run','Equal-bus mean all','SMARD same hours','Equal-bus mean fee hours','SMARD fee hours','Demand-reference fee hours','Mean max-min fee hours'], prices_rows)}

Evidence: `prices_eur_mwh.all/served` in JSON. The reference column is the common value of nodal price + fee in each retained hour; `reference_identity_max_error` tests that identity. All-hour equal-bus means are comparable across runs; fee-only means and fee-hour SMARD means use different samples. Full-calendar SMARD mean **95.175452 EUR/MWh** (95.18 published), versus **95.152121** on the common solved hours. Public source: https://www.smard.de/page/home/topic-article/444/211756/der-strommarkt-im-jahr-2023 , statistics table; cached hourly filter 4169, `smard_price_2023.csv` and `benchmarks.json` from the first audit.

## Common non-shedding hours: sample-selection check

Take the intersection of fee hours across the four runs; recompute each run's time means on exactly that intersection.

{table(['Run','Common hours','Span','Std','Mean abs fee','Plant gap'], common_rows)}

Evidence: `summary/common_hours.json`. Do not attribute the own-sample span change entirely to repricing: changing scarcity exclusions can change the composition of hours. The rent comparison always includes all solved hours and is not subject to that fee-hour exclusion.

## Excess removed and interaction

Let M0, MA, MB, MAB be baseline, margin, gas, both. Excess E=M0-benchmark. Standalone shares: (M0-MA)/E and (M0-MB)/E; combined: (M0-MAB)/E. Negative values mean worsening; values are not clipped to 0–100%.

Order-averaged (Shapley) reductions:

- A = 0.5 * [(M0-MA) + (MB-MAB)]
- B = 0.5 * [(M0-MB) + (MA-MAB)]
- Removal interaction = MA+MB-MAB-M0 = combined reduction minus standalone reductions. Positive means super-additive removal. Equivalently the conventional outcome interaction MAB-MA-MB+M0 has the opposite sign. Each Shapley allocation assigns half the removal interaction to its cause.

{table(['Metric','Baseline excess','A alone','B alone','Together','A order-average','B order-average','Removal interaction'], attr_rows)}

Evidence: `summary/attribution.json` includes unrounded inputs, absolute reductions and all fractions, and asserts that order-averaged reductions sum to combined removal.

**Benchmark caveats.** The requested **35 EUR/MWh** comparator is used literally. Agora/Fraunhofer's *Local electricity prices in Germany*, English summary, PDF p11–12 / Figure B, gives **69 to 104 EUR/MWh for price plus redispatch charges**, hence a 35 spread. It is not a pure nodal energy-price spread and it covers broad regions rather than individual bus extrema. The earlier same-year example-region pure-price gap was 30 (PDF p10), not 35. Source: https://www.agora-energiewende.org/fileadmin/Projekte/2023/2023-15_DE_Nodal_Agorameter/EN_Summary/A-EW_380_Local_electricity_prices_in_Germany_WEB.pdf . The **EUR 3.3bn** comparator is also used as stipulated (rounded revised 2023 expenditure EUR 3.335bn): https://www.smard.de/page/home/topic-article/444/216636/volumen-und-kosten-gesunken , annual-cost section. Rent versus remedial spending is not an economic identity; these percentages quantify removal of a **numerical model excess**, not proven shares of an observed calibration error.

## Runtime and validation

Fresh subprocesses were used (no inherited HiGHS state or fork-based worker pool), at most **three OPFs concurrently**. Environment: 31 GiB RAM, 8 cores; OMP_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1, POLARS_MAX_THREADS=2. Per-solve peak RSS below is from `/usr/bin/time -v`, not an inferred whole-machine high-water mark. Three-run campaign wall time was **{f(runtime['campaign_wall_seconds']/60, 2)} minutes**; baseline replay is separate. No optional 0.85 solve.

{table(['Run','Pieces','Wall minutes','Median seconds/piece','Max RSS GiB/process','Pieces failing observational checks'], runtime_rows)}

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
'''
    (ROOT / 'sensitivity.md').write_text(text)
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / 'sensitivity.md').write_text(text)
    shutil.copytree(OUT / 'summary', DEST / 'summary', dirs_exist_ok=True)
    for filename in ['input_sha256.json', 'provenance_sha256.json', 'baseline_reproduction.json',
                     'baseline_verification.log', 'requirements-frozen.txt']:
        shutil.copy2(OUT / filename, DEST / filename)
    for filename in ['prepare_sensitivity.py', 'run_sensitivity.py', 'aggregate_sensitivity.py',
                     'verify_baseline.py', 'package_sensitivity.py', 'report_sensitivity.py',
                     'verify_sensitivity.py']:
        (DEST / 'reproduce').mkdir(exist_ok=True)
        shutil.copy2(ROOT / filename, DEST / 'reproduce' / filename)
    shutil.copytree(OUT / 'hours', DEST / 'inputs/hours', dirs_exist_ok=True)
    for margin in ['0.70', '0.85', '1.00']:
        shutil.copytree(OUT / f'network_{margin}', DEST / f'inputs/network_{margin}', dirs_exist_ok=True)
    print(frame.to_string())
    print('Wrote', ROOT / 'sensitivity.md')


if __name__ == '__main__':
    main()
