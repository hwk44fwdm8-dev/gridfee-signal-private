# Unserved-load diagnosis (saved-output analysis; no solves)

Grid `gridfee-signal-private-2030-v2`; reconstructed inputs using recorded shares, annual window
and costs. Nodal conservation checked against actual dispatch and flows: maximum
absolute residual 0.00000021 MW. The local-capacity lower bound never exceeds
actual bus shedding by 0.01 MW. One-hour snapshots, shedding threshold 1e-6 MW;
fixed CET for time buckets.

## Where: top 20 German internal buses

| zone_id | tso_zone | voltage_kv | region | unserved_MWh | hours_unserved | load_MWh | incident_capacity_MW | local_capacity_lower_bound_MWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | Amprion | 380.000 | DEA2 | 1,493,207.893 | 1448 | 9,571,293.044 | 2,603.100 | 0.000 |
| birkenfeld-220 | TransnetBW | 220.000 | DE12 | 1,073,757.981 | 4504 | 4,325,994.860 | 342.200 | 299,143.102 |
| edelstahl-220 | Amprion | 220.000 | DEA1 | 809,430.819 | 3150 | 3,196,099.503 | 688.200 | 0.000 |
| lambsheim-380 | Amprion | 380.000 | DEB3 | 804,767.622 | 1878 | 3,798,407.072 | 5,755.400 | 0.000 |
| gronau-380 | Amprion | 380.000 | DEA3 | 770,363.544 | 2204 | 2,752,170.042 | 5,206.200 | 0.000 |
| wuhlheide-220 | 50Hertz | 220.000 | DE30 | 633,852.236 | 3973 | 6,595,998.897 | 541.500 | 402,580.346 |
| mutterstadt-220 | Amprion | 220.000 | DEB3 | 633,261.467 | 2487 | 2,369,442.136 | 1,976.600 | 0.000 |
| eichstetten-380 | TransnetBW | 380.000 | DE13 | 612,042.480 | 1981 | 2,783,705.736 | 7,050.000 | 0.000 |
| weier-220 | TransnetBW | 220.000 | DE13 | 584,600.339 | 1794 | 3,042,071.858 | 2,263.700 | 0.000 |
| oberbrunn-220 | TenneT | 220.000 | DE21 | 570,489.428 | 717 | 7,654,846.966 | 2,200.000 | 0.000 |
| gkmb-220 | TransnetBW | 220.000 | DE12 | 560,310.795 | 2170 | 2,138,918.291 | 2,069.900 | 0.000 |
| regensburg-220 | TenneT | 220.000 | DE23 | 492,867.024 | 2466 | 2,793,265.796 | 214.500 | 50,446.464 |
| eichstetten-220 | TransnetBW | 220.000 | DE13 | 483,280.318 | 1652 | 2,783,705.736 | 2,690.600 | 0.000 |
| otterbach-380 | Amprion | 380.000 | DEB3 | 418,869.870 | 1206 | 5,351,977.107 | 5,705.600 | 0.000 |
| heidelberg-220 | TransnetBW | 220.000 | DE12 | 412,367.387 | 1639 | 1,979,048.133 | 289.200 | 351.906 |
| oberbachern-380 | TenneT | 380.000 | DE21 | 401,068.761 | 1508 | 2,268,511.376 | 4,668.800 | 0.000 |
| lechhausen-380 | TenneT | 380.000 | DE27 | 391,835.359 | 1097 | 3,095,490.254 | 2,506.400 | 0.000 |
| oberzier-380 | Amprion | 380.000 | DEA2 | 367,196.763 | 940 | 3,338,150.148 | 9,058.100 | 0.000 |
| kuppenheim-220 | TransnetBW | 220.000 | DE12 | 327,253.761 | 1813 | 1,703,895.941 | 2,596.700 | 0.000 |
| buehl-220 | TransnetBW | 220.000 | DE12 | 313,235.398 | 1803 | 1,578,048.414 | 845.200 | 0.000 |

Complete bus/substation tables and TSO totals are adjacent CSVs. Bus hours are not
additive. Region is NUTS2 from the private registry. Boundary voltage/region are
undefined; split names identify TSO/voltage where relevant.

