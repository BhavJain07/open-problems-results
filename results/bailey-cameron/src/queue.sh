#!/bin/bash
cd $(dirname $0)/..
while [ ! -f data/batch53.done ]; do sleep 20; done
src/batch52.sh > data/q52_table.txt 2>&1
sed -i '' 's/^while \[ ! -f data\/batch53.done \].*$//' src/batch53b.sh
src/batch53b.sh
