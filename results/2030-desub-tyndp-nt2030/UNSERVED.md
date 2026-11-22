# Unserved-load diagnosis (saved-output analysis; no solves)

Grid `gridfee-signal-private-2030`; reconstructed inputs using recorded shares, annual window
and costs. Nodal conservation checked against actual dispatch and flows: maximum
absolute residual 0.00000020 MW. The local-capacity lower bound never exceeds
actual bus shedding by 0.01 MW. One-hour snapshots, shedding threshold 1e-6 MW;
fixed CET for time buckets.

## Where: top 20 German internal buses

| zone_id | tso_zone | voltage_kv | region | unserved_MWh | hours_unserved | load_MWh | incident_capacity_MW | local_capacity_lower_bound_MWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | Amprion | 380.000 | DEA2 | 1,358,214.742 | 1304 | 9,571,293.044 | 2,603.100 | 0.000 |
| birkenfeld-220 | TransnetBW | 220.000 | DE12 | 1,180,481.896 | 4520 | 4,325,994.860 | 342.200 | 299,143.102 |
| edelstahl-220 | Amprion | 220.000 | DEA1 | 845,592.403 | 3317 | 3,196,099.503 | 688.200 | 0.000 |
| weier-220 | TransnetBW | 220.000 | DE13 | 788,944.950 | 2497 | 3,042,071.858 | 2,263.700 | 0.000 |
| eichstetten-220 | TransnetBW | 220.000 | DE13 | 720,377.045 | 2734 | 2,783,705.736 | 2,690.600 | 0.000 |
| gronau-380 | Amprion | 380.000 | DEA3 | 707,321.126 | 2092 | 2,752,170.042 | 5,206.200 | 0.000 |
| mutterstadt-220 | Amprion | 220.000 | DEB3 | 703,899.176 | 2878 | 2,369,442.136 | 1,976.600 | 0.000 |
| wuhlheide-220 | 50Hertz | 220.000 | DE30 | 622,187.168 | 3910 | 6,595,998.897 | 541.500 | 402,580.346 |
| gkmb-220 | TransnetBW | 220.000 | DE12 | 538,503.203 | 2321 | 2,138,918.291 | 2,069.900 | 0.000 |
| regensburg-220 | TenneT | 220.000 | DE23 | 516,878.019 | 2446 | 2,793,265.796 | 214.500 | 50,446.464 |
| eichstetten-380 | TransnetBW | 380.000 | DE13 | 512,944.493 | 1729 | 2,783,705.736 | 7,050.000 | 0.000 |
| neufinsing-220 | TenneT | 220.000 | DE21 | 452,973.635 | 915 | 6,932,703.838 | 3,206.700 | 0.000 |
| bochum-220 | Amprion | 220.000 | DEA5 | 424,905.341 | 2736 | 1,424,289.121 | 1,219.600 | 0.000 |
| kuppenheim-220 | TransnetBW | 220.000 | DE12 | 395,868.562 | 2138 | 1,703,895.941 | 2,596.700 | 0.000 |
| bergmannsglueck-220 | Amprion | 220.000 | DEA3 | 393,952.710 | 2204 | 1,605,002.667 | 1,563.100 | 0.000 |
| buehl-220 | TransnetBW | 220.000 | DE12 | 383,542.224 | 2207 | 1,578,048.414 | 845.200 | 0.000 |
| heidelberg-220 | TransnetBW | 220.000 | DE12 | 377,176.419 | 1569 | 1,979,048.133 | 289.200 | 351.906 |
| oberzier-380 | Amprion | 380.000 | DEA2 | 339,131.238 | 867 | 3,338,150.148 | 9,058.100 | 0.000 |
| karlsruhewest-220 | TransnetBW | 220.000 | DE12 | 325,331.509 | 2075 | 1,404,160.432 | 320.000 | 0.000 |
| garenfeld-220 | Amprion | 220.000 | DEA5 | 318,129.681 | 857 | 4,383,549.410 | 1,441.400 | 0.000 |

Complete bus/substation tables and TSO totals are adjacent CSVs. Bus hours are not
additive. Region is NUTS2 from the private registry. Boundary voltage/region are
undefined; split names identify TSO/voltage where relevant.