| kind | unserved_MWh | hours_unserved |
| --- | --- | --- |
| boundary | 17,469,416.411 | 5,270.000 |
| internal | 22,509,069.437 | 5,945.000 |

| item | unserved_MWh | hours_unserved |
| --- | --- | --- |
| ('boundary', 'boundary/multiple') | 17,469,416.411 | 5,270.000 |
| ('internal', '50Hertz') | 1,422,554.848 | 4,578.000 |
| ('internal', 'Amprion') | 9,165,565.816 | 5,095.000 |
| ('internal', 'TenneT') | 4,291,968.525 | 4,282.000 |
| ('internal', 'TransnetBW') | 7,628,980.249 | 5,062.000 |

## Borders

| boundary | capacity_MW | scheduled_net_export_TWh | max_export_MW | max_import_MW | schedule_gt_capacity_hours | absolute_schedule_clipped_TWh | boundary_unserved_TWh | boundary_unserved_hours | adjacent_internal_unserved_TWh_nonadditive | boundary_local_lower_bound_TWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT@220 | 3,503.900 | 8.632 | 3,953.015 | 3,953.015 | 3,211.000 | 1.339 | 5.732 | 3,734.000 | 0.183 | 0.000 |
| AT@380 | 3,144.000 | 7.745 | 3,546.985 | 3,546.985 | 3,211.000 | 1.201 | 4.355 | 3,506.000 | 0.163 | 0.000 |
| BE | 1,000.000 | -0.489 | 1,000.000 | 1,000.000 | 0.000 | 0.000 | 0.374 | 500.000 | 0.367 | 0.000 |
| CH@220 | 1,356.700 | 1.732 | 811.986 | 775.078 | 0.000 | 0.000 | 1.169 | 2,878.000 | 0.098 | 0.000 |
| CH@380 | 5,995.000 | 7.654 | 3,588.014 | 3,424.922 | 0.000 | 0.000 | 1.051 | 1,590.000 | 0.205 | 0.000 |
| CZ/50Hertz | 2,211.400 | 7.882 | 1,290.591 | 1,342.214 | 0.000 | 0.000 | 0.031 | 43.000 | 0.009 | 0.000 |
| CZ/TenneT | 1,965.000 | 7.386 | 1,209.409 | 1,257.786 | 0.000 | 0.000 | 0.004 | 19.000 | 0.000 | 0.000 |
| DK1 | 5,128.000 | -15.341 | 3,500.000 | 3,500.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| DK2 | 600.000 | -12.821 | 2,197.221 | 2,993.960 | 6,620.000 | 9.429 | 0.000 | 0.000 | 0.000 | 0.000 |
| FR/Amprion@220 | 197.400 | -0.549 | 230.725 | 230.725 | 6,068.000 | 0.198 | 0.045 | 296.000 | 0.020 | 0.000 |
| FR/Amprion@380 | 2,506.400 | -6.972 | 2,929.532 | 2,929.532 | 6,068.000 | 2.519 | 0.185 | 1,956.000 | 0.005 | 0.000 |
| FR/TransnetBW@220 | 293.400 | -0.778 | 326.746 | 326.746 | 5,999.000 | 0.197 | 0.231 | 931.000 | 0.483 | 0.000 |
| FR/TransnetBW@380 | 1,179.000 | -3.125 | 1,312.997 | 1,312.997 | 5,999.000 | 0.793 | 1.073 | 1,103.000 | 0.612 | 0.000 |
| LU | 1,376.400 | 4.933 | 2,253.638 | 1,300.000 | 706.000 | 0.153 | 0.674 | 2,002.000 | 0.095 | 0.000 |
| NL/Amprion | 7,924.400 | -6.093 | 3,159.886 | 3,159.886 | 0.000 | 0.000 | 0.945 | 634.000 | 2.650 | 0.000 |
| NL/TenneT | 1,400.600 | -3.548 | 1,840.114 | 1,840.114 | 4,163.000 | 1.684 | 0.000 | 0.000 | 0.000 | 0.000 |
| NO2 | 1,400.000 | -11.851 | 2,800.000 | 2,800.000 | 5,623.000 | 7.727 | 0.000 | 0.000 | 0.000 | 0.000 |
| PL | 3,391.000 | 7.076 | 2,000.000 | 3,000.000 | 0.000 | 0.000 | 1.053 | 1,397.000 | 0.141 | 0.000 |
| SE4 | 600.000 | -5.416 | 1,315.000 | 1,315.000 | 7,838.000 | 5.468 | 0.549 | 1,974.000 | 0.076 | 0.000 |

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
| 1 | 6,064,397.812 | 655.000 | 744.000 |
| 2 | 3,656,679.010 | 568.000 | 672.000 |
| 3 | 3,389,878.077 | 591.000 | 744.000 |
| 4 | 1,825,269.420 | 394.000 | 720.000 |
| 5 | 2,695,814.594 | 521.000 | 744.000 |
| 6 | 2,418,202.679 | 429.000 | 720.000 |
| 7 | 1,889,868.333 | 424.000 | 744.000 |
| 8 | 1,918,283.843 | 408.000 | 744.000 |
| 9 | 2,961,150.502 | 505.000 | 720.000 |
| 10 | 3,602,858.051 | 599.000 | 744.000 |
| 11 | 5,583,742.495 | 631.000 | 720.000 |
| 12 | 3,972,341.034 | 603.000 | 720.000 |

