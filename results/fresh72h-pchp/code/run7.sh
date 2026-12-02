PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for p in 2,2,3 2,5 3,4; do for k in 3 4 5; do timeout 1800 $PY cegar.py 7 $k $p | tail -2; done; done > n7.log 2>&1