| kind | unserved_MWh | hours_unserved |
| --- | --- | --- |
| boundary | 24,079,489.657 | 5,532.000 |
| internal | 22,742,694.972 | 6,351.000 |

| item | unserved_MWh | hours_unserved |
| --- | --- | --- |
| ('boundary', 'boundary/multiple') | 24,079,489.657 | 5,532.000 |
| ('internal', '50Hertz') | 1,680,718.065 | 4,812.000 |
| ('internal', 'Amprion') | 9,781,623.273 | 5,496.000 |
| ('internal', 'TenneT') | 3,035,064.751 | 4,613.000 |
| ('internal', 'TransnetBW') | 8,245,288.882 | 5,475.000 |

## Borders

| boundary | capacity_MW | scheduled_net_export_TWh | max_export_MW | max_import_MW | schedule_gt_capacity_hours | absolute_schedule_clipped_TWh | boundary_unserved_TWh | boundary_unserved_hours | adjacent_internal_unserved_TWh_nonadditive | boundary_local_lower_bound_TWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT | 6,647.900 | 16.377 | 7,500.000 | 7,500.000 | 3,211.000 | 2.540 | 11.296 | 3,739.000 | 0.264 | 0.000 |
| BE | 1,000.000 | -0.489 | 1,000.000 | 1,000.000 | 0.000 | 0.000 | 0.407 | 569.000 | 0.339 | 0.000 |
| CH | 7,351.700 | 9.387 | 4,400.000 | 4,200.000 | 0.000 | 0.000 | 2.491 | 2,651.000 | 0.327 | 0.000 |
| CZ/50Hertz | 2,211.400 | 7.882 | 1,290.591 | 1,342.214 | 0.000 | 0.000 | 0.046 | 66.000 | 0.018 | 0.000 |
| CZ/TenneT | 1,965.000 | 7.386 | 1,209.409 | 1,257.786 | 0.000 | 0.000 | 0.011 | 71.000 | 0.000 | 0.000 |
| DK1 | 5,128.000 | -15.341 | 3,500.000 | 3,500.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| DK2 | 600.000 | -12.821 | 2,197.221 | 2,993.960 | 6,620.000 | 9.429 | 0.000 | 0.000 | 0.000 | 0.000 |
| FR/Amprion | 2,703.800 | -7.521 | 3,160.257 | 3,160.257 | 6,068.000 | 2.717 | 3.578 | 2,197.000 | 0.279 | 0.000 |
| FR/TransnetBW | 1,472.400 | -3.903 | 1,639.743 | 1,639.743 | 5,999.000 | 0.991 | 2.148 | 2,260.000 | 1.233 | 0.000 |
| LU | 1,376.400 | 4.933 | 2,253.638 | 1,300.000 | 706.000 | 0.153 | 0.702 | 2,148.000 | 0.121 | 0.000 |
| NL/Amprion | 7,924.400 | -6.093 | 3,159.886 | 3,159.886 | 0.000 | 0.000 | 1.114 | 711.000 | 2.421 | 0.000 |
| NL/TenneT | 1,400.600 | -3.548 | 1,840.114 | 1,840.114 | 4,163.000 | 1.684 | 0.000 | 0.000 | 0.000 | 0.000 |
| NO2 | 1,400.000 | -11.851 | 2,800.000 | 2,800.000 | 5,623.000 | 7.727 | 0.000 | 0.000 | 0.000 | 0.000 |
| PL | 3,391.000 | 7.076 | 2,000.000 | 3,000.000 | 0.000 | 0.000 | 1.741 | 1,922.000 | 0.185 | 0.000 |
| SE4 | 600.000 | -5.416 | 1,315.000 | 1,315.000 | 7,838.000 | 5.468 | 0.546 | 1,968.000 | 0.077 | 0.000 |

Scheduled net exports by raw TSO (TWh):

| item | net_export_TWh |
| --- | --- |
| 50Hertz | 2.137 |
| Amprion | -0.273 |
| TenneT | -21.234 |
| TransnetBW | 5.427 |

Adjacent-internal values are non-additive: buses may touch several border groups.
Capacity is the sum of incident ratings, NOT simultaneous feasible transfer.
Export/import maxima and clipping are before optimization; boundary shedding is
after clipping. Clipping also creates 3.504856 TWh additional
internal balancing load (signed; code balances the clipped national exchange).

