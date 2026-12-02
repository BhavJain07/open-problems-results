PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for p in 2,2,2,2 2,2,4 2,3,3 2,6 3,5 4,4; do for k in 3 4 6; do $PY cegar.py 8 $k $p | tail -1 >> n8.log; done; done
