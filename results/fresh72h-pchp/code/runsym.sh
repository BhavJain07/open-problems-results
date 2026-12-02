PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
for a in "8 2 4" "9 2 4" "10 2 4" "11 2 3" "12 2 3" "6 2 5" "8 2 5"; do $PY symm.py $a 2>>sym.err | grep -v '^it' >> sym.log; done
