#!/bin/sh
# End-to-end positive controls for both order-8 pipelines (TS_CTL=1: no S-level merging, so planted
# S-isomorphic pairs must be found isomorphic at the P-level).
cd "$(dirname "$0")/.."
L=$(( $(wc -l < ctl/diag_index.txt) - 1 ))
./a8_inv ctl/data8 ctl/diag_index.txt 0 $L ctl/a8.bin > logs/ctl_a8_inv.log 2>/dev/null
TS_CTL=1 ./a8_exact ctl/data8 ctl/diag_index.txt ctl/a8_groups.txt ctl/a8.bin > logs/ctl_a8_exact.log 2>&1
./b8_inv ctl/data8 ctl/diag_index.txt 0 $L ctl/b8.bin > logs/ctl_b8_inv.log 2>/dev/null
TS_CTL=1 ./b8_exact ctl/data8 ctl/diag_index.txt ctl/b8.bin > logs/ctl_b8_exact.log 2>&1
grep "^ISOMORPHIC" logs/ctl_a8_exact.log | sed -E 's/.*: ([0-9]+:[0-9]) ([0-9]+:[0-9]) .*/\1 \2/' | sort > ctl/found_A.txt
grep "^ISOMORPHIC" logs/ctl_b8_exact.log | sed -E 's/.*T: ([0-9]+:[0-9]) ([0-9]+:[0-9]) .*/\1 \2/' | sort > ctl/found_B.txt
cut -d' ' -f1,2 ctl/expected_pairs.txt | sort > ctl/expected_sorted.txt
{ echo "expected $(wc -l < ctl/expected_sorted.txt) foundA $(wc -l < ctl/found_A.txt) foundB $(wc -l < ctl/found_B.txt)"
  cmp -s ctl/found_A.txt ctl/expected_sorted.txt && echo "A: EXACT MATCH" || echo "A: MISMATCH"
  cmp -s ctl/found_B.txt ctl/expected_sorted.txt && echo "B: EXACT MATCH" || echo "B: MISMATCH"; } > logs/ctl_summary.log
