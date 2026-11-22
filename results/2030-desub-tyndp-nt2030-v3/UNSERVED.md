# Unserved-load diagnosis (saved-output analysis; no solves)

Grid `gridfee-signal-private-2030-v3`; reconstructed inputs using recorded shares, annual window
and costs. Nodal conservation checked against actual dispatch and flows: maximum
absolute residual 0.00000041 MW. The local-capacity lower bound never exceeds
actual bus shedding by 0.01 MW. One-hour snapshots, shedding threshold 1e-6 MW;
fixed CET for time buckets.

## Where: top 20 German internal buses

| zone_id | tso_zone | voltage_kv | region | unserved_MWh | hours_unserved | load_MWh | incident_capacity_MW | local_capacity_lower_bound_MWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | Amprion | 380.000 | DEA2 | 1,491,679.033 | 1445 | 9,571,293.044 | 2,603.100 | 0.000 |
| birkenfeld-220 | TransnetBW | 220.000 | DE12 | 1,072,790.109 | 4512 | 4,325,994.860 | 342.200 | 299,143.102 |
| edelstahl-220 | Amprion | 220.000 | DEA1 | 808,543.371 | 3152 | 3,196,099.503 | 688.200 | 0.000 |
| lambsheim-380 | Amprion | 380.000 | DEB3 | 803,503.156 | 1876 | 3,798,407.072 | 5,755.400 | 0.000 |
| gronau-380 | Amprion | 380.000 | DEA3 | 770,545.574 | 2208 | 2,752,170.042 | 5,206.200 | 0.000 |
| wuhlheide-220 | 50Hertz | 220.000 | DE30 | 634,083.161 | 3977 | 6,595,998.897 | 541.500 | 402,580.346 |
| mutterstadt-220 | Amprion | 220.000 | DEB3 | 633,735.375 | 2488 | 2,369,442.136 | 1,976.600 | 0.000 |
| eichstetten-380 | TransnetBW | 380.000 | DE13 | 612,543.037 | 1984 | 2,783,705.736 | 7,050.000 | 0.000 |
| weier-220 | TransnetBW | 220.000 | DE13 | 579,964.016 | 1775 | 3,042,071.858 | 2,263.700 | 0.000 |
| oberbrunn-220 | TenneT | 220.000 | DE21 | 570,813.551 | 726 | 7,654,846.966 | 2,200.000 | 0.000 |
| gkmb-220 | TransnetBW | 220.000 | DE12 | 559,880.768 | 2167 | 2,138,918.291 | 2,069.900 | 0.000 |
| regensburg-220 | TenneT | 220.000 | DE23 | 491,361.526 | 2475 | 2,793,265.796 | 214.500 | 50,446.464 |
| eichstetten-220 | TransnetBW | 220.000 | DE13 | 481,793.327 | 1646 | 2,783,705.736 | 2,690.600 | 0.000 |
| otterbach-380 | Amprion | 380.000 | DEB3 | 419,621.701 | 1205 | 5,351,977.107 | 5,705.600 | 0.000 |
| heidelberg-220 | TransnetBW | 220.000 | DE12 | 412,296.495 | 1648 | 1,979,048.133 | 289.200 | 351.906 |
| oberbachern-380 | TenneT | 380.000 | DE21 | 401,208.148 | 1510 | 2,268,511.376 | 4,668.800 | 0.000 |
| lechhausen-380 | TenneT | 380.000 | DE27 | 391,782.917 | 1096 | 3,095,490.254 | 2,506.400 | 0.000 |
| oberzier-380 | Amprion | 380.000 | DEA2 | 366,661.828 | 941 | 3,338,150.148 | 9,058.100 | 0.000 |
| kuppenheim-220 | TransnetBW | 220.000 | DE12 | 326,998.431 | 1806 | 1,703,895.941 | 2,596.700 | 0.000 |
| buehl-220 | TransnetBW | 220.000 | DE12 | 313,911.014 | 1803 | 1,578,048.414 | 845.200 | 0.000 |

