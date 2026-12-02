Build: cc -O2 -o X X.c   (each tool is a single C file including core.h / canon.h / setcover.h)
torus.c + torusscan.sh : gamma_r(C_m x C_n) <= gamma(C_m)gamma(C_n)-1 ?  (first centre fixed by transitivity)
gen.c   : r k nmin nmax out   -> edge-maximal connected graphs with gamma_r>=k (exhaustive, canonical dedup),
          writes those with rho_{2r} < gamma_r as "n gamma rho adj_hex..."; stderr = class / maximal counts
pairs.c : r A B [nodelimit]  (simple B&B) ; SYM=1 for unordered pairs of one list
pairs3.c: same with reduction solver setcover.h ; pairs2.c reruns "i j" lines (ABORT lists); KADD=1 sanity mode
sat.c   : r k n samples seed -> sampled edge-maximal graphs (random tree + random saturation)
mu.c    : multiset k-fold r-domination numbers (filter; not used in final claims)
rnd.c   : random sparse pairs
profile2.c : r list [index]  (env M=m, default 2; KPLUS=1 control run with one extra centre)
          profile criterion (paper Thm 3.2): certifies gamma_r(G x H) >= m*gamma_r(G) for ALL connected H
          with gamma_r(H) >= m. Output PROVEN iff full_configs=0. Worklist gfp cross-checked against naive gfp.
ilp_pairs.py : r A B pairs out [timelimit]  exact gamma_r(G x H) with HiGHS (pip install highspy in a venv)