## When

### month

| month | unserved_MWh | hours_unserved | hours |
| --- | --- | --- | --- |
| 1 | 7,315,752.721 | 708.000 | 744.000 |
| 2 | 4,523,956.010 | 609.000 | 672.000 |
| 3 | 3,930,168.414 | 636.000 | 744.000 |
| 4 | 2,135,806.124 | 410.000 | 720.000 |
| 5 | 3,086,512.296 | 536.000 | 744.000 |
| 6 | 2,756,465.642 | 443.000 | 720.000 |
| 7 | 2,187,892.809 | 436.000 | 744.000 |
| 8 | 2,224,144.431 | 434.000 | 744.000 |
| 9 | 3,311,864.241 | 565.000 | 720.000 |
| 10 | 4,228,959.748 | 620.000 | 744.000 |
| 11 | 6,176,153.457 | 661.000 | 720.000 |
| 12 | 4,944,508.736 | 633.000 | 720.000 |

### hour_CET

| hour_CET | unserved_MWh | hours_unserved | hours |
| --- | --- | --- | --- |
| 0 | 1,504,019.268 | 221.000 | 364.000 |
| 1 | 1,423,947.624 | 217.000 | 364.000 |
| 2 | 1,363,806.231 | 210.000 | 364.000 |
| 3 | 1,340,020.628 | 208.000 | 364.000 |
| 4 | 1,372,666.474 | 214.000 | 364.000 |
| 5 | 1,521,820.697 | 232.000 | 364.000 |
| 6 | 1,759,479.976 | 264.000 | 364.000 |
| 7 | 2,034,332.872 | 298.000 | 364.000 |
| 8 | 2,219,930.179 | 325.000 | 364.000 |
| 9 | 2,460,083.188 | 348.000 | 364.000 |
| 10 | 2,394,078.979 | 359.000 | 364.000 |
| 11 | 2,572,726.308 | 360.000 | 364.000 |
| 12 | 2,622,647.948 | 362.000 | 364.000 |
| 13 | 2,514,523.001 | 358.000 | 364.000 |
| 14 | 2,306,749.809 | 348.000 | 364.000 |
| 15 | 2,232,857.719 | 331.000 | 364.000 |
| 16 | 2,067,566.865 | 290.000 | 364.000 |
| 17 | 1,993,581.564 | 252.000 | 364.000 |
| 18 | 1,936,348.997 | 251.000 | 364.000 |
| 19 | 1,911,938.254 | 239.000 | 364.000 |
| 20 | 1,880,454.452 | 242.000 | 364.000 |
| 21 | 1,844,415.018 | 247.000 | 364.000 |
| 22 | 1,840,170.315 | 262.000 | 364.000 |
| 23 | 1,704,018.263 | 253.000 | 364.000 |

### load_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (35279.697, 66099.235] | 1,748.000 | 35,279.698 | 66,099.235 | 2,071,154.539 | 629.000 |
| (66099.235, 76056.108] | 1,747.000 | 66,103.665 | 76,056.108 | 4,223,516.028 | 1,032.000 |
| (76056.108, 88571.454] | 1,747.000 | 76,057.961 | 88,571.454 | 9,843,535.082 | 1,566.000 |
| (88571.454, 103809.894] | 1,747.000 | 88,576.590 | 103,809.894 | 13,899,401.035 | 1,717.000 |
| (103809.894, 197220.177] | 1,747.000 | 103,857.137 | 197,220.177 | 16,784,577.943 | 1,747.000 |

### wind_solar_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (2260.326, 29030.898] | 1,748.000 | 2,260.327 | 29,030.898 | 1,984,493.758 | 663.000 |
| (29030.898, 47569.332] | 1,747.000 | 29,031.444 | 47,569.332 | 4,414,555.641 | 1,060.000 |
| (47569.332, 69149.57] | 1,747.000 | 47,577.829 | 69,149.570 | 8,859,733.668 | 1,509.000 |
| (69149.57, 98296.993] | 1,747.000 | 69,150.168 | 98,296.993 | 12,904,703.062 | 1,712.000 |
| (98296.993, 207712.69] | 1,747.000 | 98,407.271 | 207,712.690 | 18,658,698.499 | 1,747.000 |