### hour_CET

| hour_CET | unserved_MWh | hours_unserved | hours |
| --- | --- | --- | --- |
| 0 | 1,339,946.941 | 198.000 | 364.000 |
| 1 | 1,266,705.043 | 192.000 | 364.000 |
| 2 | 1,211,194.715 | 187.000 | 364.000 |
| 3 | 1,180,164.407 | 184.000 | 364.000 |
| 4 | 1,183,149.949 | 183.000 | 364.000 |
| 5 | 1,302,628.953 | 206.000 | 364.000 |
| 6 | 1,501,359.897 | 244.000 | 364.000 |
| 7 | 1,745,185.963 | 289.000 | 364.000 |
| 8 | 1,905,642.789 | 320.000 | 364.000 |
| 9 | 2,121,223.787 | 346.000 | 364.000 |
| 10 | 2,044,650.629 | 359.000 | 364.000 |
| 11 | 2,225,604.575 | 360.000 | 364.000 |
| 12 | 2,264,468.590 | 361.000 | 364.000 |
| 13 | 2,170,218.971 | 359.000 | 364.000 |
| 14 | 1,968,157.854 | 347.000 | 364.000 |
| 15 | 1,900,787.987 | 322.000 | 364.000 |
| 16 | 1,753,687.900 | 278.000 | 364.000 |
| 17 | 1,669,485.435 | 239.000 | 364.000 |
| 18 | 1,586,126.786 | 235.000 | 364.000 |
| 19 | 1,578,631.451 | 215.000 | 364.000 |
| 20 | 1,554,591.466 | 222.000 | 364.000 |
| 21 | 1,546,930.853 | 230.000 | 364.000 |
| 22 | 1,539,164.203 | 225.000 | 364.000 |
| 23 | 1,418,776.702 | 227.000 | 364.000 |

### load_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (35279.697, 66099.235] | 1,748.000 | 35,279.698 | 66,099.235 | 1,733,324.968 | 552.000 |
| (66099.235, 76056.108] | 1,747.000 | 66,103.665 | 76,056.108 | 3,367,579.493 | 779.000 |
| (76056.108, 88571.454] | 1,747.000 | 76,057.961 | 88,571.454 | 8,078,933.395 | 1,535.000 |
| (88571.454, 103809.894] | 1,747.000 | 88,576.590 | 103,809.894 | 11,878,279.177 | 1,715.000 |
| (103809.894, 197220.177] | 1,747.000 | 103,857.137 | 197,220.177 | 14,920,368.815 | 1,747.000 |

