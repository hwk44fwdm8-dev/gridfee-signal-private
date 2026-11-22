# NT2030 CY2009 replay v3: Siems–Lübeck distribution path

Private JAO-derived results. Do not copy data/numbers to the public repository.

## Versions, assumptions and scope

- Grid/execution: private main `e285f931a1cfe627814617ed4540638684c588ba`,
  merge of #11. Includes #1 #3 #5 #7 #8 and #11's distribution path.
- Public converter/costs: `c5a9b63c41ca7d0d881e05d096e7ff090990ed88`.
- Comparison v2: `503839c018876c8ee7c2407891c94eb8c9a664a7`, without #11.
- Same year/window/method as v2: NT2030 CY2009 DE00+DEKF replay, fixed CET;
  8,736 hours through December 30, no December 31 imputation; 2023 TSO/spatial
  shares, hydrogen aggregated with gas, DKBH→50Hertz_DK2, UK→TenneT_NO2 proxy.
- eGon 110 kV load placement was dropped; load follows the nearest-substation
  population rule within NUTS2 and is split across connected voltage levels.
  Fresh shares include documented plant grid connections. No capacity factors.
- This specific distribution-path equivalent does NOT introduce general eGon
  load placement or model the full 110 kV grid.

## Network preparation and verified difference from v2

Copied `results/2023-desub-sector-demand/inputs/network/` from the pinned main
worktree, not the old attachment. No `data/networks/desub/lines.csv` exists.
The committed result network lacks voltage. From pinned repo root:

1. Apply owner-provided `add_voltage.py` (copied here, style-normalized); match
   line IDs to `data/networks/desub/branches.csv`; four DC links remain blank.
2. Run `python scripts/add_distribution_paths.py --network <work>/network`.

The latter uses main's `data/networks/desub/distribution_paths.csv` and adds:

```csv
line_id,from_zone,to_zone,susceptance_mw_per_rad,capacity_mw,voltage_kv
siems-luebeck-110,siems-380,luebeck-220,1778.3,280.0,110.0
```

The 280 MW rating is 4 × 100 MW × 0.7, a conservative equivalent, not measured
transfer capability. Susceptance is assumed from the specified parallel path
so that flow sharing follows ratings. Read main's distribution_paths.csv source
notes and script. The source table is retained here as provenance.

Prepared inputs were independently compared before the remaining solve:

```text
V2/V3 INPUT EQUALITY: PASS shares/raw byte-identical; all original electrical lines equal within 1e-9; exactly one additional path
```

All original line parameters/endpoints match to 1e-9 (CSV read/write tolerance).
Zones and hours are unchanged. No other backcast/placement source change occurs
between the pinned main commits; the changed network path is the intentional
v3-v2 intervention. Solver degeneracy can still redistribute individual buses'
shedding/dispatch among equivalent optima; total changes are the stronger metric.

First piece solved 292 finite hours. Voltage-split borders verified before the
remaining 29 pieces, with clipped_exchange.csv evidence:

```csv
FR/Amprion@220,197.4,230.72520691982393,6068,198398.9734882116
FR/Amprion@380,2506.4,2929.53221187359,6068,2519084.0281198234
FR/TransnetBW@220,293.4,326.745771071728,5999,197420.48529989092
FR/TransnetBW@380,1179.0,1312.996810134858,5999,793315.447063979
```

## Exact run and reproduction

```bash
bash results/2030-desub-tyndp-nt2030-v3/run.sh e285f93 all
```

Work defaults to `$HOME/work/desub2030/run-v3-e285f93`, separate from all earlier
runs. Uses its own execution worktree/venv. Stages: committed network copy,
add_voltage.py, add_distribution_paths.py, build_substation_load.py,
build_desub_shares.py, pinned converter, 30 consecutive pieces, join. SOURCE,
TYNDP, GRID, WORK and CONVERTER override local paths; prerequisites match v2.
Exact arguments are in `logs/pieceNN.command.json`. The CLI has adjacent
`--borders-by-tso --borders-by-voltage`, `--plant-window year`; no sector-demand
CLI override, no capacity factors. Three workers by default, BLAS/OMP one thread.
First piece measured/checked separately; the other 29 ran only after verification.

Post-processing (using v3 worktree Python):

```bash
DIR=results/2030-desub-tyndp-nt2030-v3
COMMON=results/2030-desub-tyndp-nt2030-v2
WORK=$HOME/work/desub2030/run-v3-e285f93
PY=$HOME/repos/gridfee-signal-private-2030-v3/.venv/bin/python
$PY "$COMMON/viewer_network.py" "$WORK"
$PY "$DIR/package.py" "$WORK"
$PY "$DIR/compare_v3.py" "$WORK" "$HOME/work/desub2030/run-v2-503839c" \
  "$HOME/work/desub2030/run-296b0d4" "$HOME/work/desub2030/joined" \
  "$HOME/work/desub2030/network"
$PY results/2030-desub-tyndp-nt2030/unserved.py --voltage \
  --grid "$HOME/repos/gridfee-signal-private-2030-v3" --work "$WORK" --out "$DIR" \
  --converter "$HOME/repos/gridfee-signal-tyndp-converter" \
  --baseline "$HOME/work/desub2030/joined" \
  --winter "$HOME/work/desub2030/run-296b0d4/winter2023"
$PY "$COMMON/verify_outputs.py" "$DIR"
```

## Interpretation, validation and viewer

All post-solve reference-validation failures are retained in logs, not hidden by
changing tolerances. The pipeline accepts exit 1 only for the documented
validation-failure marker and complete finite requested solver outputs; other
failures stop it. This remains indicative, not validated. Boundary shedding is
unmet modeled exports, not German consumer demand. Comparisons with original
2023/first 2030 also change placement and border model and are not clean controls.

Large CSVs compressed and dispatch gzip split below the Git hard limit, with
SHA-256 manifest and restore_dispatch.sh. flows_mw.parquet is viewer-readable.
`network/` is annotated pre-split input; `viewer-network/` serializes the identical
solved split network with legacy-compatible columns for public viewer eedcd70
(it predates voltage metadata). Pass `--network .../viewer-network` to that viewer;
using the annotated input network directly fails on its voltage column. No viewer
code changes or UI/visual tests were made. See CHECKS.md for loader output.

The viewer dependency environment is the public repository's existing venv
(execution worktrees intentionally contain only backcast dependencies):

```bash
PYTHONPATH=$HOME/repos/gridfee-signal-viewer-main/src \
  $HOME/repos/gridfee-signal/.venv/bin/python \
  results/2030-desub-tyndp-nt2030/check_viewer.py \
  "$DIR/viewer-network" "$DIR"
```