## Generation ceilings and curtailment

| technology | available_MWh | dispatched_MWh | unused_available_MWh |
| --- | --- | --- | --- |
| balance | 21,709,503.682 | 21,085,425.160 | 624,078.521 |
| biomass | 59,488,743.359 | 53,705,995.675 | 5,782,747.685 |
| gas | 287,336,440.474 | 198,170,341.202 | 89,166,099.272 |
| hydro | 17,377,584.540 | 16,041,941.759 | 1,335,642.782 |
| import | 95,567,794.372 | 73,386,575.259 | 22,181,219.114 |
| other_conventional | 9,348,873.126 | 9,007,346.173 | 341,526.952 |
| other_renewable | 2,658,729.053 | 2,586,337.793 | 72,391.259 |
| pumped_storage | 21,306,112.052 | 18,805,959.854 | 2,500,152.198 |
| solar | 190,650,816.295 | 173,886,551.556 | 16,764,264.739 |
| wind_offshore | 131,483,552.662 | 28,244,143.508 | 103,239,409.154 |
| wind_onshore | 239,640,075.694 | 207,640,203.460 | 31,999,872.234 |

Unused wind/solar/import/zero-cost profile availability is curtailment; unused
thermal flexible availability is headroom, not dumped energy. There is no dump
decision variable; the converter's published Dump is already in replay load.
`@must_run` availability: 13.513823 TWh; unused:
0.665883 TWh;
231297 generator-hours are zero despite
positive availability. `flows/opf.py` sets only p_max_pu, no positive minimum.
Forced thermal output is absent from the actual solver path, not just undetected.

Copperplate hourly availability deficit: 0.000000 TWh. This
does not disprove local shortages or economic effects. Wind+solar unused:
152.003546 TWh; at least 65.539118 TWh exceeds its bus load
plus ALL incident export ratings, before Kirchhoff restrictions. This is a lower
bound on locally stranded renewable availability, not a shedding attribution.

| zone_id | tso_zone | wind_solar_available_MWh | load_MWh | incident_capacity_MW | wind_solar_local_export_excess_MWh |
| --- | --- | --- | --- | --- | --- |
| buettel-220 | TenneT | 32,705,613.346 | 23,320.146 | 1,899.200 | 18,400,484.259 |
| diele-220 | TenneT | 20,270,393.433 | 570,064.305 | 467.600 | 15,804,934.833 |
| lubmin-220 | 50Hertz | 18,442,385.897 | 717,011.422 | 955.400 | 10,482,151.099 |
| doerpen-w-380 | TenneT | 39,965,765.164 | 230,610.810 | 4,760.800 | 9,827,159.242 |
| emden-o-220 | TenneT | 13,925,330.319 | 470,629.001 | 1,380.400 | 4,510,571.790 |
| bentwisch-220 | 50Hertz | 8,665,428.029 | 1,788,968.447 | 640.200 | 2,610,886.721 |
| emden-borssum-220 | TenneT | 7,921,752.973 | 941,258.230 | 632.200 | 2,547,509.390 |
| bertikow-220 | 50Hertz | 3,925,725.872 | 489,991.435 | 525.500 | 542,537.792 |
| st-huelfe-380 | TenneT | 2,060,260.251 | 448,108.466 | 221.600 | 376,908.992 |
| ibbenbueren-220 | Amprion | 2,177,905.571 | 1,352,120.545 | 197.400 | 170,968.258 |

## Binding lines near top-20 buses (including boundary buses)