### wind_solar_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (2260.326, 29030.898] | 1,748.000 | 2,260.327 | 29,030.898 | 791,506.469 | 480.000 |
| (29030.898, 47569.332] | 1,747.000 | 29,031.444 | 47,569.332 | 2,780,726.979 | 916.000 |
| (47569.332, 69149.57] | 1,747.000 | 47,577.829 | 69,149.570 | 7,415,661.084 | 1,477.000 |
| (69149.57, 98296.993] | 1,747.000 | 69,150.168 | 98,296.993 | 11,794,635.237 | 1,708.000 |
| (98296.993, 207712.69] | 1,747.000 | 98,407.271 | 207,712.690 | 17,195,956.079 | 1,747.000 |

## Generation ceilings and curtailment

| technology | available_MWh | dispatched_MWh | unused_available_MWh |
| --- | --- | --- | --- |
| balance | 21,709,503.682 | 20,962,573.939 | 746,929.743 |
| biomass | 59,488,743.359 | 53,027,971.238 | 6,460,772.121 |
| gas | 287,336,440.187 | 193,815,493.721 | 93,520,946.466 |
| hydro | 17,377,584.540 | 16,228,381.845 | 1,149,202.696 |
| import | 95,567,794.372 | 71,431,541.181 | 24,136,253.192 |
| other_conventional | 9,348,873.126 | 8,974,723.329 | 374,149.797 |
| other_renewable | 2,658,729.053 | 2,578,570.159 | 80,158.894 |
| pumped_storage | 21,306,112.052 | 20,909,048.622 | 397,063.430 |
| solar | 190,650,816.295 | 172,841,127.215 | 17,809,689.080 |
| wind_offshore | 131,483,552.662 | 47,243,951.128 | 84,239,601.534 |
| wind_onshore | 239,640,075.694 | 201,391,137.803 | 38,248,937.891 |

Unused wind/solar/import/zero-cost profile availability is curtailment; unused
thermal flexible availability is headroom, not dumped energy. There is no dump
decision variable; the converter's published Dump is already in replay load.
`@must_run` availability: 13.513823 TWh; unused:
0.814108 TWh;
257019 generator-hours are zero despite
positive availability. `flows/opf.py` sets only p_max_pu, no positive minimum.
Forced thermal output is absent from the actual solver path, not just undetected.

Copperplate hourly availability deficit: 0.000000 TWh. This
does not disprove local shortages or economic effects. Wind+solar unused:
140.298229 TWh; at least 14.211799 TWh exceeds its bus load
plus ALL incident export ratings, before Kirchhoff restrictions. This is a lower
bound on locally stranded renewable availability, not a shedding attribution.

| zone_id | tso_zone | wind_solar_available_MWh | load_MWh | incident_capacity_MW | wind_solar_local_export_excess_MWh |
| --- | --- | --- | --- | --- | --- |
| doerpen-w-380 | TenneT | 39,965,765.164 | 230,610.810 | 4,760.800 | 9,827,159.242 |
| emden-borssum-220 | TenneT | 7,921,752.973 | 941,258.230 | 632.200 | 2,547,509.390 |
| bertikow-220 | 50Hertz | 3,925,725.872 | 489,991.435 | 525.500 | 542,537.792 |
| buettel-380 | TenneT | 32,247,974.289 | 23,320.146 | 6,515.800 | 481,709.693 |
| st-huelfe-380 | TenneT | 2,060,260.251 | 448,108.466 | 221.600 | 376,908.992 |
| ibbenbueren-220 | Amprion | 2,177,905.571 | 1,352,120.545 | 197.400 | 170,968.258 |
| etzenricht-220 | TenneT | 2,160,057.883 | 1,045,071.343 | 713.600 | 80,784.956 |
| weida-220 | 50Hertz | 2,652,649.427 | 2,016,508.711 | 496.100 | 44,654.530 |
| cloppenburg-o-220 | TenneT | 3,190,574.175 | 2,176,475.543 | 441.400 | 40,347.200 |
| inhausen-220 | TenneT | 3,451,437.389 | 249,547.450 | 768.200 | 39,767.270 |

## Binding lines near top-20 buses (including boundary buses)

