cd results/erdos-902/audit
while [ ! -f logs/summaryB.txt ]; do sleep 30; done
s=$(date +%s); ./dfs_s4_fix '../groups/Z3x(Z7sdZ3).tbl' 4 0 > 'logs/dfs_Z3x(Z7sdZ3).log'; echo "Z3x(Z7sdZ3) fix=0 $(tail -1 'logs/dfs_Z3x(Z7sdZ3).log') secs=$(( $(date +%s)-s ))" >> logs/summary.txt
