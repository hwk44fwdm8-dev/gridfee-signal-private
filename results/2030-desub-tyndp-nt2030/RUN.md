# 2030 desub — TYNDP 2024 National Trends market replay

Private JAO-derived results. Run date: 22 November 2026.
**Indicative until the 2023 backcast is validated; not an investment forecast.**

## Revisions and placement

- Private grid/solver: `296b0d44d83d7a8b19aa445028bcac707c445f46`, fetched from
  `devin/1795366869-substation-grid`; detached execution worktree
  `~/repos/gridfee-signal-private-2030`, with its own venv.
- Public input converter and costs: `c5a9b63c41ca7d0d881e05d096e7ff090990ed88`;
  detached worktree `~/repos/gridfee-signal-tyndp-converter`.
- Includes private PR #3: Neurath F/G to Rommerskirchen and population load divided
  across connected voltage levels; private PR #1: industry at listed large plants.
  PR #1's industry-placement data is present but **not used for load in this run**:
  the requested population-load command has no `--sector-demand` option.
- Does not include the subsequent plant-to-380-kV or eGon-110-kV-load fixes.
- The supplied 2023 baseline used `8ed361b` plus the `568500b` offshore capacity
  overlay, according to its command notes; its placement is pre-fix. It is not a
  like-for-like year-only comparator. See COMPARISON.md and the winter diagnostic.

## Electrical network provenance

With explicit approval, reused `zones.csv` and `lines.csv` from the supplied
`desub_network_and_inputs.tar.gz`, extracted at `~/work/desub2030/network`.
The original workbook/map and NUTS GeoJSON needed for full re-derivation were not
available, and no JAO download was attempted. The following check produced **no
output** (the derivation scripts and electrical topology inputs are unchanged):

```bash
git diff --stat 8ed361b 296b0d4 -- \
  scripts/derive_desub_network.py scripts/derive_desub_substations.py \
  data/networks/desub/buses.csv data/networks/desub/branches.csv \
  data/networks/desub/substations.csv data/networks/desub/dc_links.csv
```

SHA-256:

| Input | Hash |
| --- | --- |
| supplied network archive | `5d6e237328d278ef104d988a37f29bc40f5a48d8fea0320dd696b07adf22c57c` |
| zones.csv | `18010310011483488971a53f4eb9e70ad7e925a0d396a1dcab847e18a23f044c` |
| lines.csv | `c0cf43a2cd2fbf3b1c815f7c1e71b342b15632c968b9e0918d5eedce2f641d39` |

Fresh population load shares were generated with the pinned branch's
`scripts/build_substation_load.py`; then its `scripts/build_desub_shares.py
--network NETWORK --out SHARES --load-shares LOAD_SHARES` regenerated bus-level
shares, efficiencies and reporting weights. The capacity table is the branch's
own corrected table (no overlay). Snapshots of the used network and shares are
included here. Weather files generated incidentally by the share builder are
not used or copied into these result inputs.

## Scenario and accounting assumptions

- Published TYNDP 2024 NT2030 CY2009 Plexos market outcome; DE00 + DEKF combined.
  The public converter reads local market and matching DE00 PEMMDB workbooks.
- Hour k maps to January 1 00:00 + (k−1) hours at fixed UTC+1/CET, no DST.
  Exactly 8,736 hours through December 30 23:00; December 31 is absent, not filled.
  SMARD readers subsequently express these instants in Europe/Berlin.
- Effective load includes storage charging, electrolysis and the published DSR,
  dumping and ENS accounting. Historical 2023 SMARD annual TSO shares divide
  national load and renewable generation; within TSOs, refreshed 2023 spatial
  population/capacity shares place them on buses.
- DKBH is added to 50Hertz_DK2. UK NeuConnect is added to TenneT_NO2 as the approved
  North Sea/NordLink geographical proxy; not physical UK–Norway trade. The
  combined schedule is subject to that existing boundary's capacity clipping.
