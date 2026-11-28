#!/bin/bash
# copy the FDIC csv files into the sqlserver container (BULK INSERT reads from /tmp there)

set -e
cd "$HOME/Documents/semester 1 /econometrics/cvs files "

docker cp "banks_2020Q1.csv"      sqlserver:/tmp/q2020_1.csv
docker cp "banks_2020Q2.csv"      sqlserver:/tmp/q2020_2.csv
docker cp "banks_2020Q3.csv"      sqlserver:/tmp/q2020_3.csv
docker cp "banks_2020Q4.csv"      sqlserver:/tmp/q2020_4.csv
docker cp "banks_2021Q1.csv"      sqlserver:/tmp/q2021_1.csv
docker cp "banks_2021Q2.csv"      sqlserver:/tmp/q2021_2.csv
docker cp "banks_2021Q3.csv"      sqlserver:/tmp/q2021_3.csv
docker cp "banks_2021Q4.csv"      sqlserver:/tmp/q2021_4.csv
docker cp "banks_2022Q1.csv"      sqlserver:/tmp/q2022_1.csv
docker cp "banks_2022Q2.csv"      sqlserver:/tmp/q2022_2.csv
docker cp "banks_2022Q3.csv"      sqlserver:/tmp/q2022_3.csv
docker cp "before the crisis.csv" sqlserver:/tmp/q2022_4.csv   # 2022Q4
docker cp "after the crisis.csv"  sqlserver:/tmp/q2023_1.csv   # 2023Q1
docker cp "banks_2023Q2.csv"      sqlserver:/tmp/q2023_2.csv
docker cp "banks_2023Q3.csv"      sqlserver:/tmp/q2023_3.csv
docker cp "banks_2023Q4.csv"      sqlserver:/tmp/q2023_4.csv

# otherwise BULK INSERT gets "access denied"
docker exec -u root sqlserver bash -c 'chmod 644 /tmp/q20*.csv && ls -l /tmp/q20*.csv'
