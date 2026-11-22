# 2023 desub margin × observed-gas sensitivity

Private JAO-derived model results. Nothing in this directory is for the public
repository. Read `sensitivity.md` for the answer, assumptions, benchmark caveats,
observational-validation failures, and the evidence map.

## Branches and code

- Source repository: `hwk44fwdm8-dev/gridfee-signal-private`.
- Code branch: `devin/1795373811-margin-gas-sensitivity`, commit `9603da0`.
  Parent/source substation head: `5cb84a57c67ce92c2d2f79db66993390295d86e4` on
  `devin/1795366869-substation-grid`.
- Results branch: `devin/1795374039-margin-gas-results`, branched directly from
  private `main`, commit `4569055`. This branch contains results, not the gas-cap
  implementation; use the code branch to reproduce the solves.
- Run date: 2026-11-22 (UTC). Exact epoch start/finish times, elapsed seconds and
  commit for each piece are in `summary/executions.csv` and raw `execution.json`.
- The supplied baseline command names commit
  `8ed361b5516d22c1ed42e314a0212f3cf8061e8d`. Replay piece 00 reproduced all five
  physical/dual tables exactly and fees within 2.83e-12 EUR/MWh. That replay began
  with the optional-cap patch uncommitted on 5cb84a5; the unchanged patch was
  subsequently committed as 9603da0. The cap was off. All sensitivity pieces ran
  on committed 9603da0.

## Inputs and environment

Working root: `/home/ubuntu/work/desub_check` (persistent, not `/tmp`). The supplied
attachments were extracted into `joined/`, `network/`, `shares/`, and `data/raw/`.

Attachment filenames:

- `desub_2023_population.tar.gz`: attached baseline outputs, reused rather than
  rerunning the year.
- `desub_network_and_inputs.tar.gz`: network and unchanged share/efficiency/
  capacity-factor/reporting inputs.
- `smard_cache_2023.tar.gz`: cached SMARD load, generation and cross-border series.
- `backcast_command.txt`: original invocation.

`provenance_sha256.json` records attachment hashes, the exact redispatch plant
mapping, original redispatch export, SMARD price series, and branch-kind lookup.
`input_sha256.json` records all original model input CSVs and the two repository
cost tables. No generation-share or plant-location inputs were changed. The raw
netztransparenz export is deliberately **not included in Git**; recover it from the
original attachment/local working root and verify its recorded hash.

`requirements-frozen.txt` pins the installed Python environment; Python 3.12.16,
PyPSA 1.4.0, HiGHS 1.16.0. The machine had 31 GiB RAM / 8 cores / no swap.

## Commands

The original local paths below are intentional. `reproduce/` contains the scripts
as run: copy them to the working root (their `__file__` directory), restore the
inputs above, and adjust the repository constants if cloning elsewhere. Run on
the **code branch**, not on this results-only branch.

```sh
# In /home/ubuntu/repos/gridfee-signal-private, code branch at 9603da0:
.venv/bin/pip install -e '.[dev]'
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pytest

# Make the 30 UTC-safe hour lists and independent rating copies.
.venv/bin/python /home/ubuntu/work/desub_check/prepare_sensitivity.py

# Replay 292 baseline hours. Exit 1 may be a documented observational-check
# failure AFTER all solved outputs were written, not an LP failure.
.venv/bin/python /home/ubuntu/work/desub_check/run_sensitivity.py \
    --runs baseline --pieces 0 --workers 1
.venv/bin/python /home/ubuntu/work/desub_check/verify_baseline.py

# Full interventions, 30 pieces each; fresh executable per solve, no fork pool.
.venv/bin/python /home/ubuntu/work/desub_check/run_sensitivity.py \
    --runs margin gas both --workers 3

# Aggregate baseline and each completed scenario. The execution actually did
# this incrementally while later scenarios were still solving.
.venv/bin/python /home/ubuntu/work/desub_check/aggregate_sensitivity.py \
    --runs baseline margin gas both
.venv/bin/python /home/ubuntu/work/desub_check/report_sensitivity.py

# All CLI CSVs are stored as deterministic gzip files per results/README.md.
.venv/bin/python /home/ubuntu/work/desub_check/package_sensitivity.py \
    --runs baseline margin gas both
```

