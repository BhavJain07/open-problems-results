/* check_indep.c -- independent re-verification for Erdos #475.
 * Written separately from solve.c, with different choices throughout:
 *  - enumeration: recursive generation of t-subsets in "colex" order
 *    restricted to sets containing the element 1 only via a different
 *    argument: we use orbit representative = the set in the orbit whose
 *    sorted element tuple is lexicographically SMALLEST (so it contains 1,
 *    and its second element is as small as possible, ...).  The canonical
 *    test computes the sorted tuple of a^{-1}A for every a in A by an
 *    explicit array sort (counting sort over 1..p-1) and compares tuples.
 *  - orbit accounting: |orbit| = (p-1)/#{c : cA = A}, stabiliser counted
 *    by explicit comparison of arrays; sum over reps must equal C(p-1,t).
 *  - search: randomised greedy with restarts, then plain array-based
 *    backtracking (elements in increasing order) as fallback.
 *  - validation: boolean arrays, from the definition.
 * Usage: check_indep p tmin tmax threads [-s]
 *   -s : require proper partial sums to be nonzero (strong form).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdint.h>

static int p, n, strong = 0, jstride = 1;
static int inv_[128];

typedef struct {
    unsigned long long reps, orbsum, greedy_ok, bt_ok, fails, visited, restarts;
    uint64_t rng;
} acc_t;

static uint64_t rnd(uint64_t *s) { *s += 0x9E3779B97F4A7C15ULL; uint64_t z = *s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; return z ^ (z >> 31); }

static int valid(const int *ord, int t, const int *set) {
    char inset[128] = {0}, used[128] = {0}, seen[128] = {0};
    for (int i = 0; i < t; i++) inset[set[i]] = 1;
    int s = 0;
    for (int i = 0; i < t; i++) {
        int a = ord[i];
        if (a < 1 || a >= p || !inset[a] || used[a]) return 0;
        used[a] = 1;
        s = (s + a) % p;
        if (seen[s]) return 0;
        if (strong && i < t - 1 && s == 0) return 0;
        seen[s] = 1;
    }
    return 1;
}

/* backtracking over arrays */
static long bt_budget;
static int bt(const int *set, int t, char *used, char *seen, int s, int depth, int *ord, int total) {
    if (depth == t) return 1;
    if (--bt_budget < 0) return 0;
    for (int i = 0; i < t; i++) {
        if (used[i]) continue;
        int ns = (s + set[i]) % p;
        if (seen[ns]) continue;
        if (depth < t - 1 && ns == total) continue;
        if (strong && depth < t - 1 && ns == 0) continue;
        used[i] = 1; seen[ns] = 1; ord[depth] = set[i];
        if (bt(set, t, used, seen, ns, depth + 1, ord, total)) return 1;
        used[i] = 0; seen[ns] = 0;
        if (bt_budget < 0) return 0;
    }
    return 0;
}

static int find_order(const int *set, int t, int *ord, acc_t *A) {
    int total = 0; for (int i = 0; i < t; i++) total = (total + set[i]) % p;
    /* randomised greedy: at each step pick a uniformly random admissible
       remaining element (remaining elements kept in a swap-remove array) */
    for (int r = 0; r < 200; r++) { A->restarts++;
        char seen[128] = {0};
        int rem[128], nr = t;
        for (int i = 0; i < t; i++) rem[i] = set[i];
        int s = 0, d;
        for (d = 0; d < t; d++) {
            int cand[128], nc = 0;
            int lastone = (d == t - 1);
            for (int i = 0; i < nr; i++) {
                int ns = s + rem[i]; if (ns >= p) ns -= p;
                if (seen[ns]) continue;
                if (!lastone && (ns == total || (strong && ns == 0))) continue;
                cand[nc++] = i;
            }
            if (!nc) break;
            int i = cand[rnd(&A->rng) % nc];
            int a = rem[i];
            rem[i] = rem[--nr];
            s += a; if (s >= p) s -= p;
            seen[s] = 1; ord[d] = a;
        }
        if (d == t) { A->greedy_ok++; return 1; }
    }
    /* backtracking fallback */
    char used[128] = {0}, seen[128] = {0};
    bt_budget = 2000000000L;
    if (bt(set, t, used, seen, 0, 0, ord, total)) { A->bt_ok++; return 1; }
    return 0;
}

static void sorted_scaled(const int *set, int t, int c, int *out) {
    char mark[128] = {0};
    for (int i = 0; i < t; i++) mark[(set[i] * c) % p] = 1;
    int k = 0; for (int x = 1; x < p; x++) if (mark[x]) out[k++] = x;
}

/* returns orbit size if set (sorted, contains 1) is canonical, else 0.
 * Canonical = lexicographically smallest sorted tuple in the orbit, which
 * equals: membership vector (1 in?, 2 in?, 3 in?, ...) maximal in lex order.
 * For c = a^{-1} (a in A): y in cA  <=>  a*y in A.  Compare y = 1,2,... */
