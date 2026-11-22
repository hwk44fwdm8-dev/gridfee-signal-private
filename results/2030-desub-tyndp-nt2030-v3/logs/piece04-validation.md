# Validation of the 2030 backcast against SMARD

**13 checks with a tolerance: 9 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 82.6% | 74.7% | share | 9.6% | 10% | **PASS** |
| net export per neighbour | AT | 0.05 | -0.13 | TWh | 12.7% | 10% | **FAIL** |
| net export per neighbour | BE | -0.05 | -0.08 | TWh | 21.9% | 10% | **FAIL** |
| net export per neighbour | CH | -0.17 | -0.04 | TWh | 14.5% | 10% | **FAIL** |
| net export per neighbour | CZ | 0.32 | 0.32 | TWh | 1.5% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.62 | -0.41 | TWh | 33.4% | 10% | **FAIL** |
| net export per neighbour | DK2 | -0.52 | -0.11 | TWh | 77.9% | 10% | **FAIL** |
| net export per neighbour | FR | -0.62 | -0.64 | TWh | 1.7% | 10% | **PASS** |
| net export per neighbour | LU | 0.18 | 0.15 | TWh | 14.2% | 10% | **FAIL** |
| net export per neighbour | NL | -0.51 | -0.34 | TWh | 23.6% | 10% | **FAIL** |
| net export per neighbour | NO2 | -0.58 | -0.30 | TWh | 42.5% | 10% | **FAIL** |
| net export per neighbour | PL | 0.01 | -0.02 | TWh | 6.7% | 10% | **PASS** |
| net export per neighbour | SE4 | -0.32 | -0.04 | TWh | 80.6% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | 0.17 | 0.16 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.52 | -0.11 | TWh | 0.41 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.01 | -0.02 | TWh | 0.03 TWh |
| net export per TSO zone and neighbour | Amprion - AT | 0.02 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | -0.05 | -0.08 | TWh | 0.03 TWh |
| net export per TSO zone and neighbour | Amprion - CH | -0.06 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | -0.41 | -0.36 | TWh | 0.05 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.18 | 0.15 | TWh | 0.03 TWh |
| net export per TSO zone and neighbour | Amprion - NL | -0.32 | -0.33 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | TenneT - AT | 0.02 | -0.02 | TWh | 0.04 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | 0.16 | 0.16 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.62 | -0.41 | TWh | 0.21 TWh |
| net export per TSO zone and neighbour | TenneT - NL | -0.19 | -0.01 | TWh | 0.18 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.58 | -0.30 | TWh | 0.28 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.32 | -0.04 | TWh | 0.27 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | 0.01 | -0.11 | TWh | 0.12 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | -0.11 | -0.04 | TWh | 0.07 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | -0.21 | -0.28 | TWh | 0.07 TWh |
| generation other than wind and solar | Germany | 7.75 | 11.25 | TWh | 45.2% |
| biomass generated | Germany | 1.99 | 1.83 | TWh | 8.0% |
| gas generated | Germany | 4.27 | 7.96 | TWh | 86.4% |
| hydro generated | Germany | 0.40 | 0.40 | TWh | 1.0% |
| other_conventional generated | Germany | 0.35 | 0.34 | TWh | 2.7% |
| other_renewable generated | Germany | 0.09 | 0.09 | TWh | 0.9% |
| pumped_storage generated | Germany | 0.65 | 0.64 | TWh | 1.3% |
| wind_onshore fed in | Germany | 8.67 | 7.25 | TWh | 16.4% |
| wind_offshore fed in | Germany | 4.19 | 1.53 | TWh | 63.4% |
| solar fed in | Germany | 3.00 | 2.86 | TWh | 4.8% |

## Notes

- 292 hours solved; 0 hours of the year left out because cross-border flows or national generation are missing.
- The lines are those of /home/ubuntu/work/desub2030/run-v3-e285f93/network; the header of its lines.csv says where their capacities and susceptances come from and what in them is an ASSUMPTION (docs/NETWORK.md).
- Generation other than wind and solar is modelled per fuel and placed by each zone's share of the fuel's capacity (generation_shares.csv, from MaStR).
- nuclear, lignite, gas, hard_coal are dispatched by plant efficiency class (plant_efficiency.csv, a plant list of 2020) at fuel and CO2 cost divided by efficiency (generation_costs_2030.csv, monthly prices from fuel_prices_2030.csv); all ASSUMPTIONS, docs/DATA.md. Per fuel, the capacity available is its highest observed national output of the year, and its lowest observed output of the year runs at no cost. The observed output therefore bounds the modelled fuel mix; within those bounds the cost decides. Where SMARD's load, generation and cross-border flows do not balance in an hour, the difference is spread over the zones like demand. Not a market model.
- Observed cross-border flows are fixed per TSO zone and neighbour for CZ/50Hertz, CZ/TenneT, FR/Amprion, FR/TransnetBW, NL/Amprion, NL/TenneT: each of these borders carries the flow SMARD reports for it, instead of the model dividing the neighbour's flow over its lines.
- A neighbour's 220 and 380 kV lines do not meet abroad: each voltage level has its own boundary zone, with the part of the observed flow that the capacity of its lines is of the border's (an assumption).
- DK2: the observed flow is above the 600 MW of line capacity in 6620 hours (up to 2,994 MW) and was cut to it (9,428.6 GWh).
- LU: the observed flow is above the 1,376 MW of line capacity in 706 hours (up to 2,254 MW) and was cut to it (153.2 GWh).
- NO2: the observed flow is above the 1,400 MW of line capacity in 5623 hours (up to 2,800 MW) and was cut to it (7,727.4 GWh).
- SE4: the observed flow is above the 600 MW of line capacity in 7838 hours (up to 1,315 MW) and was cut to it (5,467.6 GWh).
- NL/TenneT: the observed flow is above the 1,401 MW of line capacity in 4163 hours (up to 1,840 MW) and was cut to it (1,683.7 GWh).
- AT@220: the observed flow is above the 3,504 MW of line capacity in 3211 hours (up to 3,953 MW) and was cut to it (1,338.6 GWh).
- AT@380: the observed flow is above the 3,144 MW of line capacity in 3211 hours (up to 3,547 MW) and was cut to it (1,201.1 GWh).
- FR/Amprion@220: the observed flow is above the 197 MW of line capacity in 6068 hours (up to 231 MW) and was cut to it (198.4 GWh).
- FR/Amprion@380: the observed flow is above the 2,506 MW of line capacity in 6068 hours (up to 2,930 MW) and was cut to it (2,519.1 GWh).
- FR/TransnetBW@220: the observed flow is above the 293 MW of line capacity in 5999 hours (up to 327 MW) and was cut to it (197.4 GWh).
- FR/TransnetBW@380: the observed flow is above the 1,179 MW of line capacity in 5999 hours (up to 1,313 MW) and was cut to it (793.3 GWh).
- Load was left unserved in 244 hours (1,616.9 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
