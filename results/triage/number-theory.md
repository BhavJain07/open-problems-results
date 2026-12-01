# Triage: number-theory batch (300 open candidates tagged "number theory")

Method: read all 300 statements (formal-conjectures docstrings, forum/proof-claim counts from candidates_raw.json), shortlisted ~40, fetched erdosproblems.com pages (WebFetch got 403, plain curl worked) for ~25 and forum threads for 5 (273, 1142, 938, 1055, 1073). Forum comments were only skimmed for those 5; everything else is page-text only. **Honest summary: this batch is thin. Most remaining NT problems are either deep (sieve/prime-gap/irrationality) or have already had the cheap computation done. Expect partial results (new data, bounds), not clean resolutions.**

Caveat on risk: several problems were "solved" by internal OpenAI model in Sept 2026 (371, 431, 952, 970 bound, 689 etc.), so heavy AI attention exists; treat anything with a one-line clean statement as possibly being worked on.

## Ranked shortlist

### 1. #1055 (Erdős–Selfridge prime classes; p_r)
- Statement: prime p is class 1 if p+1 is {2,3}-smooth, class r if all prime factors of p+1 have class < r with one of class r-1. Infinitely many primes per class? How does p_r^(1/r) behave? Known p_r = 2,13,37,73,1021 (A005113).
- Why attackable: 0 comments, 0 proof claims. Pure constructive search; the next terms p_6, p_7, ... (and the p-1 variant the page mentions) look unrecorded; growth data decides Erdős vs Selfridge heuristics.
- Approach: build class-r primes bottom-up: p = (product of primes of classes <= r-1, with one of class r-1) - 1 and test primality; use Lean/certificate = Pocklington/ECPP-verified primes plus explicit factorisation of p+1. Also tabulate the number of class-r primes below 10^k.
- Status check: open, last edit none recent, Likes 0; "Currently working on: Saasom, AbdulazizHGA" (two users claiming it, 0 comments) -> some collision risk. A005113 in OEIS may have more terms than the page says (check before starting).
- Risk already solved/active: low-medium (solved no; active mild).

### 2. #1073 (composite u with u | n!+1; is A(x) <= x^{o(1)}?)
- Statement: A(x) = #{composite u<x : n!+1 ≡ 0 mod u for some n}. Sequence 25,121,169,437,... (A256519).
- Why attackable: 0 comments, 0 claims, no one working. Elementary structure: any prime p|u has p>n, so n < smallest prime factor <= sqrt(u); so A(x) <= sum over n<sqrt(x) of #{divisors of n!+1 below x with all prime factors > n}. A power-saving upper bound (e.g. A(x) << x^{1/2} or better) may be elementary; full x^{o(1)} is probably hard.
- Approach: (a) compute all such u up to ~10^12 by factoring n!+1 for n up to 10^6 / modular scan; extend A256519 and fit growth; (b) prove explicit upper bound via the above; (c) Lean-check bound.
- Status check: open, last edit Oct 2025, quiet.
- Risk: low of being solved; moderate that the "o(1)" itself is a real obstacle (so partial result only).

### 3. #385 / #430 (equivalent; least-prime-factor of composites)
- Statement (385): F(n)=max{m+p(m): m<n composite}, p=least prime factor. Is F(n)>n for all large n? (430 is equivalent per Adenwalla.) I.e. exists composite m<n with all prime factors > n-m.
- Why attackable: tiny statement, 0-2 forum posts, no claims. My own quick scan to n=2*10^8 (C sieve): failures (F(n)<=n) are rare and the LAST failure is n=267680 (100 failures total above n>4). Erdős–Graham only quote Selfridge "calculations". So we can state: no failure in (267680, 2*10^8] and push to 10^12 with a segmented sieve. An unconditional proof for all large n seems sieve-hard (needs k=n-m small with n-k free of prime factors <=k, composite), but a density-zero statement, or proof under a quantified assumption, might be reachable.
- Approach: segmented-sieve certificate to 10^11-10^12 with witness m per n (checker re-verifies witnesses); try to prove "for all n >= N0" via explicit constructions m = p*a with a=floor(n/p) p-rough, count via sieve/Brun-Titchmarsh style; if stuck, report as empirical + conditional.
- Status check: 385 page not fetched in detail; 430 page: open, 0 comments. 
- Risk: low solved/active; high difficulty for the full claim. Good as "verified-to-X + conditional" project.

### 4. #389 (n(n+1)...(n+k-1) | (n+k)...(n+2k-1))
- Statement: for every n>=1 is there k with that divisibility? Mehta computed minimal k for n<=18 (A375071); e.g. n=4 -> k=207.
- Why attackable: pure computation; extend table to n<=40-60 using prime-by-prime valuation criteria (ratio is C(n+2k-1,k)-type product) and smart search over k (p-adic constraints, CRT-like); each new n is a certified existence statement; a general existence proof is the dream but open.
- Approach: valuation test v_p(LHS)<=v_p(RHS) for p<=2k+n via Legendre/Kummer in O(pi) per k; Lean: `native_decide`/`decide` witness per n, as in the formal file's mehta_four.
- Status check: open; 11 comments, Likes 7, Open to collaboration: Rafikzeraoulia2025, SharkyKesa, Etalides741; "Currently working on: SharkyKesa". Active -> collision risk.
- Risk: medium-high of duplicated effort; low of being "solved".

