# Comparison: 2030 v2 vs first replay and 2023

V2 uses private main `503839c` (#1 #3 #5 #7 #8), fresh population/plant shares
and TSO+voltage-split borders, with the repository's sector-demand result network
annotated by add_voltage.py. First replay uses `296b0d4` (#1 #3), the supplied
network and TSO-only borders. 2023 is the supplied `8ed361b` pre-fix population
baseline with its capacity overlay. Several changes occur together: this is NOT
an isolated test of voltage splitting or a year-only comparison. No 2023 rerun
was made on v2; winter2023 in UNSERVED.md is the earlier 296b0d4 diagnostic.

Signal statistics pool internal bus-hours on served-only snapshots; nodal prices
include penalty/unserved hours. Physical line limits use 0.001 MW tolerance and
include boundary branches and all solved hours. Published replay has 8,736 hours,
fixed CET, ends December 30. Source 2023 has 8,756 solved hours. Boundary shedding
is unmet modeled export, not German consumer demand (see UNSERVED.md).

## Headline

| Metric | 2023 baseline | 2030 first | 2030 v2 |
| --- | --- | --- | --- |
| Solved hours | 8,756.0000 | 8,736.0000 | 8,736.0000 |
| Signal hours (served only) | 6,406.0000 | 2,045.0000 | 2,408.0000 |
| Hours with any nonzero signal (>1e-6 EUR/MWh) | 6,388.0000 | 2,045.0000 | 2,408.0000 |
| Mean signed signal EUR/MWh | 3.2443 | 6.7934 | 7.6151 |
| Mean absolute signal EUR/MWh | 14.1956 | 34.4910 | 31.8809 |
| Signal p1 EUR/MWh | -79.6589 | -162.2874 | -107.6040 |
| Signal p5 EUR/MWh | -28.4438 | -58.6322 | -49.4255 |
| Signal p50 EUR/MWh | 1.6890 | -1.0678 | -2.5894 |
| Signal p95 EUR/MWh | 51.0366 | 106.4345 | 104.2868 |
| Signal p99 EUR/MWh | 107.5333 | 148.3850 | 146.1476 |
| Unserved-load hours (>1e-6 MW total) | 2,350.0000 | 6,691.0000 | 6,328.0000 |
| Unserved energy MWh | 540,554.4772 | 46,822,184.6281 | 39,978,485.8488 |
| Hours with >=1 line at limit (1e-3 MW tolerance) | 8,745.0000 | 8,736.0000 | 8,736.0000 |
| Hours with >=1 priced constraint (>1e-6) | 8,738.0000 | 8,736.0000 | 8,736.0000 |
| Mean nodal price EUR/MWh (all buses/hours) | 120.5917 | 353.8995 | 305.9197 |
| Nodal price p1 EUR/MWh | 0.0000 | -58.3084 | -68.6693 |
| Nodal price p5 EUR/MWh | 46.3531 | 0.0000 | 0.0000 |
| Nodal price p50 EUR/MWh | 104.6173 | 179.7638 | 136.2975 |
| Nodal price p95 EUR/MWh | 221.7750 | 993.3649 | 994.6924 |
| Nodal price p99 EUR/MWh | 482.8183 | 1,058.0479 | 1,030.1284 |
| Minimum nodal price EUR/MWh | -1,418.3937 | -2,176.6633 | -2,315.5608 |
| Maximum nodal price EUR/MWh | 1,716.4724 | 3,137.7221 | 3,016.2715 |

## 2023 baseline

### Most congested lines

| Metric | hours_at_limit | priced_hours |
| --- | --- | --- |
| 11T0-0000-1388-P | 6147 | 6144 |
| 10T-DE-FR-00004C | 6028 | 6027 |
| 11TD2T000000172L | 5380 | 3027 |
| 11T0-0000-1394-X | 5029 | 5029 |
| 11TD8L301------I | 4564 | 4539 |
| 11TD2T000000219L | 3631 | 3618 |
| 10T-DE-FR-00003E | 3590 | 3590 |
| 11TD8T401THY12-2 | 3473 | 3473 |
| 11TD8L306------F | 3290 | 3290 |
| 11T0-0000-0003-J | 3115 | 3115 |

### Top 10 Substation buses

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| herrenwyk-baltic-cable-380 | 81.7962 |
| siems-380 | 81.7962 |
| diele-220 | 47.7193 |
| siems-220 | 46.8055 |
| pasewalk-220 | 46.6272 |
| pleinting-220 | 44.7983 |
| emden-borssum-220 | 41.7865 |
| emden-o-220 | 41.4156 |
| doerpen-w-380 | 39.0447 |
| lubmin-220 | 38.6219 |

### Top 10 Report zones

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| DE03 | 25.1034 |
| DE15 | 23.5456 |
| DE08 | 22.8748 |
| DE07 | 22.2078 |
| DE09 | 10.4937 |
| DE05 | 7.7651 |
| DE04 | 5.1525 |
| DE12 | 5.0431 |
| DE06 | 4.9188 |
| DE13 | 3.7620 |

## 2030 first

### Most congested lines

| Metric | hours_at_limit | priced_hours |
| --- | --- | --- |
| 11T0-0000-1498-G | 8137 | 8137 |
| nordlink | 7090 | 6990 |
| 11TD2T000000096B | 6935 | 6935 |
| 10T-DE-FR-00004C | 6813 | 6813 |
| 11TD8L306------F | 6619 | 6604 |
| 11T0-0000-0280-N | 6406 | 6406 |
| 10T-DE-FR-00003E | 5647 | 5627 |
| 11TD2T000000209O | 5603 | 5053 |
| 11T0-0000-0617-A | 5540 | 5540 |
| 11TD8L301------I | 5177 | 5177 |

### Top 10 Substation buses

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| pasewalk-220 | 244.6050 |
| bertikow-220 | 191.5378 |
| herrenwyk-baltic-cable-380 | 113.8589 |
| siems-380 | 113.8589 |
| siems-220 | 107.9945 |
| bentwisch-220 | 98.1058 |
| diele-220 | 96.0287 |
| guestrow-220 | 94.8122 |
| luedershagen-220 | 94.5475 |
| doerpen-w-380 | 94.3525 |

### Top 10 Report zones

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| DE07 | 73.2154 |
| DE03 | 72.5855 |
| DE15 | 63.0295 |
| DE08 | 58.1227 |
| DE09 | 25.5264 |
| DE01 | 8.3218 |
| DE02 | 7.5906 |
| DE13 | 6.0879 |
| DE05 | 5.3780 |
| DE10 | 0.8034 |

## 2030 v2

### Most congested lines

| Metric | hours_at_limit | priced_hours |
| --- | --- | --- |
| 11T0-0000-1498-G | 7820 | 7820 |
| nordlink | 7042 | 6991 |
| 11TD8L306------F | 6719 | 6710 |
| 11T0-0000-0617-A | 6302 | 6302 |
| 11TD8L301------I | 6001 | 6001 |
| 10T-AT-DE-000037 | 5436 | 5434 |
| 10T-DE-FR-00004C | 5329 | 5227 |
| 10T-DE-FR-00003E | 5296 | 5223 |
| 11T0-0000-0966-F | 5155 | 5155 |
| 10T-DE-FR-00002G | 5119 | 5116 |

### Top 10 Substation buses

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| pasewalk-220 | 245.6425 |
| bertikow-220 | 190.9709 |
| herrenwyk-baltic-cable-380 | 110.1644 |
| siems-380 | 110.1644 |
| siems-220 | 103.6537 |
| doerpen-w-380 | 88.8249 |
| rhede-380 | 88.0625 |
| hamburg-nord-380 | 86.2718 |
| diele-220 | 86.2345 |
| diele-380 | 86.2345 |

### Top 10 Report zones

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| DE03 | 73.7815 |
| DE07 | 71.4434 |
| DE15 | 60.6353 |
| DE08 | 56.6334 |
| DE09 | 25.3324 |
| DE02 | 7.0262 |
| DE01 | 5.5045 |
| DE05 | 4.0815 |
| DE10 | -0.3506 |
| DE13 | -1.8240 |
