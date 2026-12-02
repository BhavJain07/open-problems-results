PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for a in "2,2,2,2,2 3" "3,3,3,3 3" "2,2,2,2,2 4" "2,2,2,2,2,2 3"; do $PY blocks.py $a | grep -v '^it' >> blocks.log; done