Complete bus/substation tables and TSO totals are adjacent CSVs. Bus hours are not
additive. Region is NUTS2 from the private registry. Boundary voltage/region are
undefined; split names identify TSO/voltage where relevant.

| kind | unserved_MWh | hours_unserved |
| --- | --- | --- |
| boundary | 17,104,259.300 | 5,270.000 |
| internal | 22,321,084.412 | 5,891.000 |

| item | unserved_MWh | hours_unserved |
| --- | --- | --- |
| ('boundary', 'boundary/multiple') | 17,104,259.300 | 5,270.000 |
| ('internal', '50Hertz') | 1,424,604.406 | 4,583.000 |
| ('internal', 'Amprion') | 9,155,196.079 | 5,095.000 |
| ('internal', 'TenneT') | 4,116,402.718 | 3,975.000 |
| ('internal', 'TransnetBW') | 7,624,881.208 | 5,059.000 |

## Borders

| boundary | capacity_MW | scheduled_net_export_TWh | max_export_MW | max_import_MW | schedule_gt_capacity_hours | absolute_schedule_clipped_TWh | boundary_unserved_TWh | boundary_unserved_hours | adjacent_internal_unserved_TWh_nonadditive | boundary_local_lower_bound_TWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AT@220 | 3,503.900 | 8.632 | 3,953.015 | 3,953.015 | 3,211.000 | 1.339 | 5.733 | 3,733.000 | 0.182 | 0.000 |
| AT@380 | 3,144.000 | 7.745 | 3,546.985 | 3,546.985 | 3,211.000 | 1.201 | 4.356 | 3,506.000 | 0.162 | 0.000 |
| BE | 1,000.000 | -0.489 | 1,000.000 | 1,000.000 | 0.000 | 0.000 | 0.373 | 501.000 | 0.367 | 0.000 |
| CH@220 | 1,356.700 | 1.732 | 811.986 | 775.078 | 0.000 | 0.000 | 1.169 | 2,880.000 | 0.100 | 0.000 |
| CH@380 | 5,995.000 | 7.654 | 3,588.014 | 3,424.922 | 0.000 | 0.000 | 1.053 | 1,591.000 | 0.204 | 0.000 |
| CZ/50Hertz | 2,211.400 | 7.882 | 1,290.591 | 1,342.214 | 0.000 | 0.000 | 0.031 | 43.000 | 0.009 | 0.000 |
| CZ/TenneT | 1,965.000 | 7.386 | 1,209.409 | 1,257.786 | 0.000 | 0.000 | 0.004 | 19.000 | 0.000 | 0.000 |
| DK1 | 5,128.000 | -15.341 | 3,500.000 | 3,500.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| DK2 | 600.000 | -12.821 | 2,197.221 | 2,993.960 | 6,620.000 | 9.429 | 0.000 | 0.000 | 0.000 | 0.000 |
| FR/Amprion@220 | 197.400 | -0.549 | 230.725 | 230.725 | 6,068.000 | 0.198 | 0.040 | 277.000 | 0.016 | 0.000 |
| FR/Amprion@380 | 2,506.400 | -6.972 | 2,929.532 | 2,929.532 | 6,068.000 | 2.519 | 0.186 | 1,956.000 | 0.005 | 0.000 |
| FR/TransnetBW@220 | 293.400 | -0.778 | 326.746 | 326.746 | 5,999.000 | 0.197 | 0.230 | 926.000 | 0.482 | 0.000 |
| FR/TransnetBW@380 | 1,179.000 | -3.125 | 1,312.997 | 1,312.997 | 5,999.000 | 0.793 | 1.074 | 1,108.000 | 0.613 | 0.000 |
| LU | 1,376.400 | 4.933 | 2,253.638 | 1,300.000 | 706.000 | 0.153 | 0.675 | 2,001.000 | 0.094 | 0.000 |
| NL/Amprion | 7,924.400 | -6.093 | 3,159.886 | 3,159.886 | 0.000 | 0.000 | 0.945 | 636.000 | 2.648 | 0.000 |
| NL/TenneT | 1,400.600 | -3.548 | 1,840.114 | 1,840.114 | 4,163.000 | 1.684 | 0.000 | 0.000 | 0.000 | 0.000 |
| NO2 | 1,400.000 | -11.851 | 2,800.000 | 2,800.000 | 5,623.000 | 7.727 | 0.000 | 0.000 | 0.000 | 0.000 |
| PL | 3,391.000 | 7.076 | 2,000.000 | 3,000.000 | 0.000 | 0.000 | 1.054 | 1,399.000 | 0.141 | 0.000 |
| SE4 | 600.000 | -5.416 | 1,315.000 | 1,315.000 | 7,838.000 | 5.468 | 0.182 | 1,864.000 | 0.000 | 0.000 |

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
| 1 | 6,051,417.091 | 654.000 | 744.000 |
| 2 | 3,632,658.383 | 567.000 | 672.000 |
| 3 | 3,342,819.024 | 591.000 | 744.000 |
| 4 | 1,774,129.696 | 393.000 | 720.000 |
| 5 | 2,589,246.649 | 519.000 | 744.000 |
| 6 | 2,354,511.603 | 429.000 | 720.000 |
| 7 | 1,821,563.635 | 424.000 | 744.000 |
| 8 | 1,871,097.426 | 408.000 | 744.000 |
| 9 | 2,928,451.573 | 505.000 | 720.000 |
| 10 | 3,573,946.741 | 599.000 | 744.000 |
| 11 | 5,526,763.210 | 631.000 | 720.000 |
| 12 | 3,958,738.681 | 603.000 | 720.000 |

