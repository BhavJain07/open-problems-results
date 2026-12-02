#!/bin/bash
# Portfolio on the full symmetry-broken 5R3E CNF (F.cnf = dlex53.cnf).
# cadical runs stream binary LRAT through a FIFO into cake_lpr (no proof stored on disk).
cd "$(dirname "$0")"
TO=28800
for s in 1 2; do
  rm -f lrat$s.fifo; mkfifo lrat$s.fifo
  (timeout $((TO+600)) ../tools/cake_lpr F.cnf lrat$s.fifo > cake$s.out 2>&1 &)
  (timeout $TO ../tools/cadical -q --seed=$s --lrat --binary=true F.cnf lrat$s.fifo > cadical$s.out 2>&1; echo "exit $? $(date)" >> cadical$s.out) &
done
(timeout $TO ../tools/kissat -q --seed=1 F.cnf > kissat1.out 2>&1; echo "exit $? $(date)" >> kissat1.out) &
(timeout $TO ../tools/kissat -q --unsat --seed=2 F.cnf > kissat2.out 2>&1; echo "exit $? $(date)" >> kissat2.out) &
wait
