PY=results/erdos-580/tools/venv/bin/python
cd results/fresh72h-pchp/code
while pgrep -f run8b.sh >/dev/null; do sleep 20; done
for p in 2,2,2,3 2,2,5 2,3,4 2,7 3,6 4,5 3,3,3; do $PY cegar.py 9 3 $p | grep -v '^it' | tail -1 >> n9.log; done