### hour_CET

| hour_CET | unserved_MWh | hours_unserved | hours |
| --- | --- | --- | --- |
| 0 | 1,328,509.953 | 198.000 | 364.000 |
| 1 | 1,255,247.390 | 192.000 | 364.000 |
| 2 | 1,199,895.789 | 187.000 | 364.000 |
| 3 | 1,169,500.919 | 184.000 | 364.000 |
| 4 | 1,171,666.418 | 183.000 | 364.000 |
| 5 | 1,290,478.677 | 203.000 | 364.000 |
| 6 | 1,485,663.445 | 244.000 | 364.000 |
| 7 | 1,718,848.243 | 288.000 | 364.000 |
| 8 | 1,864,862.581 | 320.000 | 364.000 |
| 9 | 2,074,566.817 | 346.000 | 364.000 |
| 10 | 1,996,131.073 | 359.000 | 364.000 |
| 11 | 2,176,835.610 | 360.000 | 364.000 |
| 12 | 2,217,456.265 | 361.000 | 364.000 |
| 13 | 2,125,897.012 | 358.000 | 364.000 |
| 14 | 1,925,427.179 | 347.000 | 364.000 |
| 15 | 1,858,637.583 | 322.000 | 364.000 |
| 16 | 1,728,416.784 | 278.000 | 364.000 |
| 17 | 1,656,211.075 | 239.000 | 364.000 |
| 18 | 1,579,005.444 | 235.000 | 364.000 |
| 19 | 1,570,627.342 | 215.000 | 364.000 |
| 20 | 1,547,112.886 | 222.000 | 364.000 |
| 21 | 1,539,798.244 | 230.000 | 364.000 |
| 22 | 1,532,796.112 | 225.000 | 364.000 |
| 23 | 1,411,750.872 | 227.000 | 364.000 |

