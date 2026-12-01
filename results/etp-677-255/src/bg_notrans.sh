#!/bin/bash
cd "$(dirname "$0")/.."
L=logs/batch4_notrans.log
timeout 1500 python3 src/fib.py F31 2 --timeout 1200 --cnf /tmp/etp677_nt2.cnf >> $L 2>&1
timeout 1500 python3 src/fib.py F31 2 --nofail --timeout 1200 --cnf /tmp/etp677_nt2n.cnf >> $L 2>&1
timeout 2000 python3 src/fib.py F31 3 --timeout 1700 --cnf /tmp/etp677_nt3.cnf >> $L 2>&1
echo NT_DONE >> $L