- No capacity factors passed: the old 2023 weather timestamps do not match the
  scenario. Renewables divide by capacity shares only; no CY2009 spatial weather
  reconstruction is attempted.
- Hydrogen generation maps to gas and uses the gas category's cost. Its separate
  published fuel price is reference-only in the public inputs. Historical
  efficiency classes and VOM are retained; TYNDP NT2030 blended gas/fuel/CO2 prices
  replace 2023 prices, identically for all twelve months.
- `--plant-window year`, unchanged network ratings, `--borders-by-tso`, and the
  original default load-shedding penalty (1000 EUR/MWh). This remains the unchanged
  single-run, scenario-output-bounded backcast, not installed-capacity dispatch.
- The converter's accounting closes before network clipping. The unchanged
  backcast clips exchanges to existing ratings and may curtail generation or
  shed load, including at boundary buses. Its realized exchanges therefore need
  not equal the published schedules. Unserved hours are excluded from fee signals
  but retained in flow, dispatch, nodal-price and load-shedding outputs.

## One-command rerun

From this directory (or invoke run.sh with its full path):

```bash
bash run.sh 296b0d44d83d7a8b19aa445028bcac707c445f46
```

The script takes a grid commit, checks out that commit in the dedicated clean
worktree, builds fresh shares, runs the pinned public converter, divides all
8,736 timestamps into 30 consecutive pieces (first six 292 hours, rest 291), runs
piece 00 first then three pieces concurrently, and joins them. Set `JOBS=1` for
serial execution. It uses `~/work/desub2030/run-<argument>` for intermediate/output
files. To repeat under a newer grid commit, pass that commit (fetch it first).
The approved electrical-network reuse is unchanged; if a future revision changes
electrical topology or derivation, regenerate/provide the network via `SOURCE`
instead of assuming this equivalence still holds.

Environment overrides: `PRIVATE_REPO`, `PUBLIC_REPO`, `GRID`, `CONVERTER`, `WORK`,
`SOURCE` (network and raw2023 parent), and `TYNDP` (local source workbook parent).
There are no input downloads. A missing dedicated venv is created and installed
with the pinned grid's development dependencies plus openpyxl. For an offline
rerun, the venv and input workbooks must already be present.