### load_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (35279.697, 66099.235] | 1,748.000 | 35,279.698 | 66,099.235 | 1,714,333.062 | 551.000 |
| (66099.235, 76056.108] | 1,747.000 | 66,103.665 | 76,056.108 | 3,336,097.357 | 776.000 |
| (76056.108, 88571.454] | 1,747.000 | 76,057.961 | 88,571.454 | 8,000,959.414 | 1,535.000 |
| (88571.454, 103809.894] | 1,747.000 | 88,576.590 | 103,809.894 | 11,731,264.980 | 1,714.000 |
| (103809.894, 197220.177] | 1,747.000 | 103,857.137 | 197,220.177 | 14,642,688.899 | 1,747.000 |

### wind_solar_quintile

| item | hours | level_min_MW | level_max_MW | unserved_MWh | hours_unserved |
| --- | --- | --- | --- | --- | --- |
| (2260.326, 29030.898] | 1,748.000 | 2,260.327 | 29,030.898 | 776,301.225 | 478.000 |
| (29030.898, 47569.332] | 1,747.000 | 29,031.444 | 47,569.332 | 2,771,502.781 | 914.000 |
| (47569.332, 69149.57] | 1,747.000 | 47,577.829 | 69,149.570 | 7,386,328.007 | 1,476.000 |
| (69149.57, 98296.993] | 1,747.000 | 69,150.168 | 98,296.993 | 11,670,313.876 | 1,708.000 |
| (98296.993, 207712.69] | 1,747.000 | 98,407.271 | 207,712.690 | 16,820,897.824 | 1,747.000 |

## Generation ceilings and curtailment

| technology | available_MWh | dispatched_MWh | unused_available_MWh |
| --- | --- | --- | --- |
| balance | 21,709,503.682 | 20,958,988.241 | 750,515.441 |
| biomass | 59,488,743.359 | 53,041,955.368 | 6,446,787.991 |
| gas | 287,336,440.187 | 193,696,352.970 | 93,640,087.217 |
| hydro | 17,377,584.540 | 16,227,732.237 | 1,149,852.303 |
| import | 95,567,794.372 | 71,725,469.177 | 23,842,325.195 |
| other_conventional | 9,348,873.126 | 8,974,100.103 | 374,773.023 |
| other_renewable | 2,658,729.053 | 2,578,643.469 | 80,085.583 |
| pumped_storage | 21,306,112.052 | 20,908,751.249 | 397,360.803 |
| solar | 190,650,816.295 | 172,941,530.042 | 17,709,286.252 |
| wind_offshore | 131,483,552.662 | 46,959,397.709 | 84,524,154.953 |
| wind_onshore | 239,640,075.694 | 201,944,741.750 | 37,695,333.945 |

Unused wind/solar/import/zero-cost profile availability is curtailment; unused
thermal flexible availability is headroom, not dumped energy. There is no dump
decision variable; the converter's published Dump is already in replay load.
`@must_run` availability: 13.513823 TWh; unused:
0.813032 TWh;
257804 generator-hours are zero despite
positive availability. `flows/opf.py` sets only p_max_pu, no positive minimum.
Forced thermal output is absent from the actual solver path, not just undetected.

