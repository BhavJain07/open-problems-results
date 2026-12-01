#!/bin/bash
cd "$(dirname "$0")/.."
(timeout 4000 python3 src/fib.py F7a 5 --fix0 F5 --lam 3 --g0 1 --timeout 3600 > logs/fib_F7a_5_fix0_lam3_g1.log 2>&1) &
(timeout 4000 python3 src/fib.py F7b 5 --fix0 F5 --lam 3 --g0 1 --timeout 3600 > logs/fib_F7b_5_fix0_lam3_g1.log 2>&1) &
(timeout 14000 python3 src/split_l0.py 10 1800 > logs/l0split_n10.log 2>&1) &
wait