Exact per-piece command (`NN=00..29`), also captured verbatim in logs/*.command.json:

```bash
G=$HOME/repos/gridfee-signal-private-2030
C=$HOME/repos/gridfee-signal-tyndp-converter
W=$HOME/work/desub2030/run-296b0d4
S=$W/shares
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /usr/bin/time -v \
  -o "$W/piece$NN.time" "$G/.venv/bin/gridfee" backcast \
  --year 2030 --data "$W/raw2030" --network "$W/network" \
  --population-shares "$S/population_shares.csv" \
  --capacity-shares "$S/capacity_shares.csv" \
  --generation-shares "$S/generation_shares.csv" \
  --generation-costs "$C/data/costs/generation_costs_2030.csv" \
  --plant-efficiency "$S/plant_efficiency.csv" \
  --fuel-prices "$C/data/costs/fuel_prices_2030.csv" \
  --plant-window year --borders-by-tso --hours "$W/hours/$NN.csv" \
  --report-zones "$S/report_zones.csv" --report-weights "$S/report_weights.csv" \
  --out "$W/piece$NN" > "$W/piece$NN.log" 2>&1
```

Modes `prepare`, `first`, `remaining`, `join`, `winter` allow staged operation.
The optional `winter` mode runs the first 292 hours of 2023 on the same grid and
shares, with historical 2023 costs and without capacity factors in either year.
It is a small common-placement diagnostic, not a replacement full-year baseline.

Postprocessing (with the dedicated grid venv):

```bash
python compare.py "$W" "$HOME/work/desub2030/joined" COMPARISON.md
python package.py "$W"
```

The join concatenates hourly CLI tables in piece order, checks unique timestamps,
copies identical PTDF/clipping/skipped-hour tables once, and recomputes both signal
summaries over the joined signal/classification tables. Per-piece validation CSVs
are not concatenated as if hourly; their Markdown reports are archived in logs.
The 2023 tar's redispatch analysis/auxiliary raw export is not a solver output and
is not fabricated for 2030. Every hourly result preserves the CLI's columns and
its distinction between solved and served-only hours.

## Validation, resources and viewing

Post-solve validation failures are retained, not waived by changing tolerances.
The CLI can exit 1 after writing a complete solution because its validation
compares wind shares and realized exchanges to the replay reference. The pipeline
accepts only that explicitly identified validation-only exit, after verifying all
requested hours and finite solver tables. Any other exit or missing/nonfinite
solver output aborts. Individual reports, exit codes, commands and `/usr/bin/time`
measurements are included under logs/. These results must not be called validated.

First piece: 292 solved hours, wall time 80.35 seconds, peak RSS 6,280,868 KiB
(5.99 GiB), no swap. Machine: 31 GiB RAM, 8 CPUs, no swap. Three concurrent pieces
were chosen conservatively from this measurement. Full measurements are in logs.
Environment: Python 3.12.16, PyPSA 1.4.0, HiGHS 1.16.0, pandas 3.1.1,
NumPy 2.5.5; environment.txt records installed dependencies. PyPSA emits a
pandas-string-dtype FutureWarning; the dedicated venv is loaded correctly, and
this is the package's forward-compatibility warning, not a missing environment.

Public-main viewer revision: `eedcd70fc2c3f832d6888a3634c1ad48334bccf8`.
`check_viewer.py` invokes its actual `_load` function headlessly, including TSO
boundary restoration. No UI testing. CSVs over 50 MB are gzip-compressed; since
this viewer does not read CSV.gz directly, equivalent Parquet files are retained
for any compressed tables it needs. Other compressed CSVs can be read directly
with pandas or decompressed. OUTPUT-MANIFEST.json records uncompressed hashes.

The dispatch gzip is larger than GitHub's individual-file limit and is stored as
50,000,000-byte binary parts under `dispatch_mw.csv.gz.parts/`. Reconstruct without
changing its CSV rows or columns with:

```bash
bash restore_dispatch.sh /path/to/dispatch_mw.csv.gz
```

This concatenates the ordered gzip bytes and checks their CRC with `gzip -t`.
All original hourly tables are also present uncompressed under the working
`run-296b0d4/joined/` directory. The compact archived winter piece is included in
`winter2023/`; its reports and timing are also in logs.

## Completed run outcome

All 30 pieces contain finite solver outputs for their full requested hours:
8,736 solved hours, no missing/infeasible solver hours. All 30 returned the
documented post-solve validation-only exit 1. There were 6,691 hours with unserved
load, totaling 46,822,184.6281 MWh (including boundary buses); only 2,045 served
hours enter the fee signal. **This is not a validated replay result.**
For example, piece 00 passed only 5/13 tolerance checks: its wind north share
and several realized border exchanges differ from the replay reference. No
validation tolerance or solver behavior was changed to suppress these failures.
The reports must accompany any use of these results.

Piece wall times ranged 78.82–109.34 seconds; peak RSS ranged 6,268,136–6,443,676
KiB (5.98–6.15 GiB). The same-grid 2023 winter diagnostic solved 292 hours in
79.40 seconds with peak RSS 6,921,656 KiB; 48 hours had unserved load.

Headless public-main `_load` succeeded for both the supplied 2023 result directory
and this final compressed/Parquet 2030 result directory, including the TSO-split
network restoration: respectively 8,756/6,406 and 8,736/2,045 solved/signal hours.
No UI test was performed. The actual loader checks also verify finite numeric
tables, timestamp uniqueness, matching solved-hour coverage and network columns.
