# Validation of the 2030 backcast against SMARD

**13 checks with a tolerance: 6 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 82.7% | 73.9% | share | 10.6% | 10% | **FAIL** |
| net export per neighbour | AT | 0.56 | 0.30 | TWh | 21.1% | 10% | **FAIL** |
| net export per neighbour | BE | 0.15 | 0.14 | TWh | 5.7% | 10% | **PASS** |
| net export per neighbour | CH | 0.60 | 0.62 | TWh | 2.0% | 10% | **PASS** |
| net export per neighbour | CZ | 0.69 | 0.69 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.33 | -0.28 | TWh | 8.8% | 10% | **PASS** |
| net export per neighbour | DK2 | -0.41 | -0.07 | TWh | 73.8% | 10% | **FAIL** |
| net export per neighbour | FR | 0.30 | 0.01 | TWh | 28.3% | 10% | **FAIL** |
| net export per neighbour | LU | 0.20 | 0.16 | TWh | 15.5% | 10% | **FAIL** |
| net export per neighbour | NL | 0.45 | 0.39 | TWh | 7.5% | 10% | **PASS** |
| net export per neighbour | NO2 | -0.07 | -0.05 | TWh | 3.5% | 10% | **PASS** |
| net export per neighbour | PL | 0.40 | 0.39 | TWh | 3.0% | 10% | **PASS** |
| net export per neighbour | SE4 | -0.09 | 0.03 | TWh | 32.9% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | 0.36 | 0.36 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.41 | -0.07 | TWh | 0.34 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.40 | 0.39 | TWh | 0.02 TWh |
| net export per TSO zone and neighbour | Amprion - AT | 0.19 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | 0.15 | 0.14 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | Amprion - CH | 0.21 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | 0.20 | 0.01 | TWh | 0.19 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.20 | 0.16 | TWh | 0.04 TWh |
| net export per TSO zone and neighbour | Amprion - NL | 0.28 | 0.23 | TWh | 0.05 TWh |
| net export per TSO zone and neighbour | TenneT - AT | 0.26 | 0.38 | TWh | 0.12 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | 0.34 | 0.34 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.33 | -0.28 | TWh | 0.05 TWh |
| net export per TSO zone and neighbour | TenneT - NL | 0.17 | 0.16 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.07 | -0.05 | TWh | 0.02 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.09 | 0.03 | TWh | 0.11 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | 0.11 | -0.08 | TWh | 0.19 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | 0.39 | 0.62 | TWh | 0.23 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | 0.10 | 0.00 | TWh | 0.10 TWh |
| generation other than wind and solar | Germany | 4.52 | 8.89 | TWh | 96.7% |
| biomass generated | Germany | 1.98 | 1.72 | TWh | 13.1% |
| gas generated | Germany | 0.73 | 5.55 | TWh | 664.8% |
| hydro generated | Germany | 0.62 | 0.55 | TWh | 11.7% |
| other_conventional generated | Germany | 0.29 | 0.28 | TWh | 5.0% |
| other_renewable generated | Germany | 0.09 | 0.08 | TWh | 4.1% |
| pumped_storage generated | Germany | 0.81 | 0.70 | TWh | 13.3% |
| wind_onshore fed in | Germany | 7.90 | 6.80 | TWh | 13.9% |
| wind_offshore fed in | Germany | 3.83 | 0.88 | TWh | 77.0% |
| solar fed in | Germany | 10.75 | 9.65 | TWh | 10.3% |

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
- Load was left unserved in 176 hours (1,325.3 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