The runner's exact CLI command for every piece is in raw `execution.json`. Its
template, with `R=/home/ubuntu/work/desub_check`, is:

```sh
.venv/bin/gridfee backcast --year 2023 --data "$R/data/raw" \
  --network "$R/sensitivity/network_1.00" \
  --population-shares "$R/shares/population_shares.csv" \
  --capacity-shares "$R/shares/capacity_shares.csv" \
  --capacity-factors "$R/shares/capacity_factors_2023.csv" \
  --generation-shares "$R/shares/generation_shares.csv" \
  --plant-efficiency "$R/shares/plant_efficiency.csv" \
  --report-zones "$R/shares/report_zones.csv" \
  --report-weights "$R/shares/report_weights.csv" \
  --generation-costs data/costs/generation_costs_2023.csv \
  --fuel-prices data/costs/fuel_prices_2023.csv \
  --plant-window year --borders-by-tso \
  --hours "$R/sensitivity/hours/00.csv" --out "$R/sensitivity/both/piece00" \
  --cap-gas-to-observed
```

For baseline/gas, use `network_0.70`; for margin/both, `network_1.00`.
`--cap-gas-to-observed` is only enabled for gas/both. The 0.85 rating copy was
prepared but not solved. Hour lists contain 292 consecutive hours except the
piece containing the four originally omitted hours (8,756 solved hours total).

Rating copies multiply only AC-line and transformer capacity by margin/0.7;
susceptance, topology and the four DC capacities are unchanged. Increasing border
AC capacities also reduces preprocessing clipping of observed exchanges; this is
documented and quantified in the report, not hidden as a pure internal-grid test.

Environment for each subprocess:

```text
OMP_NUM_THREADS=2
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
POLARS_MAX_THREADS=2
```

## Outputs and checks

- `summary/summary.csv`, `all_metrics.json`: main tables at full precision.
- `summary/attribution.json`: standalone, combined, order-averaged contributions
  and interaction, with formulas and denominators in the report.
- `summary/common_hours.json`: same fee-hour sample across all four runs.
- `summary/<scenario>/`: bus means, hourly rents/shedding/dispatch/price means,
  plant-gap series and detailed metric distributions; compressed fees.
- `summary/executions.csv`, `runtime.json`: runtimes, memory and the actual
  observational-check failure descriptions. Do not read CLI exit 1 as a failed LP
  without inspecting `run.log` and `validation.md`.
- `raw/<scenario>/pieceNN/`: all CLI output tables (CSV.gz), log, validation report
  and execution metadata. Baseline reused concatenated tables are under
  `raw/baseline_reused/`; replay outputs under `raw/baseline_replay/piece00/`.
- The reused baseline `dispatch_mw.csv` is split by 292 original data lines into
  `dispatch_mw.partNN.csv.gz`, repeating its original header. This is a storage
  split of the already-concatenated file, not a reconstruction of original piece
  boundaries after the four missing hours. Concatenate data lines in numeric part
  order, keeping only the first header, to recover the original byte content.
- `output_sha256.json` records stored and decompressed hashes for all packaged
  raw outputs. Identical PTDF CSVs are deterministically gzipped, so Git deduplicates
  their identical content. No file exceeds GitHub's 100 MB limit.
- `baseline_reproduction.json` / `baseline_verification.log`: baseline comparison.
- `reproduce/`: preparation, runner, baseline verification, aggregation, packaging
  and reporting scripts. Model-code tests belong to commit 9603da0.

Aggregation asserts finite tables, unique timestamps, matching OPF tables, all
8,756 hours, exact correspondence of fee hours to non-shedding hours, and the
Shapley adding-up identity. The final check also verifies cap residuals, rent
decomposition and the packaged gzip hashes. These are numerical/structural checks,
**not** a claim that the observational validation tolerances passed.

The software test result was 279 passed, 1 skipped, 1 warning; ruff check and format
check passed. Exact output is in `sensitivity.md`. No PR was created.
