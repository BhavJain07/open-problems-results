#!/bin/bash
cd "$(dirname "$0")"
TO=27000
rm -f lrat3.fifo; mkfifo lrat3.fifo
(timeout $((TO+600)) ../tools/cake_lpr F.cnf lrat3.fifo > cake3.out 2>&1 &)
(timeout $TO ../tools/cadical -q --seed=3 --lrat --binary=true F.cnf lrat3.fifo > cadical3.out 2>&1; echo "exit $? $(date)" >> cadical3.out) &
(timeout $TO ../tools/kissat -q inv_rev.cnf > kissat_invrev.out 2>&1; echo "exit $? $(date)" >> kissat_invrev.out) &
wait