| line_id | bus | other_bus | capacity_MW | limit_hours | limit_hours_with_bus_shed | import_limit_hours_with_bus_shed | priced_hours_with_bus_shed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10T-AT-DE-000037 | AT | pleinting-220 | 360.100 | 5041 | 3643 | 3643 | 3643 |
| 11TD8L301------I | wuhlheide-220 | marzahn-220 | 285.400 | 5177 | 3572 | 3572 | 3572 |
| 11T0-0000-1953-M | mutterstadt-220 | y-mutterstadt-otterb-n-220 | 344.100 | 4573 | 2824 | 2824 | 2824 |
| 11TD380000581-LA | birkenfeld-220 | daxlanden-220 | 342.200 | 2407 | 2316 | 2316 | 2027 |
| 10T-DE-FR-00004C | FR/Amprion | ensdorf-220 | 197.400 | 6813 | 2164 | 2164 | 2164 |
| 11T0-0000-0617-A | gronau-380 | hanekenfaehr-380 | 1,451.300 | 5540 | 2083 | 2083 | 2083 |
| 10T1001C--00062W | AT | y-simbach-234-230-220 | 320.100 | 2499 | 1955 | 1955 | 1904 |
| 10T1001C--00061Y | AT | y-simbach-233-230-220 | 320.100 | 2499 | 1955 | 1955 | 1902 |
| 11T0-0000-1627-0 | CH | gurtweil-220 | 320.100 | 3354 | 1908 | 1908 | 1884 |
| 10T-AT-DE-000029 | AT | pirach-220 | 360.100 | 2543 | 1859 | 1859 | 1859 |
| 10T1001C--00096F | LU | bauler-220 | 344.100 | 1764 | 1726 | 1726 | 0 |
| 10T-LU-DE-00001G | LU | bauler-220 | 344.100 | 1764 | 1726 | 1726 | 1726 |
| 10T-DE-FR-00003E | eichstetten-220 | FR/TransnetBW | 293.400 | 5647 | 1510 | 1503 | 1505 |
| 10T-DE-FR-00003E | FR/TransnetBW | eichstetten-220 | 293.400 | 5647 | 1336 | 1336 | 1320 |
| 11TD8L291------L | wuhlheide-220 | thyrow-220 | 256.100 | 1278 | 1266 | 1266 | 1266 |
| 10T-AT-DE-10007U | AT | leupolz-380 | 1,102.100 | 2728 | 1159 | 1159 | 1159 |
| 10T-CH-DE-000050 | CH | trossingen-380 | 884.600 | 3212 | 629 | 629 | 628 |
| 10T-CH-DE-000034 | CH | tiengen-220 | 239.000 | 1739 | 507 | 507 | 507 |
| 11TD2L0000002083 | regensburg-220 | schwandorf-220 | 214.500 | 1172 | 440 | 440 | 439 |
| 10T-DE-FR-00002G | eichstetten-380 | FR/TransnetBW | 1,179.000 | 904 | 248 | 248 | 245 |
| 11T0-0000-1620-L | AT | herbertingen-220 | 239.000 | 280 | 228 | 228 | 228 |
| 10T-CH-DE-000115 | CH | kuehmoos-220 | 240.100 | 2469 | 206 | 206 | 206 |
| 11TD2L000000188K | neufinsing-220 | zolling-220 | 587.900 | 499 | 145 | 145 | 145 |
| 11T0-0000-1638-U | gkmb-220 | gkm-220 | 554.800 | 149 | 118 | 118 | 118 |
| 10T-DE-NL-00006L | siersdorf-380 | NL/Amprion | 1,151.800 | 66 | 55 | 55 | 55 |
| 11T0-0000-0237-M | edelstahl-220 | osterath-220 | 344.100 | 2 | 2 | 2 | 2 |
| 11TD380000572-LB | eichstetten-220 | gurtweil-220 | 320.100 | 130 | 117 | 1 | 0 |
| 11TD380000571-LF | eichstetten-220 | gurtweil-220 | 320.100 | 130 | 117 | 1 | 117 |
| 11T0-0000-1639-R | gkmb-220 | neurott-220 | 714.900 | 0 | 0 | 0 | 0 |
| 11TD380000578-LO | eichstetten-220 | weier-220 | 425.400 | 0 | 0 | 0 | 0 |

## References

