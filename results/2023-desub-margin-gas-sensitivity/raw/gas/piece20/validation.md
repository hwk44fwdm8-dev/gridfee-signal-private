# Validation of the 2023 backcast against SMARD

**13 checks with a tolerance: 2 FAILED.**

| Check | Item | Observed | Modelled | Unit | Deviation | Tolerance | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| wind north share | north = 50Hertz + TenneT | 76.6% | 76.4% | share | 0.2% | 10% | **PASS** |
| net export per neighbour | AT | -0.18 | -0.18 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | BE | -0.08 | -0.08 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | CH | -0.17 | -0.17 | TWh | 0.5% | 10% | **PASS** |
| net export per neighbour | CZ | -0.24 | -0.24 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | DK1 | -0.32 | -0.32 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | DK2 | -0.09 | -0.07 | TWh | 10.7% | 10% | **FAIL** |
| net export per neighbour | FR | -0.69 | -0.63 | TWh | 8.2% | 10% | **PASS** |
| net export per neighbour | LU | 0.10 | 0.10 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | NL | -0.24 | -0.24 | TWh | 0.2% | 10% | **PASS** |
| net export per neighbour | NO2 | -0.34 | -0.34 | TWh | 0.3% | 10% | **PASS** |
| net export per neighbour | PL | 0.20 | 0.20 | TWh | 0.0% | 10% | **PASS** |
| net export per neighbour | SE4 | -0.06 | -0.03 | TWh | 52.4% | 10% | **FAIL** |

## Comparisons without a verdict

| Check | Item | Observed | Modelled | Unit | Deviation |
| --- | --- | --- | --- | --- | --- |
| net export per TSO zone and neighbour | 50Hertz - CZ | -0.02 | -0.02 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | 50Hertz - DK2 | -0.09 | -0.07 | TWh | 0.01 TWh |
| net export per TSO zone and neighbour | 50Hertz - PL | 0.20 | 0.20 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - AT | -0.02 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - BE | -0.08 | -0.08 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - CH | -0.09 | – | TWh | – |
| net export per TSO zone and neighbour | Amprion - FR | -0.53 | -0.51 | TWh | 0.02 TWh |
| net export per TSO zone and neighbour | Amprion - LU | 0.10 | 0.10 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | Amprion - NL | -0.23 | -0.23 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - AT | -0.16 | -0.02 | TWh | 0.13 TWh |
| net export per TSO zone and neighbour | TenneT - CZ | -0.22 | -0.22 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - DK1 | -0.32 | -0.32 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - NL | -0.01 | -0.01 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - NO2 | -0.34 | -0.34 | TWh | 0.00 TWh |
| net export per TSO zone and neighbour | TenneT - SE4 | -0.06 | -0.03 | TWh | 0.03 TWh |
| net export per TSO zone and neighbour | TransnetBW - AT | 0.00 | -0.15 | TWh | 0.16 TWh |
| net export per TSO zone and neighbour | TransnetBW - CH | -0.07 | -0.17 | TWh | 0.09 TWh |
| net export per TSO zone and neighbour | TransnetBW - FR | -0.17 | -0.12 | TWh | 0.04 TWh |
| generation other than wind and solar | Germany | 7.97 | 8.08 | TWh | 1.4% |
| biomass generated | Germany | 1.16 | 1.16 | TWh | 0.2% |
| gas generated | Germany | 1.70 | 1.69 | TWh | 0.6% |
| hard_coal generated | Germany | 0.96 | 0.92 | TWh | 3.6% |
| hydro generated | Germany | 0.59 | 0.58 | TWh | 0.9% |
| lignite generated | Germany | 2.63 | 2.80 | TWh | 6.5% |
| nuclear generated | Germany | 0.00 | 0.00 | TWh | – |
| other_conventional generated | Germany | 0.57 | 0.57 | TWh | 0.0% |
| other_renewable generated | Germany | 0.03 | 0.03 | TWh | 0.0% |
| pumped_storage generated | Germany | 0.33 | 0.33 | TWh | 2.1% |
| wind_onshore fed in | Germany | 1.20 | 1.20 | TWh | 0.1% |
| wind_offshore fed in | Germany | 0.35 | 0.34 | TWh | 2.6% |
| solar fed in | Germany | 3.12 | 3.11 | TWh | 0.3% |

## Notes

- 292 hours solved; 4 hours of the year left out because cross-border flows or national generation are missing.
- The lines are those of /home/ubuntu/work/desub_check/sensitivity/network_0.70; the header of its lines.csv says where their capacities and susceptances come from and what in them is an ASSUMPTION (docs/NETWORK.md).
- Wind and solar feed-in is split over the zones of each TSO zone hour by hour with the capacity factors in capacity_factors_2023.csv, built from weather data with a generic power curve (an ASSUMPTION, docs/DATA.md).
- Generation other than wind and solar is modelled per fuel and placed by each zone's share of the fuel's capacity (generation_shares.csv, from MaStR).
- nuclear, lignite, gas, hard_coal are dispatched by plant efficiency class (plant_efficiency.csv, a plant list of 2020) at fuel and CO2 cost divided by efficiency (generation_costs_2023.csv, monthly prices from fuel_prices_2023.csv); all ASSUMPTIONS, docs/DATA.md. Per fuel, the capacity available is its highest observed national output of the year, and its lowest observed output of the year runs at no cost. The observed output therefore bounds the modelled fuel mix; within those bounds the cost decides. Where SMARD's load, generation and cross-border flows do not balance in an hour, the difference is spread over the zones like demand. Not a market model.
- Observed cross-border flows are fixed per TSO zone and neighbour for CZ/50Hertz, CZ/TenneT, FR/Amprion, FR/TransnetBW, NL/Amprion, NL/TenneT: each of these borders carries the flow SMARD reports for it, instead of the model dividing the neighbour's flow over its lines.
- BE: the observed flow is above the 1,000 MW of line capacity in 131 hours (up to 1,002 MW) and was cut to it (0.1 GWh).
- DK2: the observed flow is above the 600 MW of line capacity in 2271 hours (up to 1,004 MW) and was cut to it (338.9 GWh).
- NO2: the observed flow is above the 1,400 MW of line capacity in 1781 hours (up to 1,442 MW) and was cut to it (10.5 GWh).
- SE4: the observed flow is above the 600 MW of line capacity in 3942 hours (up to 619 MW) and was cut to it (64.6 GWh).
- CZ/TenneT: the observed flow is above the 1,965 MW of line capacity in 9 hours (up to 2,027 MW) and was cut to it (0.3 GWh).
- FR/Amprion: the observed flow is above the 2,704 MW of line capacity in 32 hours (up to 3,050 MW) and was cut to it (2.5 GWh).
- FR/TransnetBW: the observed flow is above the 1,472 MW of line capacity in 254 hours (up to 2,107 MW) and was cut to it (40.0 GWh).
- NL/TenneT: the observed flow is above the 1,401 MW of line capacity in 591 hours (up to 1,802 MW) and was cut to it (62.4 GWh).
- Load was left unserved in 8 hours (0.4 GWh). Their shadow prices reflect the cost of unserved load, not data, so those hours are not part of the fee signal; they are listed in unserved_load_hours.csv.
