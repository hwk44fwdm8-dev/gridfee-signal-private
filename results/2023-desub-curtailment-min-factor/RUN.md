# 2023 fixed substation grid: renewable curtailment minimum factor

Private: this run uses the JAO-based substation grid. No modelled figure or file
from this directory goes into the public repository.

## Inputs and run

- **Run date:** 2026-11-22.
- **Before:** private commit `c1ae257dcb2e9ed9eea17380a0779be429e08898`,
  the legacy grid-run price (hourly market price, floored at zero, plus markup).
- **After:** same private base with the policy and validation from public
  [`0895724`](https://github.com/hwk44fwdm8-dev/gridfee-signal/commit/089572480c108056c0a24ca92937f24040e092d2)
  applied to the private two-run implementation, preserving its block and
  worker arguments. Default: 10 × 25 EUR/MWh plus the redispatch markup on
  renewable reductions; all other pricing and inputs unchanged.
- **Network:** use the electrical values and zone table in
  `../2023-desub-sector-demand/inputs/network/`. Attach voltage from
  `data/networks/desub/branches.csv` at the private commit above (connected rows
  only): verified one-to-one by line ID and both endpoints. Leave voltage blank
  for DC links. Run `python scripts/add_distribution_paths.py --network "$net"`
  to ensure the 110 kV path is present (already in these inputs). No download
  from JAO was made.
- **Other inputs:** regenerate the sector-demand and plant connection shares on
  that network with `python scripts/build_desub_shares.py --network "$net" --out "$shares"`
  and collect SMARD 2023 with `gridfee collect --year 2023 --out "$raw"`. The run
  used the same SMARD collector with parallel prefetch; optional unavailable
  regional renewable series and missing flow hours were not filled.
- **Windows:** 292 hourly snapshots from local midnight on each of 2023-01-01,
  2023-04-01 and 2023-07-01, in Europe/Berlin. Create a CSV with one `hour` column
  of these timestamps (including offsets) for each window. For each model version
  and window, from the private checkout, run:

```bash
gridfee backcast --year 2023 --method two-run --network "$net" --data "$raw" \
  --sector-demand "$shares/sector_demand.csv" \
  --capacity-shares "$shares/capacity_shares.csv" \
  --capacity-factors "$shares/capacity_factors_2023.csv" \
  --generation-shares "$shares/generation_shares.csv" \
  --generation-costs data/costs/generation_costs_2023.csv \
  --plant-efficiency "$shares/plant_efficiency.csv" \
  --fuel-prices data/costs/fuel_prices_2023.csv --plant-window year \
  --borders-by-tso --borders-by-voltage --block-hours 24 --workers 8 \
  --hours "$hours" --out "$out"
```

## Scope of comparison

Compare the same hours in both variants: retain only hours with no unserved load
in either market or grid run in **both** variants (the intersection of
`fee_signal.csv` indexes). Sum positive conventional generator movements
separately from negative conventional, renewable, and import movements in
`redispatch_mw.csv`. Do not net different generator classes or include input flow
clipping or synthetic balancing feed-in.

The model can finish solving and write a full report but still exit nonzero
because of the existing net-export checks. Treat those failures separately from
the redispatch-volume rows, which are informational.

## Results

All six runs wrote their output for all 292 requested hours. The comparison
uses 835 common served hours (January 261, April 284, July 290). Market dispatch
and prices were byte-for-byte identical between the two variants in all three
windows.

| Volume (TWh) | Before | After | Published 2023 (full year) |
| --- | ---: | ---: | ---: |
| Conventional redispatch raised | 2.979335 | 3.158482 | 10.87648 |
| Conventional redispatch lowered | 1.928028 | 2.164498 | 2.97231 |
| Renewable curtailment | 0.976238 | 0.754289 | 10.47942 |
| Import cuts | 0.073324 | 0.225999 | Not available |

The factor reduced renewable curtailment by 22.7% in these hours, with more
conventional redispatch in both directions and about three times as many import
cuts by volume. The net-export check failed for SE4 in all six cases and for
DK2 in the April baseline and all three factor runs. These are checks on the
solved flows, not failures to solve or to produce the volume report.

`comparison.csv` and `comparison_by_window.csv` contain the aggregates.
`common_served_hours.csv` gives the timestamps to select from each window's
`redispatch_mw.csv.gz` to reproduce them. Each window also includes the CLI's
`validation.csv` (the factor run reports its own served hours, which can differ
from the intersection used here).

The published column is the **whole year** and not a sample target; no annual
scaling or comparable-period ratio is implied. It sums Germany's 12 monthly
values from [SMARD's technology and direction breakdown](https://www.smard.de/page/home/topic-article/211972/213384/netzengpassmanagement-je-energietraeger),
using series `s-nepm_re_et-1-1` and `s-nepm_re_et-1-2` from the
[underlying chart data](https://www.smard.de/resource/blob/217306/-/data-csv-data.csv).
Conventional includes pumped storage, and unknown fuel (e.g. exchange trades)
is not included. These published aggregates are not restricted to current-driven
measures. No published import-cuts-only counterpart was identified; the broader
[SMARD 2023 countertrading volume](https://www.smard.de/page/home/topic-article/444/213590/netzengpassmanagement-im-jahr-2023)
is 6.016 TWh and is not treated as an import cut observation.
