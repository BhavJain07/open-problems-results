#!/bin/bash
cd results/raid6-min-density
for k in 9 10; do
while read t; do
  timeout 900 nice src/orbits 9 $k $t 200 > runs/tmp_ans.txt 2>/dev/null; rc=$?
  echo "k=$k type=$t rc=$rc $(tail -1 runs/tmp_ans.txt)" >> runs/ansatz9.log
  grep CODE runs/tmp_ans.txt >> runs/ansatz9_codes.txt
done < runs/types9.txt
done
