PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for p in 2,2,2,2 2,2,2,2,2 2,2,2,3 2,2,2,2,2,2 3,3,3,3; do for k in 3 4; do $PY blocks.py $p $k | grep -v '^it' >> blocks.log; done; done