Copperplate hourly availability deficit: 0.000000 TWh. This
does not disprove local shortages or economic effects. Wind+solar unused:
139.928775 TWh; at least 14.211799 TWh exceeds its bus load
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
| 11TD8L301------I | wuhlheide-220 | marzahn-220 | 285.400 | 6007 | 3690 | 3690 | 3690 |
| 10T-AT-DE-000037 | AT@220 | pleinting-220 | 360.100 | 5440 | 3585 | 3585 | 3581 |
| 10T-AT-DE-10007U | AT@380 | leupolz-380 | 1,102.100 | 4591 | 3348 | 3348 | 3348 |
| 11TD380000581-LA | birkenfeld-220 | daxlanden-220 | 342.200 | 2868 | 2576 | 2576 | 2343 |
| 11T0-0000-0617-A | gronau-380 | hanekenfaehr-380 | 1,451.300 | 6317 | 2139 | 2139 | 2139 |
| 11T0-0000-1627-0 | CH@220 | gurtweil-220 | 320.100 | 3529 | 2054 | 2054 | 2016 |
| 11T0-0000-1953-M | mutterstadt-220 | y-mutterstadt-otterb-n-220 | 344.100 | 3799 | 2052 | 2052 | 2047 |
| 10T1001C--00062W | AT@220 | y-simbach-234-230-220 | 320.100 | 2290 | 1883 | 1883 | 1846 |
| 10T1001C--00061Y | AT@220 | y-simbach-233-230-220 | 320.100 | 2290 | 1883 | 1883 | 1844 |
| 10T-AT-DE-000029 | AT@220 | pirach-220 | 360.100 | 2416 | 1871 | 1871 | 1857 |
| 11T0-0000-0568-T | lambsheim-380 | buerstadt-380 | 1,451.300 | 2333 | 1848 | 1814 | 1848 |
| 10T1001C--00096F | LU | bauler-220 | 344.100 | 1754 | 1701 | 1701 | 0 |
| 10T-LU-DE-00001G | LU | bauler-220 | 344.100 | 1754 | 1701 | 1701 | 1698 |
| 11TD8L291------L | wuhlheide-220 | thyrow-220 | 256.100 | 1238 | 1230 | 1230 | 1230 |
| 10T-CH-DE-000034 | CH@220 | tiengen-220 | 239.000 | 1157 | 963 | 665 | 963 |
| 10T-CH-DE-000050 | CH@380 | trossingen-380 | 884.600 | 3108 | 544 | 544 | 544 |
| 10T-DE-FR-00002G | eichstetten-380 | FR/TransnetBW@380 | 1,179.000 | 5116 | 492 | 492 | 492 |
| 11TD2L0000002083 | regensburg-220 | schwandorf-220 | 214.500 | 1291 | 468 | 468 | 468 |
| 10T-CH-DE-00008V | CH@380 | kuehmoos-380 | 884.600 | 330 | 310 | 310 | 310 |
| 11T0-0000-1620-L | AT@220 | herbertingen-220 | 239.000 | 2252 | 415 | 261 | 415 |
| 11T0-0000-1638-U | gkmb-220 | gkm-220 | 554.800 | 113 | 96 | 96 | 96 |
| 10T1001C--00037V | AT@220 | voehringen-220 | 469.500 | 76 | 76 | 76 | 76 |
| 10T-DE-NL-00006L | siersdorf-380 | NL/Amprion | 1,151.800 | 69 | 61 | 61 | 61 |
| 10T-CH-DE-000026 | CH@380 | tiengen-380 | 825.600 | 21 | 21 | 21 | 21 |
| 11T0-0000-0689-D | lambsheim-380 | weingarten-380 | 1,451.300 | 1985 | 304 | 5 | 304 |
| 11T0-0000-0237-M | edelstahl-220 | osterath-220 | 344.100 | 3 | 3 | 3 | 3 |
| 11T0-0000-1447-2 | edelstahl-220 | y-edelstahl-utfort-w-220 | 344.100 | 0 | 0 | 0 | 0 |
| 11TD380000588-LJ | eichstetten-380 | daxlanden-380 | 1,345.300 | 0 | 0 | 0 | 0 |
| 11TD380000577-LS | eichstetten-380 | daxlanden-380 | 1,382.200 | 0 | 0 | 0 | 0 |
| 11T0-0000-1639-R | gkmb-220 | neurott-220 | 714.900 | 0 | 0 | 0 | 0 |

## References

