#!/bin/bash
# usage: run.sh piece
cd /home/ubuntu/repos/gridfee-signal; S=/home/ubuntu/work/desub/shares; Y=/home/ubuntu/work/desub/year
.venv/bin/gridfee backcast --year 2023 --network /home/ubuntu/work/desub/network \
    --population-shares $S/population_shares.csv --capacity-shares $S/capacity_shares.csv \
    --capacity-factors $S/capacity_factors_2023.csv --generation-shares $S/generation_shares.csv \
    --generation-costs data/costs/generation_costs_2023.csv \
    --plant-efficiency $S/plant_efficiency.csv --fuel-prices data/costs/fuel_prices_2023.csv \
    --plant-window year --borders-by-tso --hours $Y/hours/$1.csv \
    --report-zones $S/report_zones.csv --report-weights $S/report_weights.csv --out $Y/piece$1 > $Y/piece$1.log 2>&1
echo "$1 exit $?" >> $Y/done.log