static int canonical(const int *set, int t, const char *in) {
    int stab = 1;
    for (int i = 1; i < t; i++) {
        int a = set[i], cmp = 0;
        for (int y = 1, ay = a; y < p; y++) {
            int u = in[ay], v = in[y];
            if (u != v) { cmp = u ? -1 : 1; break; }  /* image has y, A doesn't => image smaller tuple */
            ay += a; if (ay >= p) ay -= p;
        }
        if (cmp < 0) return 0;
        if (cmp == 0) stab++;
    }
    return n / stab;
}

static int T;
static atomic_int next_job;
static int njobs; static int job_x2[20000], job_x3[20000], job_x4[20000];

static __thread char IN[128];
static void handle(int *set, acc_t *A) {
    A->visited++;
    int osz = canonical(set, T, IN);
    if (!osz) return;
    A->reps++; A->orbsum += osz;
    int ord[128];
    if (!find_order(set, T, ord, A) || !valid(ord, T, set)) {
        A->fails++;
        printf("FAIL p=%d t=%d set:", p, T); for (int i = 0; i < T; i++) printf(" %d", set[i]); printf("\n");
        fflush(stdout);
    }
}

/* recursive: fill positions pos..LIM-1 with increasing elements in (prev, HI) */
static int HI;
static void recl(int *set, int pos, int prev, int lim, acc_t *A) {
    if (pos == lim) { handle(set, A); return; }
    int need = lim - pos;
    for (int x = prev + 1; x <= HI - 1 - (need - 1); x++) { set[pos] = x; IN[x] = 1; recl(set, pos + 1, x, lim, A); IN[x] = 0; }
}
static acc_t G; static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static int jobmask[1 << 12];
static void *work(void *arg) {
    acc_t A; memset(&A, 0, sizeof A); A.rng = (uint64_t)(uintptr_t)arg * 7919 + 17;
    int set[128];
    for (;;) {
        int j = atomic_fetch_add(&next_job, 1);
        if (j >= njobs) break;
        memset(IN, 0, sizeof IN);
        int m = jobmask[j], pc = __builtin_popcount(m);
        int low = T - 1 - pc;              /* elements to choose from 2..HI-1 */
        if (low < 0 || low > HI - 2) continue;
        set[0] = 1; IN[1] = 1;
        int k = 1 + low;
        for (int b = 0; HI + b < p; b++) if ((m >> b) & 1) { set[k++] = HI + b; IN[HI + b] = 1; }
        recl(set, 1, 1, 1 + low, &A);
    }
    pthread_mutex_lock(&mu);
    G.reps += A.reps; G.orbsum += A.orbsum; G.greedy_ok += A.greedy_ok; G.bt_ok += A.bt_ok; G.fails += A.fails; G.visited += A.visited; G.restarts += A.restarts;
    pthread_mutex_unlock(&mu);
    return NULL;
}

static unsigned long long C(int a, int b) { if (b < 0 || b > a) return 0; unsigned long long r = 1; for (int i = 1; i <= b; i++) r = r * (a - b + i) / i; return r; }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    p = atoi(argv[1]); int t0 = atoi(argv[2]), t1 = atoi(argv[3]), th = atoi(argv[4]);
    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i], "-s")) strong = 1;
        if (!strcmp(argv[i], "-j") && i + 1 < argc) jstride = atoi(argv[++i]);  /* sample: only jobs with index % jstride == 0 */
    }
    n = p - 1;
    for (int a = 1; a < p; a++) for (int b = 1; b < p; b++) if (a * b % p == 1) inv_[a] = b;
    for (T = t0; T <= t1; T++) {
        memset(&G, 0, sizeof G);
        njobs = 0;
        HI = p - 10; if (HI < 2) HI = 2;   /* top elements HI..p-1 fixed per job */
        for (int m = 0; m < (1 << (p - HI)); m++) if (m % jstride == 0) jobmask[njobs++] = m;
        atomic_store(&next_job, 0);
        pthread_t ts[16];
        for (int i = 0; i < th; i++) pthread_create(&ts[i], NULL, work, (void *)(uintptr_t)(i + 1 + T * 100));
        for (int i = 0; i < th; i++) pthread_join(ts[i], NULL);
        unsigned long long b = C(n, T);
        printf("CHECK jstride=%d p=%d t=%d strong=%d visited=%llu(expect %llu) reps=%llu orbsum=%llu binom=%llu %s greedy=%llu bt=%llu fails=%llu restarts=%llu\n",
               jstride, p, T, strong, G.visited, C(n - 1, T - 1), G.reps, G.orbsum, b,
               (G.orbsum == b && G.visited == C(n - 1, T - 1)) ? "OK" : "MISMATCH", G.greedy_ok, G.bt_ok, G.fails, G.restarts);
        fflush(stdout);
    }
    return 0;
}
