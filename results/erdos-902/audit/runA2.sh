cd results/erdos-902/audit
run(){ g="$1"; fix="$2"; s=$(date +%s); ./dfs_s4_fix "../groups/$g.tbl" 4 $fix > "logs/dfs_$g.log"; echo "$g fix=$fix $(tail -1 "logs/dfs_$g.log") secs=$(( $(date +%s)-s ))" >> logs/summary.txt; }
for g in Z59 Z61 Z63 Z3xZ21 Z65; do run $g 1; done
run Z7sdZ9 0