| line_id | bus | other_bus | capacity_MW | limit_hours | limit_hours_with_bus_shed | import_limit_hours_with_bus_shed | priced_hours_with_bus_shed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11TD8L301------I | wuhlheide-220 | marzahn-220 | 285.400 | 6001 | 3686 | 3686 | 3686 |
| 10T-AT-DE-000037 | AT@220 | pleinting-220 | 360.100 | 5436 | 3584 | 3584 | 3582 |
| 10T-AT-DE-10007U | AT@380 | leupolz-380 | 1,102.100 | 4591 | 3348 | 3348 | 3348 |
| 11TD380000581-LA | birkenfeld-220 | daxlanden-220 | 342.200 | 2865 | 2579 | 2579 | 2339 |
| 11T0-0000-0617-A | gronau-380 | hanekenfaehr-380 | 1,451.300 | 6302 | 2134 | 2134 | 2134 |
| 11T0-0000-1627-0 | CH@220 | gurtweil-220 | 320.100 | 3533 | 2057 | 2057 | 2019 |
| 11T0-0000-1953-M | mutterstadt-220 | y-mutterstadt-otterb-n-220 | 344.100 | 3803 | 2052 | 2052 | 2047 |
| 10T1001C--00062W | AT@220 | y-simbach-234-230-220 | 320.100 | 2288 | 1881 | 1881 | 1850 |
| 10T1001C--00061Y | AT@220 | y-simbach-233-230-220 | 320.100 | 2288 | 1881 | 1881 | 1845 |
| 10T-AT-DE-000029 | AT@220 | pirach-220 | 360.100 | 2415 | 1869 | 1869 | 1857 |
| 11T0-0000-0568-T | lambsheim-380 | buerstadt-380 | 1,451.300 | 2332 | 1847 | 1812 | 1847 |
| 10T1001C--00096F | LU | bauler-220 | 344.100 | 1755 | 1702 | 1702 | 0 |
| 10T-LU-DE-00001G | LU | bauler-220 | 344.100 | 1755 | 1702 | 1702 | 1698 |
| 11TD8L291------L | wuhlheide-220 | thyrow-220 | 256.100 | 1240 | 1232 | 1232 | 1232 |
| 10T-CH-DE-000034 | CH@220 | tiengen-220 | 239.000 | 1159 | 960 | 663 | 960 |
| 10T-CH-DE-000050 | CH@380 | trossingen-380 | 884.600 | 3111 | 544 | 544 | 544 |
| 10T-DE-FR-00002G | eichstetten-380 | FR/TransnetBW@380 | 1,179.000 | 5119 | 492 | 492 | 492 |
| 10T-CH-DE-00008V | CH@380 | kuehmoos-380 | 884.600 | 330 | 310 | 310 | 310 |
| 11T0-0000-1620-L | AT@220 | herbertingen-220 | 239.000 | 2247 | 415 | 261 | 415 |
| 11T0-0000-1638-U | gkmb-220 | gkm-220 | 554.800 | 113 | 96 | 96 | 96 |
| 10T1001C--00037V | AT@220 | voehringen-220 | 469.500 | 74 | 74 | 74 | 74 |
| 10T-DE-NL-00006L | siersdorf-380 | NL/Amprion | 1,151.800 | 70 | 62 | 62 | 62 |
| 10T-CH-DE-000026 | CH@380 | tiengen-380 | 825.600 | 21 | 21 | 21 | 21 |
| 11T0-0000-0689-D | lambsheim-380 | weingarten-380 | 1,451.300 | 1987 | 304 | 5 | 304 |
| 11T0-0000-0237-M | edelstahl-220 | osterath-220 | 344.100 | 3 | 3 | 3 | 3 |
| 11TD380000560-LO | eichstetten-380 | kuehmoos-380 | 1,096.500 | 2 | 0 | 0 | 0 |
| 11T0-0000-1447-2 | edelstahl-220 | y-edelstahl-utfort-w-220 | 344.100 | 0 | 0 | 0 | 0 |
| 11TD380000588-LJ | eichstetten-380 | daxlanden-380 | 1,345.300 | 0 | 0 | 0 | 0 |
| 11TD380000577-LS | eichstetten-380 | daxlanden-380 | 1,382.200 | 0 | 0 | 0 | 0 |
| 11T0-0000-1639-R | gkmb-220 | neurott-220 | 714.900 | 0 | 0 | 0 | 0 |

