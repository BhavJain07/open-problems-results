PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for p in 2,2,4 2,3,3 2,6 3,5 4,4 2,2,2,2; do for k in 3 4; do [ "$p$k" = "2,2,2,23" ] && continue; $PY cegar.py 8 $k $p | grep -v '^it' | tail -1 >> n8.log; done; done
