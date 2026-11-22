# Validation of the 2030 backcast against SMARD

**13 checks with a tolerance: 6 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 82.6% | 74.9% | share | 9.4% | 10% | **PASS** |
| net export per neighbour | AT | 0.78 | 0.54 | TWh | 23.1% | 10% | **FAIL** |
| net export per neighbour | BE | 0.02 | 0.02 | TWh | 5.1% | 10% | **PASS** |
| net export per neighbour | CH | 0.54 | 0.56 | TWh | 1.4% | 10% | **PASS** |
| net export per neighbour | CZ | 0.70 | 0.70 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.16 | -0.12 | TWh | 8.3% | 10% | **PASS** |
| net export per neighbour | DK2 | -0.25 | -0.04 | TWh | 59.4% | 10% | **FAIL** |
| net export per neighbour | FR | -0.01 | -0.04 | TWh | 4.3% | 10% | **PASS** |
| net export per neighbour | LU | 0.16 | 0.13 | TWh | 10.7% | 10% | **FAIL** |
| net export per neighbour | NL | -0.23 | -0.13 | TWh | 15.8% | 10% | **FAIL** |
| net export per neighbour | NO2 | -0.21 | -0.11 | TWh | 17.3% | 10% | **FAIL** |
| net export per neighbour | PL | 0.52 | 0.52 | TWh | 0.8% | 10% | **PASS** |
| net export per neighbour | SE4 | -0.07 | 0.03 | TWh | 28.1% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | 0.36 | 0.36 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.25 | -0.04 | TWh | 0.21 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.52 | 0.52 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - AT | 0.27 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | 0.02 | 0.02 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | Amprion - CH | 0.19 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | -0.00 | -0.01 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.16 | 0.13 | TWh | 0.02 TWh |
| net export per TSO zone and neighbour | Amprion - NL | -0.15 | -0.14 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | TenneT - AT | 0.36 | 0.51 | TWh | 0.15 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | 0.34 | 0.34 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.16 | -0.12 | TWh | 0.04 TWh |
| net export per TSO zone and neighbour | TenneT - NL | -0.09 | 0.01 | TWh | 0.10 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.21 | -0.11 | TWh | 0.10 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.07 | 0.03 | TWh | 0.10 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | 0.15 | 0.03 | TWh | 0.12 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | 0.35 | 0.56 | TWh | 0.20 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | -0.00 | -0.04 | TWh | 0.03 TWh |
| generation other than wind and solar | Germany | 4.27 | 8.53 | TWh | 99.5% |
| biomass generated | Germany | 1.98 | 1.76 | TWh | 11.1% |
| gas generated | Germany | 0.55 | 5.22 | TWh | 853.0% |
| hydro generated | Germany | 0.69 | 0.60 | TWh | 12.6% |
| other_conventional generated | Germany | 0.29 | 0.28 | TWh | 4.9% |
| other_renewable generated | Germany | 0.09 | 0.08 | TWh | 5.5% |
| pumped_storage generated | Germany | 0.68 | 0.58 | TWh | 13.6% |
| wind_onshore fed in | Germany | 7.39 | 6.54 | TWh | 11.5% |
| wind_offshore fed in | Germany | 3.56 | 0.89 | TWh | 75.1% |
| solar fed in | Germany | 9.94 | 8.99 | TWh | 9.5% |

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
- Load was left unserved in 177 hours (737.4 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