### 5. #1072 / #1074 (Pillai primes, f(p)=p-1, EHS numbers density)
- 1072: f(p)=least n with n!+1≡0 mod p. Infinitely many p with f(p)=p-1? f(p)/p->0 on density-1 set? 1074: density of EHS numbers m (exists prime p≢1 mod m with p | m!+1).
- Why attackable: clean, few comments (1072: 1, 1074: 5). Computation of f(p) for all p<10^8 (just cumulative factorial mod p in O(p) each: ~10^15 too much; do p<10^6-10^7) gives distribution data that is not (apparently) published; proves nothing but supports/refutes the o(x/log x) belief. A real theorem may come from structure: f(p)=p-1 iff p-1 is the unique... (p-1)!≡-1 by Wilson, so f(p)=p-1 means no earlier n works.
- Approach: data + heuristic (Poisson model: f(p) ~ geometric with mean p) + maybe prove the density of EHS numbers has an upper/lower bound with an elementary argument (m! + 1 has a prime factor p<... ).
- Status check: not fetched (pages 1072/1074 not individually inspected); 1074 has 5 comments.
- Risk: medium; likely data-only outcome.

### 6. #273 (covering system with moduli p-1, p>=5)
- Statement: does a covering system with distinct moduli of form p-1 (p>=5 prime) exist? Selfridge: yes if p=3 allowed (divisors of 360).
- Why attackable: finite search / SAT; counting bound gives lcm >= 55440 trivially. Forum comment (R. Zeraoulia et al.) already did exact search: no modulus-2-free covering for lcm' <= 15120, i.e. whole system lcm > 30240. Extending via better pruning/SAT/ILP to larger lcm (e.g. 10^5-10^6) is a concrete improvement; a covering found would settle it (Erdős believed? unknown).
- Status check: open, 4 comments, 1 proof claim (a computation post, not a resolution), 0 working.
- Risk: medium (someone is on it, and a search is "just" bigger compute); odd that no one has found a cover, so negative bound result is the likely outcome.

### 7. #938 (three consecutive powerful numbers in AP)
- Statement: finitely many n_k,n_{k+1},n_{k+2} in AP? 
- Status: a forum comment already extended the search to 10^16 (31 progressions, all in one class "A_1"), found scaling families tN,tN+td,tN+2td (N=284156493508800, d=82564). Woett "open to collaboration", SkyYang "working on", and an upcoming paper (Table 1) exists.
- Why still on list: structural claim (infinitely many via scaling by powerful t? needs consecutiveness) could be decided by an elementary argument; but active -> LOW priority.
- Risk: high active.

### 8. #1142 (n-2^k prime for all 2^k<n; only 4,7,15,21,45,75,105)
- Status: already checked up to 2^128 by forum user (and OEIS comment suggests up to 2^120). Nothing cheap left unless a theoretical bound improves Vaughan 1973. Dropped to rank 8 as "computation done"; not recommended.

### 9. #1052 (finitely many unitary perfect numbers? $10 prize)
- Five known: 6,60,90,87360,146361946186458562560000. 0 comments; a user marked "looks difficult". Search for 6th via sigma*(n)=prod(1+p^e)=2n with 2-adic structure is classical (Wall); a new example would be big news but unlikely on a laptop. Include only as lottery ticket; finiteness is deep.

### 10. #313 (primary pseudoperfect numbers: sum 1/p = 1-1/m)
- Known: 2,6,42,1806,47058,2214502422,52495396602, and one ~10^31 number (A054377). 3 comments. Search for the next term is a known hard Egyptian-fraction search; infinite is deep. Lottery ticket.

### 11. #1204 (admissible sequences: A(k)~k log k? and greedy admissible a_k)
- 1 comment, page notes (1/2+o(1))k log k <= A(k) <= (1+o(1))k log k; Erdős also asks about the greedy admissible sequence growth. Compute A(k) exactly for k up to ~1000 (Engelsma tables exist for k<=342, A008407/A135311) and greedy sequence; theory is Polymath-level at best. Data/lemma level only.

### 12. #1109 (largest A in [1,N] with A+A squarefree) 
- Bounds log N (loglog N)... << f(N) << N^{11/15+o(1)} (Konyagin). OEIS A392164/5 are recent (someone already computed small N). Exact f(N) for N up to ~200 via clique/SAT could give sharper lower-bound constructions; theory gap is huge. Data only.

## Interesting but too deep (do not attempt)
- #5, #218, #233, #234, #238, #853, #852, #1137, #1139: prime-gap distribution problems (Cramér-level).
- #3-type irrationality: #68 (sum 1/(n!-1)), #249, #251, #252, #247: transcendence/irrationality, no handle.
- #1003 phi(n)=phi(n+1) infinitely often; #828 phi(n) | n+a; #479 2^n≡k mod n; #1065 p=2^k q+1; #17 cluster primes (Tao: looks difficult); #1057 Carmichael counts.
- #849 Singmaster (no t>=5 example known; deep, though a computational search of Pascal's triangle is classic).
- #406 (powers of 2 in base 3 digits 0/1): Saye computed all 2^n up to n<5.9e21 contain every ternary digit; nothing cheap left.
- #396, #386, #388, #931, #935: products of consecutive integers / Erdős–Selfridge-type; heavy forum activity (#396: 35 posts) or deep.
- #11, #9, #10, #32, #33, #28, #40, #66: additive basis (Erdős–Turán type), deep.
- #1135 Collatz, #1210/#950/#1184: analytic.
- Already solved/AI-claimed in this batch (skip): #371, #431, #952, #970 (O(k^2) by OpenAI), #689, #306, #341, #1106, #985.

## Notes for the pipeline
- erdosproblems.com blocks WebFetch (403) but `curl` returns pages; the pages here show only the editorial remarks and the comment count, and forum comments are at /forum/thread/<n>. A proper status check must read the forum thread, not just the page.
- Suggested attempt order: 1055, 1073, 385/430 (one agent), 389 (if first check shows no recent bound), 273.
