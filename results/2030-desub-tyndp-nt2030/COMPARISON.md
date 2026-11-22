# 2030 NT replay versus 2023 population backcast

**Indicative only until the 2023 backcast is validated.** This is not a clean year-only comparison.
The supplied 2023 baseline ran solver commit `8ed361b` with the capacity-table overlay from
`568500b` (per its command notes), pre-fix placement, and 2023 weather capacity factors.
2030 ran grid commit `296b0d44d83d7a8b19aa445028bcac707c445f46`, including PR #3
(Neurath F/G to Rommerskirchen and load split across voltage levels) and PR #1
(industry placement data), without weather capacity factors. The command remains
population-load based; PR #1's sector-demand industry allocation is **not activated**
because no `--sector-demand` flag is added. Plant-to-380-kV and eGon-110-kV fixes are not included.
Differences mix scenario, costs, weather treatment, placement and coverage (2023 has 8,756
solved hours; 2030 has 8,736 fixed-CET hours ending December 30).

Signals are signed EUR/MWh across internal substation voltage buses, equally weighted
over available bus-hours; served hours only. Top lists rank largest signed mean, not
absolute values. Report zones use the CLI's supplied population weights. A physical
line is at limit when abs(flow) >= capacity - 0.001 MW; counts include unserved hours
and boundary branches, unlike viewer congestion charts restricted to signal hours.
Nodal-price statistics include all modeled buses and solved hours, including unserved
hours and penalty prices. Energy is MW summed over one-hour snapshots.

## Headline comparison

| Metric | 2023 baseline | 2030 NT replay |
| --- | --- | --- |
| Solved hours | 8,756.0000 | 8,736.0000 |
| Signal hours (served only) | 6,406.0000 | 2,045.0000 |
| Hours with any nonzero signal (>1e-6 EUR/MWh) | 6,388.0000 | 2,045.0000 |
| Mean signed signal EUR/MWh | 3.2443 | 6.7934 |
| Mean absolute signal EUR/MWh | 14.1956 | 34.4910 |
| Signal p1 EUR/MWh | -79.6589 | -162.2874 |
| Signal p5 EUR/MWh | -28.4438 | -58.6322 |
| Signal p50 EUR/MWh | 1.6890 | -1.0678 |
| Signal p95 EUR/MWh | 51.0366 | 106.4345 |
| Signal p99 EUR/MWh | 107.5333 | 148.3850 |
| Unserved-load hours (>1e-6 MW total) | 2,350.0000 | 6,691.0000 |
| Unserved energy MWh | 540,554.4772 | 46,822,184.6281 |
| Hours with >=1 line at limit (1e-3 MW tolerance) | 8,745.0000 | 8,736.0000 |
| Hours with >=1 priced constraint (>1e-6) | 8,738.0000 | 8,736.0000 |
| Mean nodal price EUR/MWh (all buses/hours) | 120.5917 | 353.8995 |
| Nodal price p1 EUR/MWh | 0.0000 | -58.3084 |
| Nodal price p5 EUR/MWh | 46.3531 | 0.0000 |
| Nodal price p50 EUR/MWh | 104.6173 | 179.7638 |
| Nodal price p95 EUR/MWh | 221.7750 | 993.3649 |
| Nodal price p99 EUR/MWh | 482.8183 | 1,058.0479 |
| Minimum nodal price EUR/MWh | -1,418.3937 | -2,176.6633 |
| Maximum nodal price EUR/MWh | 1,716.4724 | 3,137.7221 |

## 2023 baseline

### Top 10 substation buses by mean signal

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
### Top 10 report zones by mean signal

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

### Most congested lines (physical limit hours)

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

## 2030 NT replay

### Top 10 substation buses by mean signal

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
### Top 10 report zones by mean signal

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

### Most congested lines (physical limit hours)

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

## Same-grid winter diagnostic

First 292 hours, each year, on the same new grid placement and with no capacity factors in either run. This isolates neither weather nor scenario: native 2023 series and 2030 CY2009 dispatch still differ. Historical 2023 fuel costs are used for 2023.

| Metric | 2023 new-grid winter | 2030 new-grid winter |
| --- | --- | --- |
| Solved hours | 292.0000 | 292.0000 |
| Signal hours (served only) | 244.0000 | 4.0000 |
| Hours with any nonzero signal (>1e-6 EUR/MWh) | 244.0000 | 4.0000 |
| Mean signed signal EUR/MWh | 4.6236 | 8.7791 |
| Mean absolute signal EUR/MWh | 21.4720 | 42.8649 |
| Signal p1 EUR/MWh | -75.4912 | -213.2537 |
| Signal p5 EUR/MWh | -39.5068 | -74.7809 |
| Signal p50 EUR/MWh | 0.4993 | 0.6263 |
| Signal p95 EUR/MWh | 79.2888 | 140.2742 |
| Signal p99 EUR/MWh | 123.4666 | 208.0943 |
| Unserved-load hours (>1e-6 MW total) | 48.0000 | 288.0000 |
| Unserved energy MWh | 11,350.9551 | 3,363,509.0797 |
| Hours with >=1 line at limit (1e-3 MW tolerance) | 292.0000 | 292.0000 |
| Hours with >=1 priced constraint (>1e-6) | 292.0000 | 292.0000 |
| Mean nodal price EUR/MWh (all buses/hours) | 113.7816 | 666.2261 |
| Nodal price p1 EUR/MWh | 0.0000 | -30.1993 |
| Nodal price p5 EUR/MWh | 34.0919 | 0.0000 |
| Nodal price p50 EUR/MWh | 113.5501 | 772.7467 |
| Nodal price p95 EUR/MWh | 164.5426 | 1,011.0332 |
| Nodal price p99 EUR/MWh | 207.4881 | 1,190.0324 |
| Minimum nodal price EUR/MWh | -394.7884 | -1,080.4494 |
| Maximum nodal price EUR/MWh | 1,000.0000 | 2,872.1093 |