2023: 0.540554 TWh in 2350 h; 28.295566 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | 2023_MWh | 2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,358,214.742 | 0.000 | 0.000 | 1,304.000 | 120,992.867 | 127.000 |
| birkenfeld-220 | 1,180,481.896 | 6,283.208 | 399.000 | 4,520.000 | 75,664.701 | 252.000 |
| edelstahl-220 | 845,592.403 | 0.000 | 0.000 | 3,317.000 | 79,385.178 | 247.000 |
| weier-220 | 788,944.950 | 0.000 | 0.000 | 2,497.000 | 41,819.009 | 118.000 |
| eichstetten-220 | 720,377.045 | 33.330 | 1.000 | 2,734.000 | 40,546.230 | 142.000 |
| gronau-380 | 707,321.126 | 768.015 | 4.000 | 2,092.000 | 40,587.028 | 128.000 |
| mutterstadt-220 | 703,899.176 | 0.000 | 0.000 | 2,878.000 | 54,474.425 | 183.000 |
| wuhlheide-220 | 622,187.168 | 51,269.300 | 1,173.000 | 3,910.000 | 41,050.957 | 246.000 |
| gkmb-220 | 538,503.203 | 0.000 | 0.000 | 2,321.000 | 40,108.812 | 166.000 |
| regensburg-220 | 516,878.019 | 2.092 | 1.000 | 2,446.000 | 37,867.348 | 184.000 |

winter2023: 0.011351 TWh in 48 h; 0.733111 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | winter2023_MWh | winter2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,358,214.742 | 0.000 | 0.000 | 1,304.000 | 120,992.867 | 127.000 |
| birkenfeld-220 | 1,180,481.896 | 0.000 | 0.000 | 4,520.000 | 75,664.701 | 252.000 |
| edelstahl-220 | 845,592.403 | 0.000 | 0.000 | 3,317.000 | 79,385.178 | 247.000 |
| weier-220 | 788,944.950 | 0.000 | 0.000 | 2,497.000 | 41,819.009 | 118.000 |
| eichstetten-220 | 720,377.045 | 0.000 | 0.000 | 2,734.000 | 40,546.230 | 142.000 |
| gronau-380 | 707,321.126 | 0.000 | 0.000 | 2,092.000 | 40,587.028 | 128.000 |
| mutterstadt-220 | 703,899.176 | 0.000 | 0.000 | 2,878.000 | 54,474.425 | 183.000 |
| wuhlheide-220 | 622,187.168 | 0.000 | 0.000 | 3,910.000 | 41,050.957 | 246.000 |
| gkmb-220 | 538,503.203 | 0.000 | 0.000 | 2,321.000 | 40,108.812 | 166.000 |
| regensburg-220 | 516,878.019 | 0.000 | 0.000 | 2,446.000 | 37,867.348 | 184.000 |

## Ranked conclusion

1. **Measured location:** 46.822185 TWh is unserved:
   22.742695 TWh at German internal buses and 24.079490 TWh
   at foreign boundary buses (unmet modeled exports, not German consumer demand).
   These are disjoint categories, not counterfactual causal shares.
2. **Network/placement mismatch:** wind+solar curtailment is 152.003546 TWh;
   at least 65.539118 TWh of renewable availability exceeds its own bus
   load plus all incident export ratings. The hourly copperplate availability
   deficit is only 0.000000 TWh. Thus a national shortage alone
   does not explain the result; large surpluses are stranded while other buses
   shed. Curtailment is already allowed, not a missing solver feature.
3. **Borders:** boundary shedding above is unmet *clipped* exports. Scheduled
   exchanges are clipped before optimization; imports are curtailable. UK+NO2
   share the 1,400 MW NordLink boundary. Pre-solve clipped energy must NOT be
   added to shedding. Voltage splitting and floating exchanges change the border
   constraints; their isolated TWh benefit is not measured by these saved outputs.
4. **Weak local connections:** even with all local generators at their ceilings
   and every incident line importing at rating, 0.843712 TWh cannot reach
   its bus (1.80% of shedding). This conservative per-bus
   lower bound is additive across buses, but overlaps the location categories
   above. Kirchhoff restrictions can make usable import capacity much smaller.
5. **Plant-window hypothesis partly disproved:** annual maxima cap availability,
   but `must_run` generators have no positive minimum output; they cannot force
   generation into overloaded buses. Moving plants or relaxing local ceilings
   could help, but their separate TWh benefit is unmeasured. No additive causal
   allocation of the remaining 45.978473 TWh is justified without
   controlled counterfactuals. Binding-line coincidences and timing buckets are
   evidence of association, not proof of a single corridor's causal contribution.
