# 2023 on the substation grid, load placed by population

Joined output of `gridfee backcast --year 2023` on the substation network (`desub`),
run in 30 pieces of 292 consecutive hours and concatenated. The four hours
2023-06-17 20:00 to 23:00 are left out (`skipped_hours.csv`).

- **Commit:** `8ed361b5516d22c1ed42e314a0212f3cf8061e8d` on
  `devin/1795366869-substation-grid`; capacity table
  `data/networks/desub/capacity_by_substation.csv` as of `568500b`.
- **Command:** `backcast_command.txt` (header and the script run per piece),
  `run_piece.sh` as shipped with the output.
- **Network and inputs:** `inputs/network/` (`zones.csv`, `lines.csv`) and
  `inputs/shares/`, built with `scripts/build_desub_shares.py`.
- **Filed:** 2026-11-22, from the files passed between sessions before the
  repository was split.

## Using the files

`gridfee plot`, `redispatch`, `validate` and the viewer read plain `.csv`. Files over
50 MB are gzip-compressed here, and `dispatch_mw.csv.gz` exceeds GitHub's file limit
and is stored in parts. Restore everything from this directory with:

```bash
cat dispatch_mw.csv.gz.part-* > dispatch_mw.csv.gz
gunzip -k *.csv.gz inputs/shares/*.csv.gz
```

`inputs/network/zones.csv` is the network handed to the run. The run used
`--borders-by-tso`, which splits the borders CZ, FR and NL by TSO, so the output
columns include `CZ/50Hertz`, `CZ/TenneT`, `FR/Amprion`, `FR/TransnetBW`,
`NL/Amprion` and `NL/TenneT`, which are not rows of `zones.csv`. A tool that matches
output columns against `zones.csv` (the viewer, the unserved-load map) rejects or
drops these six columns; sum them into `CZ`, `FR` and `NL` first.

## Rerunning

`run_piece.sh` and `backcast_command.txt` are the record of how the run was made,
with the paths of the machine it ran on (`/home/ubuntu/work/desub/...`); they do not
run from a checkout as they are. To rerun, point `--network` and the share options
at `inputs/` (after `gunzip`), choose an `--out`, and pass an `--hours` file per
piece: the hour lists were not kept; they were 30 files of 292 consecutive hours of
2023 in order, without the four skipped hours.

Private: built on JAO's Core Static Grid Model. No file, figure or number from this
directory goes into the public repository.
