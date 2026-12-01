#!/bin/bash
# Independent re-check of every sweep log with check_killers (all 2^m orientations).
cd "$(dirname "$0")/.."
for g in Z47 Z49 Z7xZ7 Z51 Z53 Z55 Z11sdZ5 Z57 Z19sdZ3 Z59 Z61 Z63 Z3xZ21 Z7sdZ9 'Z3x(Z7sdZ3)' Z65; do
  grep KILLER "logs/sweep_$g.log" > "certs/killers_$g.txt"
  /usr/bin/time -p ./src/check_killers "groups/$g.tbl" "certs/killers_$g.txt" 0 0 1 > "logs/check_$g.log" 2>&1
  echo "$g: $(head -1 logs/check_$g.log) | $(grep -E 'OK|NOT|BAD' logs/check_$g.log)"
done
