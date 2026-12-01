#!/bin/bash
# Soundness test of the PRUNE hook (tools/geng_prune/geng_a1) on n = 11, 27..30 edges.
cd "$(dirname "$0")/.."
[ -s /tmp/tpc_plain11.g6 ] || ./tools/geng -c -d1 -D6 -q 11 27:30 | ./tools/complg -q | ./tools/kcol g6 4 2>> logs/validate_prune.log | ./tools/complg -q > /tmp/tpc_plain11.g6
./tools/geng_prune/geng_a1 -c -d1 -D6 -q 11 27:30 > /tmp/tpc_pruned11.g6 2>> logs/validate_prune.log
./tools/venv/bin/python scripts/validate_prune.py /tmp/tpc_plain11.g6 /tmp/tpc_pruned11.g6 > results/validate_prune.json 2>> logs/validate_prune.log
echo DONE >> logs/validate_prune.log