## References

2023: 0.540554 TWh in 2350 h; 8.289215 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | 2023_MWh | 2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,493,207.893 | 0.000 | 0.000 | 1,448.000 | 160,566.301 | 163.000 |
| birkenfeld-220 | 1,073,757.981 | 6,283.208 | 399.000 | 4,504.000 | 69,263.307 | 252.000 |
| edelstahl-220 | 809,430.819 | 0.000 | 0.000 | 3,150.000 | 78,793.154 | 236.000 |
| lambsheim-380 | 804,767.622 | 76.775 | 1.000 | 1,878.000 | 5,776.543 | 12.000 |
| gronau-380 | 770,363.544 | 768.015 | 4.000 | 2,204.000 | 54,714.435 | 159.000 |
| wuhlheide-220 | 633,852.236 | 51,269.300 | 1,173.000 | 3,973.000 | 43,809.675 | 247.000 |
| mutterstadt-220 | 633,261.467 | 0.000 | 0.000 | 2,487.000 | 48,652.003 | 168.000 |
| eichstetten-380 | 612,042.480 | 0.000 | 0.000 | 1,981.000 | 21,000.000 | 60.000 |
| weier-220 | 584,600.339 | 0.000 | 0.000 | 1,794.000 | 25,480.863 | 72.000 |
| oberbrunn-220 | 570,489.428 | 0.000 | 0.000 | 717.000 | 53,634.774 | 59.000 |

winter2023: 0.011351 TWh in 48 h; 0.733111 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | winter2023_MWh | winter2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,493,207.893 | 0.000 | 0.000 | 1,448.000 | 160,566.301 | 163.000 |
| birkenfeld-220 | 1,073,757.981 | 0.000 | 0.000 | 4,504.000 | 69,263.307 | 252.000 |
| edelstahl-220 | 809,430.819 | 0.000 | 0.000 | 3,150.000 | 78,793.154 | 236.000 |
| lambsheim-380 | 804,767.622 | 0.000 | 0.000 | 1,878.000 | 5,776.543 | 12.000 |
| gronau-380 | 770,363.544 | 0.000 | 0.000 | 2,204.000 | 54,714.435 | 159.000 |
| wuhlheide-220 | 633,852.236 | 0.000 | 0.000 | 3,973.000 | 43,809.675 | 247.000 |
| mutterstadt-220 | 633,261.467 | 0.000 | 0.000 | 2,487.000 | 48,652.003 | 168.000 |
| eichstetten-380 | 612,042.480 | 0.000 | 0.000 | 1,981.000 | 21,000.000 | 60.000 |
| weier-220 | 584,600.339 | 0.000 | 0.000 | 1,794.000 | 25,480.863 | 72.000 |
| oberbrunn-220 | 570,489.428 | 0.000 | 0.000 | 717.000 | 53,634.774 | 59.000 |

## Ranked conclusion

1. **Measured location:** 39.978486 TWh is unserved:
   22.509069 TWh at German internal buses and 17.469416 TWh
   at foreign boundary buses (unmet modeled exports, not German consumer demand).
   These are disjoint categories, not counterfactual causal shares.
2. **Network/placement mismatch:** wind+solar curtailment is 140.298229 TWh;
   at least 14.211799 TWh of renewable availability exceeds its own bus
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
   its bus (2.11% of shedding). This conservative per-bus
   lower bound is additive across buses, but overlaps the location categories
   above. Kirchhoff restrictions can make usable import capacity much smaller.
5. **Plant-window hypothesis partly disproved:** annual maxima cap availability,
   but `must_run` generators have no positive minimum output; they cannot force
   generation into overloaded buses. Moving plants or relaxing local ceilings
   could help, but their separate TWh benefit is unmeasured. No additive causal
   allocation of the remaining 39.134774 TWh is justified without
   controlled counterfactuals. Binding-line coincidences and timing buckets are
   evidence of association, not proof of a single corridor's causal contribution.
