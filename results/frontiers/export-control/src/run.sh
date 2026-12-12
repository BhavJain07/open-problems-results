#!/bin/sh
# run.sh TAG : compare + triage for work/TAG_XX.jsonl
nice -n 15 python3 -I src/compare.py "$PWD/src" "work/$1_%s.jsonl" "work/cand_$1.jsonl"
python3 -I src/triage.py "work/cand_$1.jsonl" "work/triage_$1.tsv"
