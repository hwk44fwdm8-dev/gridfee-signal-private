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

Files over 50 MB are gzip-compressed. `dispatch_mw.csv.gz` exceeds GitHub's file
limit and is stored in parts:

```bash
cat dispatch_mw.csv.gz.part-* | gunzip > dispatch_mw.csv
```

Private: built on JAO's Core Static Grid Model. No file, figure or number from this
directory goes into the public repository.
