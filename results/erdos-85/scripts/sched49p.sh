#!/bin/bash
# Parallel-safe version of sched49.sh: several instances can share the case list.
# Each case is claimed with an atomic mkdir lock; a claimed case is skipped by other instances.
# usage: nohup scripts/sched49p.sh queue.txt WORKERS NAME > logs/sched49_NAME.log 2>&1 &
cd $(dirname $0)/..
W=${2:-3}; NAME=${3:-a}
while read m; do
  [ -z "$m" ] && continue
  [ -f results/cert49/SAT_FOUND ] && { echo "$(date) SAT_FOUND elsewhere, stopping"; exit 0; }
  D=results/cert49/$m; mkdir -p $D
  mkdir $D/.lock 2>/dev/null || continue
  echo "$NAME $$" > $D/.lock/owner
  if tools/venv/bin/python scripts/audit49.py --case $m | grep -q CERTIFIED; then rm -rf $D/.lock; continue; fi
  tools/venv/bin/python scripts/gen49.py --mvec $m --sym -o /tmp/e85k_$m.cnf 2>/dev/null
  shasum -a 256 /tmp/e85k_$m.cnf | cut -c1-64 > $D/cnf_sha256.txt
  if [ -f $D/remaining_roots.txt ]; then R=$D/remaining_roots.txt; else echo " 0" > $D/root.txt; R=$D/root.txt; fi
  echo "$(date) start $m roots=$R workers=$W"
  tools/venv/bin/python scripts/adapt2.py /tmp/e85k_$m.cnf $R $D/adapt --workers $W --tl 300 --depth 6
  rm -f /tmp/e85k_$m.cnf
  tools/venv/bin/python scripts/audit49.py > results/cert49/AUDIT.$NAME.tmp && mv results/cert49/AUDIT.$NAME.tmp results/cert49/AUDIT.txt
  echo "$(date) end $m: $(head -1 results/cert49/AUDIT.txt)"
  rm -rf $D/.lock
  ls $D/adapt/SAT_* >/dev/null 2>&1 && { echo "SAT FOUND in $m"; touch results/cert49/SAT_FOUND; exit 0; }
done < $1
echo "$(date) QUEUE DONE ($NAME)"
