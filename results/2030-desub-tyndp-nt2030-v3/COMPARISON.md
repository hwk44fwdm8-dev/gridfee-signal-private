# Comparison: v3 with the Siems–Lübeck distribution path

V3 uses main e285f93 (#11), while v2 uses main 503839c. Both use the same
repository-supplied sector-demand network, annotated with voltage, fresh shares,
and --borders-by-tso --borders-by-voltage. V3 additionally applies the main script
scripts/add_distribution_paths.py: the 280 MW Siems 380 → Lübeck 220 path.
RUN.md records input equality checks between v2 and v3. The path has an assumed
susceptance and a conservative 0.7 margin; this does not validate either run.

First replay is 296b0d4; historical 2023 is the pre-fix 8ed361b population run.
Their comparisons confound year, placement and border representation. Signals
pool served-only internal bus-hours; prices include all modeled buses/hours and
penalty prices (boundary bus count differs between first and later replays).
Physical-limit tolerance is 0.001 MW. See UNSERVED.md for disjoint German vs
boundary shedding and the no-counterfactual causal-attribution limitations.

## Headline

| Metric | 2023 | 2030 first | 2030 v2 | 2030 v3 |
| --- | --- | --- | --- | --- |
| Solved hours | 8,756.0000 | 8,736.0000 | 8,736.0000 | 8,736.0000 |
| Signal hours (served only) | 6,406.0000 | 2,045.0000 | 2,408.0000 | 2,413.0000 |
| Hours with any nonzero signal (>1e-6 EUR/MWh) | 6,388.0000 | 2,045.0000 | 2,408.0000 | 2,413.0000 |
| Mean signed signal EUR/MWh | 3.2443 | 6.7934 | 7.6151 | 7.6724 |
| Mean absolute signal EUR/MWh | 14.1956 | 34.4910 | 31.8809 | 32.0980 |
| Signal p1 EUR/MWh | -79.6589 | -162.2874 | -107.6040 | -107.7161 |
| Signal p5 EUR/MWh | -28.4438 | -58.6322 | -49.4255 | -49.4745 |
| Signal p50 EUR/MWh | 1.6890 | -1.0678 | -2.5894 | -2.6931 |
| Signal p95 EUR/MWh | 51.0366 | 106.4345 | 104.2868 | 104.3491 |
| Signal p99 EUR/MWh | 107.5333 | 148.3850 | 146.1476 | 145.9666 |
| Unserved-load hours (>1e-6 MW total) | 2,350.0000 | 6,691.0000 | 6,328.0000 | 6,323.0000 |
| Unserved energy MWh | 540,554.4772 | 46,822,184.6281 | 39,978,485.8488 | 39,425,343.7117 |
| Hours with >=1 line at limit (1e-3 MW tolerance) | 8,745.0000 | 8,736.0000 | 8,736.0000 | 8,736.0000 |
| Hours with >=1 priced constraint (>1e-6) | 8,738.0000 | 8,736.0000 | 8,736.0000 | 8,736.0000 |
| Mean nodal price EUR/MWh (all buses/hours) | 120.5917 | 353.8995 | 305.9197 | 305.4125 |
| Nodal price p1 EUR/MWh | 0.0000 | -58.3084 | -68.6693 | -69.1950 |
| Nodal price p5 EUR/MWh | 46.3531 | 0.0000 | 0.0000 | 0.0000 |
| Nodal price p50 EUR/MWh | 104.6173 | 179.7638 | 136.2975 | 136.1040 |
| Nodal price p95 EUR/MWh | 221.7750 | 993.3649 | 994.6924 | 994.6060 |
| Nodal price p99 EUR/MWh | 482.8183 | 1,058.0479 | 1,030.1284 | 1,030.0754 |
| Minimum nodal price EUR/MWh | -1,418.3937 | -2,176.6633 | -2,315.5608 | -2,315.5608 |
| Maximum nodal price EUR/MWh | 1,716.4724 | 3,137.7221 | 3,016.2715 | 3,016.2715 |

## Swedish landing, German end and boundary

| Metric | unserved_MWh | hours_unserved | mean_price_EUR_MWh |
| --- | --- | --- | --- |
| ('2023', 'herrenwyk-baltic-cable-380') | 11,749.3885 | 323.0000 | 111.7531 |
| ('2023', 'siems-380') | 0.0000 | 0.0000 | 111.7531 |
| ('2023', 'siems-220') | 2,869.1731 | 58.0000 | 84.1691 |
| ('2023', 'luebeck-220') | 0.0000 | 0.0000 | 91.5303 |
| ('2023', 'SE4') | 128,730.1790 | 697.0000 | 111.7531 |
| ('2030 first', 'herrenwyk-baltic-cable-380') | 77,137.9455 | 1,020.0000 | 219.3844 |
| ('2030 first', 'siems-380') | 109,776.6883 | 1,194.0000 | 219.3844 |
| ('2030 first', 'siems-220') | 0.0000 | 0.0000 | 12.7741 |
| ('2030 first', 'luebeck-220') | 0.0000 | 0.0000 | 30.5321 |
| ('2030 first', 'SE4') | 546,196.7516 | 1,968.0000 | 219.3844 |
| ('2030 v2', 'herrenwyk-baltic-cable-380') | 75,990.5260 | 995.0000 | 216.1770 |
| ('2030 v2', 'siems-380') | 108,353.9890 | 1,161.0000 | 216.1770 |
| ('2030 v2', 'siems-220') | 0.0000 | 0.0000 | 2.7985 |
| ('2030 v2', 'luebeck-220') | 0.0000 | 0.0000 | 11.4912 |
| ('2030 v2', 'SE4') | 548,766.8704 | 1,974.0000 | 216.1770 |
| ('2030 v3', 'herrenwyk-baltic-cable-380') | 345.3506 | 9.0000 | 214.4476 |
| ('2030 v3', 'siems-380') | 13,064.6309 | 169.0000 | 214.4476 |
| ('2030 v3', 'siems-220') | 0.0000 | 0.0000 | 2.2797 |
| ('2030 v3', 'luebeck-220') | 0.0000 | 0.0000 | 10.1426 |
| ('2030 v3', 'SE4') | 181,786.8037 | 1,864.0000 | 203.8331 |

V3 reduces total modeled unserved energy by **0.553142 TWh** versus v2;
served signal coverage increases by five hours. Identical raw data, shares,
hours and original electrical lines were checked (RUN.md). This is the measured
effect of the additional path in this assumed network/solver, not validation of
the real path rating and not an allocation of all remaining unserved energy.
At individual buses, equivalent optimal solutions may redistribute shedding.
Lübeck and Siems 220 have no unserved energy in either run. SE4 boundary shedding
is unmet exports, not German consumers; pre-solve SE4 clipping is unchanged.


## Added path usage

| Metric | net_MWh_Siems_to_Luebeck | absolute_MWh | hours_at_limit_0.001MW | max_abs_MW |
| --- | --- | --- | --- | --- |
| siems-luebeck-110 | -570,429.1996 | 1,212,705.4463 | 1,781.0000 | 280.0000 |

## 2023

### Congested lines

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

### Congested lines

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

### Congested lines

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

## 2030 v3

### Congested lines

| Metric | hours_at_limit | priced_hours |
| --- | --- | --- |
| 11T0-0000-1498-G | 7826 | 7826 |
| nordlink | 7046 | 6990 |
| 11TD8L306------F | 6720 | 6713 |
| 11T0-0000-0617-A | 6317 | 6317 |
| 11TD8L301------I | 6007 | 6007 |
| 10T-AT-DE-000037 | 5440 | 5436 |
| 10T-DE-FR-00004C | 5348 | 5228 |
| 10T-DE-FR-00003E | 5298 | 5226 |
| 11T0-0000-0966-F | 5262 | 5262 |
| 10T-DE-FR-00002G | 5116 | 5115 |

### Top 10 Substation buses

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| pasewalk-220 | 246.5190 |
| bertikow-220 | 191.7821 |
| siems-220 | 101.8377 |
| herrenwyk-baltic-cable-380 | 101.5324 |
| siems-380 | 101.5324 |
| hamburg-nord-380 | 91.8294 |
| hamburg-nord-220 | 89.5771 |
| luebeck-220 | 89.4775 |
| hamburg-n-220 | 89.4775 |
| doerpen-w-380 | 89.0637 |

### Top 10 Report zones

| Metric | mean_signal_EUR_MWh |
| --- | --- |
| DE03 | 74.3715 |
| DE07 | 72.5760 |
| DE15 | 60.5785 |
| DE08 | 56.7053 |
| DE09 | 25.4484 |
| DE02 | 7.1887 |
| DE01 | 5.6087 |
| DE05 | 4.2162 |
| DE10 | -0.4749 |
| DE13 | -2.0000 |