2023: 0.540554 TWh in 2350 h; 7.837616 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | 2023_MWh | 2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,491,679.033 | 0.000 | 0.000 | 1,445.000 | 160,530.291 | 163.000 |
| birkenfeld-220 | 1,072,790.109 | 6,283.208 | 399.000 | 4,512.000 | 68,444.904 | 252.000 |
| edelstahl-220 | 808,543.371 | 0.000 | 0.000 | 3,152.000 | 78,490.659 | 236.000 |
| lambsheim-380 | 803,503.156 | 76.775 | 1.000 | 1,876.000 | 5,679.226 | 12.000 |
| gronau-380 | 770,545.574 | 768.015 | 4.000 | 2,208.000 | 54,714.958 | 159.000 |
| wuhlheide-220 | 634,083.161 | 51,269.300 | 1,173.000 | 3,977.000 | 43,815.205 | 247.000 |
| mutterstadt-220 | 633,735.375 | 0.000 | 0.000 | 2,488.000 | 48,646.585 | 168.000 |
| eichstetten-380 | 612,543.037 | 0.000 | 0.000 | 1,984.000 | 20,969.383 | 60.000 |
| weier-220 | 579,964.016 | 0.000 | 0.000 | 1,775.000 | 26,250.165 | 74.000 |
| oberbrunn-220 | 570,813.551 | 0.000 | 0.000 | 726.000 | 53,306.360 | 59.000 |

winter2023: 0.011351 TWh in 48 h; 0.195197 TWh of annual replay shedding is on buses with any shedding in that reference. Unequal periods/placements: not causal attribution. The per-bus CSV additionally compares the first 292 replay hours with winter2023.

| item | replay_MWh | winter2023_MWh | winter2023_hours | replay_hours | replay_first292_MWh | replay_first292_hours |
| --- | --- | --- | --- | --- | --- | --- |
| siersdorf-380 | 1,491,679.033 | 0.000 | 0.000 | 1,445.000 | 160,530.291 | 163.000 |
| birkenfeld-220 | 1,072,790.109 | 0.000 | 0.000 | 4,512.000 | 68,444.904 | 252.000 |
| edelstahl-220 | 808,543.371 | 0.000 | 0.000 | 3,152.000 | 78,490.659 | 236.000 |
| lambsheim-380 | 803,503.156 | 0.000 | 0.000 | 1,876.000 | 5,679.226 | 12.000 |
| gronau-380 | 770,545.574 | 0.000 | 0.000 | 2,208.000 | 54,714.958 | 159.000 |
| wuhlheide-220 | 634,083.161 | 0.000 | 0.000 | 3,977.000 | 43,815.205 | 247.000 |
| mutterstadt-220 | 633,735.375 | 0.000 | 0.000 | 2,488.000 | 48,646.585 | 168.000 |
| eichstetten-380 | 612,543.037 | 0.000 | 0.000 | 1,984.000 | 20,969.383 | 60.000 |
| weier-220 | 579,964.016 | 0.000 | 0.000 | 1,775.000 | 26,250.165 | 74.000 |
| oberbrunn-220 | 570,813.551 | 0.000 | 0.000 | 726.000 | 53,306.360 | 59.000 |

## Ranked conclusion

1. **Measured location:** 39.425344 TWh is unserved:
   22.321084 TWh at German internal buses and 17.104259 TWh
   at foreign boundary buses (unmet modeled exports, not German consumer demand).
   These are disjoint categories, not counterfactual causal shares.
2. **Network/placement mismatch:** wind+solar curtailment is 139.928775 TWh;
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
   its bus (2.14% of shedding). This conservative per-bus
   lower bound is additive across buses, but overlaps the location categories
   above. Kirchhoff restrictions can make usable import capacity much smaller.
5. **Plant-window hypothesis partly disproved:** annual maxima cap availability,
   but `must_run` generators have no positive minimum output; they cannot force
   generation into overloaded buses. Moving plants or relaxing local ceilings
   could help, but their separate TWh benefit is unmeasured. No additive causal
   allocation of the remaining 38.581632 TWh is justified without
   controlled counterfactuals. Binding-line coincidences and timing buckets are
   evidence of association, not proof of a single corridor's causal contribution.
