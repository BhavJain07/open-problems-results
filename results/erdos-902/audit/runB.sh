cd results/erdos-902/audit
s=$(date +%s); ./dfs_s4_fix ../groups/Z67.tbl 4 1 > logs/dfs_Z67.log; echo "Z67 $(tail -1 logs/dfs_Z67.log) secs=$(( $(date +%s)-s ))" >> logs/summaryB.txt
