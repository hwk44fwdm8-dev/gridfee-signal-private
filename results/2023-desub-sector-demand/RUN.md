# 2023 on the substation grid, load placed by demand per sector

Joined output of `gridfee backcast --year 2023 --sector-demand` on the substation
network (`desub`), run in 30 pieces of 292 consecutive hours and concatenated. The
four hours 2023-06-17 20:00 to 23:00 are left out (`skipped_hours.csv`). Same
network, capacity table and `--plant-window year` as `../2023-desub-population/`;
only the placement and hourly shape of load differ.

- **Commit:** `5cb84a57c67ce92c2d2f79db66993390295d86e4` on
  `devin/1795366869-substation-grid`.
- **Command:** `run_piece.sh`, once per piece `00` to `29`.
- **Network and inputs:** `inputs/network/` (`zones.csv`, `lines.csv`) and
  `inputs/shares/` (including `sector_demand.csv`), built with
  `scripts/build_desub_shares.py`.
- **Run:** 2026-11-22.

What it shows (`analysis.txt` holds the full figures):

- All 30 pieces solved. The validation check on net export fails for SE4 in all 30
  pieces, for FR in 13 and for DK2 in 10.
- Load is unserved in 2,071 hours (473 GWh), against 2,350 hours (540 GWh) with the
  population split. Berlin's three 220 kV substations fall from 185 to 122 GWh;
  the other German substations rise from 89 to 126 GWh (Bocklemünd: 718 hours).
- 6,685 hours have a fee signal; 9.4 lines or transformers are full per hour on
  average, 96 hours have two or fewer.
- Modelled gas 62.6 TWh against 51.1 observed; offshore wind 18.9 against 23.5.

Files over 50 MB are gzip-compressed. `dispatch_mw.csv.gz` exceeds GitHub's file
limit and is stored in parts:

```bash
cat dispatch_mw.csv.gz.part-* | gunzip > dispatch_mw.csv
```

Private: built on JAO's Core Static Grid Model. No file, figure or number from this
directory goes into the public repository.
