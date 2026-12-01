cd results/erdos-902/audit
for g in Z47 Z49 Z7xZ7 Z51 Z53 Z55 Z11sdZ5 Z57 Z19sdZ3 Z59 Z61 Z63 Z3xZ21 Z7sdZ9 'Z3x(Z7sdZ3)' Z65; do
  s=$(date +%s); ./dfs_s4 "../groups/$g.tbl" 4 > "logs/dfs_$g.log"; echo "$g $(tail -1 logs/dfs_$g.log) secs=$(( $(date +%s)-s ))" >> logs/summary.txt
done
