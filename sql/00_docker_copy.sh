#!/bin/bash
# copy the raw FDIC files into the sqlserver container (BULK INSERT reads from /tmp there)
set -e
cd "$(dirname "$0")/../data/raw"

for f in banks_20*.csv; do
    q=${f#banks_}; q=${q%.csv}                                  # e.g. 2020Q1
    docker cp "$f" "sqlserver:/tmp/q${q:0:4}_${q:5:1}.csv"
done

# otherwise BULK INSERT gets "access denied"
docker exec -u root sqlserver bash -c 'chmod 644 /tmp/q20*.csv && ls -l /tmp/q20*.csv'
