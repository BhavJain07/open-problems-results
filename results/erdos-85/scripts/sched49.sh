#!/bin/bash
# Resumable scheduler for the remaining s=1 cases of n=49 (adapt2.py, 3 workers, checkpointed).
# usage: nohup scripts/sched49.sh queue.txt > logs/sched49.log 2>&1 &
cd $(dirname $0)/..
while read m; do
  [ -z "$m" ] && continue
  D=results/cert49/$m; mkdir -p $D
  if tools/venv/bin/python scripts/audit49.py --case $m | grep -q CERTIFIED; then continue; fi
  tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o /tmp/e85k_$m.cnf 2>/dev/null
  shasum -a 256 /tmp/e85k_$m.cnf | cut -c1-64 > $D/cnf_sha256.txt
  if [ -f $D/remaining_roots.txt ]; then R=$D/remaining_roots.txt; else echo " 0" > $D/root.txt; R=$D/root.txt; fi
  echo "$(date) start $m roots=$R"
  tools/venv/bin/python scripts/adapt2.py /tmp/e85k_$m.cnf $R $D/adapt --workers 3 --tl 300 --depth 6
  rm -f /tmp/e85k_$m.cnf
  tools/venv/bin/python scripts/audit49.py > results/cert49/AUDIT.txt
  echo "$(date) end $m: $(head -1 results/cert49/AUDIT.txt)"
  ls $D/adapt/SAT_* >/dev/null 2>&1 && { echo "SAT FOUND in $m"; touch results/cert49/SAT_FOUND; exit 0; }
done < $1
echo "$(date) QUEUE DONE"
