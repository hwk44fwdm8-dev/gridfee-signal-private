# Validation of the 2030 backcast against SMARD

**13 checks with a tolerance: 8 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 83.9% | 75.8% | share | 9.7% | 10% | **PASS** |
| net export per neighbour | AT | -0.25 | -0.28 | TWh | 3.7% | 10% | **PASS** |
| net export per neighbour | BE | -0.19 | -0.20 | TWh | 0.9% | 10% | **PASS** |
| net export per neighbour | CH | -0.52 | -0.55 | TWh | 3.7% | 10% | **PASS** |
| net export per neighbour | CZ | 0.37 | 0.35 | TWh | 4.1% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.72 | -0.65 | TWh | 10.1% | 10% | **FAIL** |
| net export per neighbour | DK2 | -0.46 | -0.13 | TWh | 72.5% | 10% | **FAIL** |
| net export per neighbour | FR | -1.23 | -0.76 | TWh | 36.8% | 10% | **FAIL** |
| net export per neighbour | LU | 0.15 | 0.11 | TWh | 24.0% | 10% | **FAIL** |
| net export per neighbour | NL | -0.81 | -0.56 | TWh | 25.4% | 10% | **FAIL** |
| net export per neighbour | NO2 | -0.67 | -0.34 | TWh | 47.3% | 10% | **FAIL** |
| net export per neighbour | PL | 0.28 | 0.11 | TWh | 36.7% | 10% | **FAIL** |
| net export per neighbour | SE4 | -0.37 | -0.03 | TWh | 91.6% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | 0.19 | 0.17 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.46 | -0.13 | TWh | 0.33 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.28 | 0.11 | TWh | 0.17 TWh |
| net export per TSO zone and neighbour | Amprion - AT | -0.08 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | -0.19 | -0.20 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - CH | -0.18 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | -0.81 | -0.47 | TWh | 0.33 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.15 | 0.11 | TWh | 0.04 TWh |
| net export per TSO zone and neighbour | Amprion - NL | -0.51 | -0.52 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - AT | -0.11 | -0.16 | TWh | 0.04 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | 0.18 | 0.18 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.72 | -0.65 | TWh | 0.07 TWh |
| net export per TSO zone and neighbour | TenneT - NL | -0.30 | -0.04 | TWh | 0.26 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.67 | -0.34 | TWh | 0.33 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.37 | -0.03 | TWh | 0.34 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | -0.05 | -0.12 | TWh | 0.08 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | -0.34 | -0.55 | TWh | 0.21 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | -0.42 | -0.29 | TWh | 0.13 TWh |
| generation other than wind and solar | Germany | 9.01 | 11.57 | TWh | 28.4% |
| biomass generated | Germany | 1.98 | 1.87 | TWh | 5.4% |
| gas generated | Germany | 5.46 | 8.17 | TWh | 49.6% |
| hydro generated | Germany | 0.69 | 0.68 | TWh | 0.6% |
| other_conventional generated | Germany | 0.36 | 0.35 | TWh | 1.7% |
| other_renewable generated | Germany | 0.09 | 0.09 | TWh | 0.5% |
| pumped_storage generated | Germany | 0.43 | 0.40 | TWh | 6.9% |
| wind_onshore fed in | Germany | 6.66 | 6.06 | TWh | 9.0% |
| wind_offshore fed in | Germany | 3.98 | 0.99 | TWh | 75.2% |
| solar fed in | Germany | 1.35 | 1.31 | TWh | 2.7% |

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
- Load was left unserved in 264 hours (1,979.7 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
