#!/bin/bash
# usage: runL.sh L timeout  -> out_L.txt (kissat model), word_L.txt
T=results/five-sages/tools
python3 gen.py $1 3 norm > cnf_$1.cnf
( time timeout $2 nice $T/kissat cnf_$1.cnf ) > out_$1.txt 2>&1
grep '^s' out_$1.txt
grep -q '^s SATISFIABLE' out_$1.txt && python3 decode.py $1 out_$1.txt > word_$1.txt && python3 verify.py < word_$1.txt
rm -f cnf_$1.cnf
