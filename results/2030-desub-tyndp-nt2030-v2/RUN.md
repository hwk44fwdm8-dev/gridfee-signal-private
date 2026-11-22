# NT2030 CY2009 replay, v2: documented plant connections and voltage-split borders

Private JAO-derived results; no data from here belongs in the public repository.

## Versions and scope

- Grid/execution: private main `503839c018876c8ee7c2407891c94eb8c9a664a7`
  (merge of #8). Includes placement fixes #1 #3 #5 #7, and #8 voltage borders.
- **Does not include #11's Siems–Lübeck distribution path.** See v3 separately.
- eGon 110 kV load placement was dropped. Population uses nearest substation
  within its NUTS2 region; multi-voltage substations split load between connected
  levels. Fresh shares use this commit's scripts and documented plant connections.
- Public converter/costs: `c5a9b63c41ca7d0d881e05d096e7ff090990ed88`.
- Public viewer checked: `eedcd70fc2c3f832d6888a3634c1ad48334bccf8`.

## Network and preparation

Main has no `data/networks/desub/lines.csv`. Its committed backcast-ready network
is `results/2023-desub-sector-demand/inputs/network/{zones,lines}.csv`, documented
in that result's RUN.md. V2 copies those files from the pinned worktree, NOT the
supplied tarball. No JAO network rebuild was attempted.

That lines.csv lacks voltage. Applied the owner-supplied attachment
`8d217346-b3bc-44d0-bab1-e0db6e565cce/add_voltage.py` (copied here; style-normalized)
from the pinned private root, matching line IDs to connected branches.csv rows.
Exactly four DC links keep empty voltage. This annotation changes no electrical
ratings, endpoints or susceptances.

Prepared network SHA-256:

```text
eb9441071cb0a9b399dad90fc3ee7ad058528fce112f4f1424fc1c0a4d97b1a7  lines.csv
18010310011483488971a53f4eb9e70ad7e925a0d396a1dcab847e18a23f044c  zones.csv
```

Before the remaining 29 pieces, piece00 solved all 292 hours and proved the flag
took effect. Its clipped_exchange.csv contains (annual clipping diagnostics are
computed from full-year inputs even for a selected hours piece):

```csv
FR/Amprion@220,197.4,230.72520691982393,6068,198398.9734882116
FR/Amprion@380,2506.4,2929.53221187359,6068,2519084.0281198234
FR/TransnetBW@220,293.4,326.745771071728,5999,197420.48529989092
FR/TransnetBW@380,1179.0,1312.996810134858,5999,793315.447063979
```

## Reproduction

Prerequisites: local raw2023 and TYNDP source workbooks as in the first run;
the pinned repositories and standard Python development dependencies. All source
paths are configurable with SOURCE, TYNDP, GRID, CONVERTER and WORK. Converter
checks preserve its pinned version; it does not download anything.

```bash
bash results/2030-desub-tyndp-nt2030-v2/run.sh 503839c all
```

This copies/annotates the committed network, rebuilds population shares using
`scripts/build_substation_load.py`, builds all shares with
`scripts/build_desub_shares.py --network ... --out ... --load-shares ...`, replays
the converter, runs 30 consecutive pieces (8,736 hours), and joins them. First
piece measured separately; JOBS defaults to 3, one BLAS/OMP thread per solve.
No v1 outputs are overwritten. Exact per-piece CLI arguments are saved in
`logs/pieceNN.command.json`; their shell equivalent is the first run command,
with fresh v2 paths and **`--borders-by-tso --borders-by-voltage`** adjacent.
No capacity factors, no sector-demand CLI flag, plant-window year as before.

For analysis/packaging (after the solve chain; use the worktree's Python):

```bash
DIR=results/2030-desub-tyndp-nt2030-v2
WORK=$HOME/work/desub2030/run-v2-503839c
PY=$HOME/repos/gridfee-signal-private-2030-v2/.venv/bin/python
$PY "$DIR/viewer_network.py" "$WORK"
$PY "$DIR/package.py" "$WORK"
$PY "$DIR/compare_v2.py" "$WORK" "$HOME/work/desub2030/run-296b0d4" \
  "$HOME/work/desub2030/joined" "$HOME/work/desub2030/network"
$PY results/2030-desub-tyndp-nt2030/unserved.py --voltage \
  --grid "$HOME/repos/gridfee-signal-private-2030-v2" --work "$WORK" --out "$DIR" \
  --converter "$HOME/repos/gridfee-signal-tyndp-converter" \
  --baseline "$HOME/work/desub2030/joined" \
  --winter "$HOME/work/desub2030/run-296b0d4/winter2023"
$PY "$DIR/verify_outputs.py" "$DIR"
```

## Interpretation and output format

Same TYNDP NT2030 CY2009 market replay, DE00+DEKF, fixed CET, 8,736 hours through
December 30; no December 31 imputation. Historical 2023 TSO shares; hydrogen
aggregated with gas; DKBH→50Hertz_DK2; UK→TenneT_NO2 (NordLink proxy), not a new
UK boundary. Imports are curtailable and exports are sheddable boundary load.
Validation-only exit 1 is retained only after checking exact requested timestamps
and finite dispatch/flow/prices/shedding/shadow outputs; any other error aborts.
This remains indicative until the 2023 method and placements are validated.

Joined CSV set matches the first run: larger CSVs are gzip-compressed; dispatch
archives over the Git limit are split, restored with restore_dispatch.sh. The
uncompressed SHA-256 manifest covers all joined CSVs. flows_mw.parquet supports
the public viewer without manual CSV decompression.

`network/` is the pre-split solver input. `viewer-network/` serializes the exact
TSO+voltage-split network used for the solve (same line IDs and ratings). Older
public-main viewer eedcd70 rejects the voltage column and restores only TSO
boundaries automatically. The viewer copy omits voltage metadata (endpoints
already encode the voltage split), keeping identical electrical parameters. Use
`--network .../viewer-network` for this result. This is metadata serialization,
not a different solve or a viewer code patch. No UI/visual testing is requested.

See CHECKS.md for final execution/validation statistics and loader output,
COMPARISON.md for signal/price metrics and UNSERVED.md for the full breakdown.
