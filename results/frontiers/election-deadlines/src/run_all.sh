#!/bin/sh
# Reproduce all computations (one process at a time, niced).
#   1. quotation check   2. solver   3. tables   4. Z3 cross-check   5. Lean export + check
set -e
cd "$(dirname "$0")/.."
nice python3 -I src/check_quotes.py > out/quote_check.txt
nice python3 -I src/solve.py > out/solve.txt
nice python3 -I src/report.py > /dev/null
nice .venv/bin/python -I src/z3check.py > out/z3check.txt
nice python3 -I src/export_lean.py > out/export_lean.txt
FORMAL=./formal
OL=$FORMAL/.lake/build/lib/lean/Formal/ElectionDeadlines
mkdir -p "$OL"
cd "$FORMAL"
for m in Calendar Model; do
  nice lake env lean Formal/ElectionDeadlines/$m.lean -o $OL/$m.olean -i $OL/$m.ilean
done
: > /tmp/ed_lean.txt
for f in Formal/ElectionDeadlines/St*.lean; do
  echo "== $f" >> /tmp/ed_lean.txt
  nice lake env lean "$f" >> /tmp/ed_lean.txt 2>&1 || true
done
cp /tmp/ed_lean.txt "$OLDPWD/out/lean_check.txt" 2>/dev/null || cp /tmp/ed_lean.txt ./lean-frontiers/election-deadlines/out/lean_check.txt
echo done
