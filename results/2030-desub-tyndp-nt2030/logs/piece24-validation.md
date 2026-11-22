# Validation of the 2030 backcast against SMARD

**13 checks with a tolerance: 10 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 85.3% | 75.8% | share | 11.2% | 10% | **FAIL** |
| net export per neighbour | AT | 0.48 | 0.17 | TWh | 25.6% | 10% | **FAIL** |
| net export per neighbour | BE | -0.18 | -0.18 | TWh | 1.7% | 10% | **PASS** |
| net export per neighbour | CH | -0.08 | -0.13 | TWh | 5.2% | 10% | **PASS** |
| net export per neighbour | CZ | 0.39 | 0.39 | TWh | 0.8% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.81 | -0.72 | TWh | 10.8% | 10% | **FAIL** |
| net export per neighbour | DK2 | -0.52 | -0.12 | TWh | 74.5% | 10% | **FAIL** |
| net export per neighbour | FR | -1.03 | -0.57 | TWh | 38.5% | 10% | **FAIL** |
| net export per neighbour | LU | 0.15 | 0.13 | TWh | 11.9% | 10% | **FAIL** |
| net export per neighbour | NL | -0.82 | -0.53 | TWh | 26.5% | 10% | **FAIL** |
| net export per neighbour | NO2 | -0.65 | -0.33 | TWh | 47.7% | 10% | **FAIL** |
| net export per neighbour | PL | 0.22 | 0.09 | TWh | 27.1% | 10% | **FAIL** |
| net export per neighbour | SE4 | -0.28 | -0.02 | TWh | 71.1% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | 0.20 | 0.20 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.52 | -0.12 | TWh | 0.40 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.22 | 0.09 | TWh | 0.13 TWh |
| net export per TSO zone and neighbour | Amprion - AT | 0.16 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | -0.18 | -0.18 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - CH | -0.03 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | -0.68 | -0.34 | TWh | 0.34 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.15 | 0.13 | TWh | 0.02 TWh |
| net export per TSO zone and neighbour | Amprion - NL | -0.52 | -0.49 | TWh | 0.03 TWh |
| net export per TSO zone and neighbour | TenneT - AT | 0.22 | 0.18 | TWh | 0.05 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | 0.19 | 0.19 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.81 | -0.72 | TWh | 0.09 TWh |
| net export per TSO zone and neighbour | TenneT - NL | -0.30 | -0.04 | TWh | 0.27 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.65 | -0.33 | TWh | 0.32 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.28 | -0.02 | TWh | 0.26 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | 0.09 | -0.01 | TWh | 0.10 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | -0.05 | -0.13 | TWh | 0.08 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | -0.35 | -0.24 | TWh | 0.11 TWh |
| generation other than wind and solar | Germany | 6.60 | 10.73 | TWh | 62.7% |
| biomass generated | Germany | 1.98 | 1.84 | TWh | 7.1% |
| gas generated | Germany | 3.10 | 7.46 | TWh | 140.7% |
| hydro generated | Germany | 0.51 | 0.50 | TWh | 2.9% |
| other_conventional generated | Germany | 0.29 | 0.28 | TWh | 2.7% |
| other_renewable generated | Germany | 0.09 | 0.09 | TWh | 1.4% |
| pumped_storage generated | Germany | 0.63 | 0.57 | TWh | 9.2% |
| wind_onshore fed in | Germany | 6.20 | 5.47 | TWh | 11.8% |
| wind_offshore fed in | Germany | 4.64 | 1.05 | TWh | 77.4% |
| solar fed in | Germany | 3.27 | 3.09 | TWh | 5.6% |

## Notes

- 291 hours solved; 0 hours of the year left out because cross-border flows or national generation are missing.
- The lines are those of /home/ubuntu/work/desub2030/run-296b0d4/network; the header of its lines.csv says where their capacities and susceptances come from and what in them is an ASSUMPTION (docs/NETWORK.md).
- Generation other than wind and solar is modelled per fuel and placed by each zone's share of the fuel's capacity (generation_shares.csv, from MaStR).
- nuclear, lignite, gas, hard_coal are dispatched by plant efficiency class (plant_efficiency.csv, a plant list of 2020) at fuel and CO2 cost divided by efficiency (generation_costs_2030.csv, monthly prices from fuel_prices_2030.csv); all ASSUMPTIONS, docs/DATA.md. Per fuel, the capacity available is its highest observed national output of the year, and its lowest observed output of the year runs at no cost. The observed output therefore bounds the modelled fuel mix; within those bounds the cost decides. Where SMARD's load, generation and cross-border flows do not balance in an hour, the difference is spread over the zones like demand. Not a market model.
- Observed cross-border flows are fixed per TSO zone and neighbour for CZ/50Hertz, CZ/TenneT, FR/Amprion, FR/TransnetBW, NL/Amprion, NL/TenneT: each of these borders carries the flow SMARD reports for it, instead of the model dividing the neighbour's flow over its lines.
- AT: the observed flow is above the 6,648 MW of line capacity in 3211 hours (up to 7,500 MW) and was cut to it (2,539.7 GWh).
- DK2: the observed flow is above the 600 MW of line capacity in 6620 hours (up to 2,994 MW) and was cut to it (9,428.6 GWh).
- LU: the observed flow is above the 1,376 MW of line capacity in 706 hours (up to 2,254 MW) and was cut to it (153.2 GWh).
- NO2: the observed flow is above the 1,400 MW of line capacity in 5623 hours (up to 2,800 MW) and was cut to it (7,727.4 GWh).
- SE4: the observed flow is above the 600 MW of line capacity in 7838 hours (up to 1,315 MW) and was cut to it (5,467.6 GWh).
- FR/Amprion: the observed flow is above the 2,704 MW of line capacity in 6068 hours (up to 3,160 MW) and was cut to it (2,717.5 GWh).
- FR/TransnetBW: the observed flow is above the 1,472 MW of line capacity in 5999 hours (up to 1,640 MW) and was cut to it (990.7 GWh).
- NL/TenneT: the observed flow is above the 1,401 MW of line capacity in 4163 hours (up to 1,840 MW) and was cut to it (1,683.7 GWh).
- Load was left unserved in 236 hours (1,414.1 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
