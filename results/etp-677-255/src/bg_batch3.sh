#!/bin/bash
cd "$(dirname "$0")/.."
laneA() {
  L=logs/batch3a.log
  timeout 1300 python3 src/fib.py F31 5 --trans --hol 5 --nofail --timeout 1200 >> $L 2>&1
  timeout 2000 python3 src/fib.py F31 4 --trans --hol 1,1,1,1 --s0 0 --timeout 1800 >> $L 2>&1
  timeout 2000 python3 src/fib.py F31 5 --trans --hol 5 --s0 0 --timeout 1800 >> $L 2>&1
  timeout 2000 python3 src/fib.py F31 5 --trans --hol 4,1 --s0 0 --timeout 1800 >> $L 2>&1
  for c in "3 3 0" "3 2,1 0" "3 2,1 2" "3 1,1,1 0" "4 4 0" "4 3,1 0" "4 3,1 3" "4 2,2 0" "4 2,1,1 0" "4 2,1,1 2"; do
    set -- $c
    timeout 3500 src/certify.sh F31 $1 --trans --hol $2 --s0 $3 >> logs/certs.log 2>&1
  done
  echo LANEA_DONE >> $L
}
laneB() {
  L=logs/batch3b.log
  for c in "2,2,2 0" "2,2,1,1 0" "2,2,1,1 4" "2,1,1,1,1 0" "2,1,1,1,1 2" "1,1,1,1,1,1 0"; do
    set -- $c
    timeout 1400 python3 src/fib.py F31 6 --trans --hol $1 --s0 $2 --timeout 1200 --cnf /tmp/etp677_B_$1_$2.cnf >> $L 2>&1
  done
  echo LANEB_DONE >> $L
}
laneC() {
  timeout 7000 python3 src/split_l0.py 10 2400 logs/l0split_n10.log > logs/l0split_n10_resume.log 2>&1
}
laneA & laneB & laneC & wait
