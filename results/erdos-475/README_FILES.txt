erdos-475 files
  solve.c            main exhaustive verifier (orbit reps under Z_p^*, bitset DFS, strong/Alspach mode -s)
  check_indep.c      independently written re-verifier (own enumeration/job split, own canonical test,
                     own orbit accounting, randomised-greedy + array backtracking search, array validation)
  check_certs.py     Python certificate checker (validity from the definition + orbit coverage = C(p-1,t))
  certs/cert_p29.txt, cert_p31.txt         an explicit valid ordering for EVERY orbit representative,
                                           sizes 21..p-4 (all strong orderings)
  certs/cert_p37_sample_hard.txt           hardest instances (>2000 DFS nodes) + pseudo-random sample
  certs/cert_p41_sample_hard.txt           hardest instances (>3000 DFS nodes) + pseudo-random sample
  logs/                                    run logs (per p, t: reps, orbit sum vs binomial, failures)
  page.html, forum.html                    erdosproblems.com snapshots (2026-11-29)
Build: cc -O3 -march=native -o solve solve.c -lpthread ; same for check_indep.c
Run:   ./solve p tmin tmax threads [certfile] [-s] [-m samplemod] [-h hardthr]
       ./check_indep p tmin tmax threads [-s]
       python3 -I check_certs.py --cover certs/cert_p31.txt
