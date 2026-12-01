/* solve.c -- exhaustive verification of Graham's rearrangement conjecture
 * (Erdos #475) for one prime p and a range of set sizes t.
 *
 * For every A subset of Z_p\{0}, |A| = t, up to the multiplicative action of
 * Z_p^* (A -> cA, which preserves validity), find an ordering a_1..a_t with
 * all partial sums a_1+..+a_k (1<=k<=t) pairwise distinct ("valid ordering").
 * Each found ordering is re-validated by an independent routine before being
 * counted.  Orbit accounting: sum over representatives of the orbit size
 * (p-1)/|Stab(A)| must equal C(p-1,t); this is checked and reported.
 *
 * Optionally (-s) also requires the strong (Alspach) property: proper partial
 * sums nonzero, i.e. 0 is excluded from the partial sums s_1..s_{t-1}.
 *
 * Canonical representative: encode A as the 64-bit key K(A) with bit (63-x)
 * set for x in A (so element 1 is the most significant).  A is canonical iff
 * K(A) >= K(cA) for all c.  Any maximiser contains 1, so we enumerate only
 * sets containing 1 and compare against c = a^{-1}, a in A (other c give sets
 * without 1, hence smaller keys).
 *
 * Work split: the t-1 elements from {2..p-1} are enumerated as combinations;
 * tasks = choice of the two smallest of them (dynamic queue, pthreads).
 *
 * Output (stdout): per t, #reps, orbit sum, binomial, max DFS nodes, failures.
 * Hard instances (nodes > threshold) and a pseudo-random sample of
 * representatives are written with their orderings to the certificate file.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <stdatomic.h>
#include <time.h>

typedef uint64_t u64;
static int P, N;            /* N = p-1 */
static u64 FULL;            /* bits 0..p-1 */
static int INV[64];
static int MUL[64][64];
static int STRONG = 0;
static long long NODE_LIMIT = 2000000;
static long long HARD_THR = 2000;
static int SAMPLE_MOD = 0;  /* write every rep whose hash%SAMPLE_MOD==0 */
static FILE *CERT;
static pthread_mutex_t certmu = PTHREAD_MUTEX_INITIALIZER;

static inline u64 rotp(u64 m, int s) { /* multiply-by-x^s mod (x^p - 1) */
    if (s == 0) return m;
    return ((m << s) | (m >> (P - s))) & FULL;
}

/* ---------- search ---------- */
typedef struct { int ord[64]; long long nodes; long long limit; u64 rng; int t; int S; } srch;

static inline u64 xs(u64 *s) { u64 x = *s; x ^= x << 13; x ^= x >> 7; x ^= x << 17; return *s = x; }

/* R: remaining elements (bit a = element a); s: current partial sum; U: used sums */
static int dfs(srch *st, u64 R, int s, u64 U, int depth) {
    if (R == 0) return 1;
    if (++st->nodes > st->limit) return 0;
    u64 cand = rotp(R, s) & ~U;            /* bit v: v = s + a, a in R */
    int last = (__builtin_popcountll(R) == 1);
    if (!last) cand &= ~(1ULL << st->S);   /* final sum S is reserved for the end */
    if (STRONG && !last) cand &= ~1ULL;    /* proper partial sums nonzero */
    if (!cand) return 0;
    /* iterate candidates starting from a random rotation */
    int r = (int)(xs(&st->rng) % P);
    u64 c1 = cand >> r, c2 = cand & ((1ULL << r) - 1);
    for (int pass = 0; pass < 2; pass++) {
        u64 c = pass ? c2 : c1;
        int off = pass ? 0 : r;
        while (c) {
            int v = __builtin_ctzll(c) + off; c &= c - 1;
            int a = v - s; if (a < 0) a += P;
            st->ord[depth] = a;
            if (dfs(st, R & ~(1ULL << a), v, U | (1ULL << v), depth + 1)) return 1;
            if (st->nodes > st->limit) return 0;
        }
    }
    return 0;
}

/* independent plain validity check of an ordering of the set with mask Amask */
static int validate(const int *ord, int t, u64 Amask) {
    u64 seen = 0, used = 0; int s = 0;
    for (int i = 0; i < t; i++) {
        int a = ord[i];
        if (a <= 0 || a >= P) return 0;
        if (!((Amask >> a) & 1)) return 0;
        if ((used >> a) & 1) return 0;
        used |= 1ULL << a;
        s = (s + a) % P;
        if ((seen >> s) & 1) return 0;
        if (STRONG && i < t - 1 && s == 0) return 0;
        seen |= 1ULL << s;
    }
    return used == Amask;
}

/* ---------- stats ---------- */
typedef struct { long long reps, orbsum, fails, maxnodes, totnodes, hard; } stats;

static u64 binom(int n, int k) { if (k < 0 || k > n) return 0; u64 r = 1; for (int i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; }

static int T;     /* current size */
static int combo_n;  /* number of elements in {2..p-1} = p-2 */
static atomic_int next_task;
static int ntasks; static int task_a[1<<16], task_b[1<<16]; static int LB;
static stats gstats; static pthread_mutex_t statmu = PTHREAD_MUTEX_INITIALIZER;

static inline u64 key_of(u64 Amask) { /* bit 63-x for x in A */
    return __builtin_bitreverse64(Amask);
}
static u64 SC[64][8][256];  /* SC[c][j][byte] = image under x->cx of bits 8j..8j+7 */
static inline u64 scale(u64 Amask, int c) {
    const u64 (*t)[256] = SC[c];
    return t[0][Amask & 255] | t[1][(Amask >> 8) & 255] | t[2][(Amask >> 16) & 255] |
           t[3][(Amask >> 24) & 255] | t[4][(Amask >> 32) & 255] | t[5][(Amask >> 40) & 255] |
           t[6][(Amask >> 48) & 255] | t[7][(Amask >> 56) & 255];
}
static u64 scale_slow(u64 Amask, int c) {
    u64 r = 0, m = Amask;
    while (m) { int x = __builtin_ctzll(m); m &= m - 1; r |= 1ULL << MUL[c][x]; }
    return r;
}

static void process(u64 A, stats *ls, srch *st) {
    /* canonical test */
    u64 kA = key_of(A);
    int stab = 1;
    u64 m = A & ~2ULL;
    while (m) {
        int a = __builtin_ctzll(m); m &= m - 1;
        u64 B = scale(A, INV[a]);
        u64 kB = key_of(B);
        if (kB > kA) return;
        if (kB == kA) stab++;
    }
    /* stabiliser: c with cA = A; such c maps 1 to some a in A, c = a.  Counted above
       as those a (a != 1) with a^{-1}A = A  <=>  aA = A (group), plus c = 1. */
    ls->reps++;
    ls->orbsum += N / stab;
    int S = 0; for (u64 q = A; q; q &= q - 1) S += __builtin_ctzll(q);
    S %= P;
    st->S = S; st->t = T; st->nodes = 0;
    st->rng = A * 0x9E3779B97F4A7C15ULL + 12345; if (!st->rng) st->rng = 1;
    long long total = 0; int ok = 0;
    for (int attempt = 0; attempt < 64 && !ok; attempt++) {
        st->nodes = 0;
        st->limit = (attempt < 63) ? (1000LL << (attempt < 20 ? attempt : 20)) : NODE_LIMIT * 100;
        if (st->limit > NODE_LIMIT && attempt < 63) st->limit = NODE_LIMIT;
        ok = dfs(st, A, 0, 0, 0);
        total += st->nodes;
    }
    ls->totnodes += total;
    if (total > ls->maxnodes) ls->maxnodes = total;
    int writeit = 0;
    if (!ok || !validate(st->ord, T, A)) {
        ls->fails++;
        pthread_mutex_lock(&certmu);
        fprintf(CERT, "FAIL p=%d t=%d mask=%llx\n", P, T, (unsigned long long)A);
        fflush(CERT);
        pthread_mutex_unlock(&certmu);
        return;
    }
    if (total > HARD_THR) { ls->hard++; writeit = 1; }
    if (SAMPLE_MOD && ((A * 0xD6E8FEB86659FD93ULL) >> 40) % SAMPLE_MOD == 0) writeit = 1;
    if (writeit) {
        pthread_mutex_lock(&certmu);
        fprintf(CERT, "%d %d %lld", P, T, total);
        for (int i = 0; i < T; i++) fprintf(CERT, " %d", st->ord[i]);
        fprintf(CERT, "\n");
        pthread_mutex_unlock(&certmu);
    }
}

/* enumerate k-combinations of elements from list el[lo..n-1] added to base */
static void enum_rest(u64 base, int start, int k, stats *ls, srch *st) {
    /* elements are start..P-1 ; choose k of them; iterative with gosper on index space */
    int n = P - start;
    if (k == 0) { process(base, ls, st); return; }
    if (k > n) return;
    u64 c = (1ULL << k) - 1, lim = 1ULL << n;
    while (c < lim) {
        process(base | (c << start), ls, st);
        u64 u = c & -c, v = c + u;
        c = v + (((v ^ c) / u) >> 2);
    }
}

static void *worker(void *arg) {
    (void)arg;
    stats ls = {0};
    srch *st = calloc(1, sizeof(srch));
    for (;;) {
        int id = atomic_fetch_add(&next_task, 1);
        if (id >= ntasks) break;
        /* task: membership pattern task_a[id] of elements 2..LB+1 */
        u64 pat = (u64)task_a[id];
        u64 base = 2ULL | (pat << 2);
        int k = T - 1 - __builtin_popcountll(pat);
        if (k < 0) continue;
        enum_rest(base, LB + 2, k, &ls, st);
    }
    free(st);
    st = NULL;
    pthread_mutex_lock(&statmu);
    gstats.reps += ls.reps; gstats.orbsum += ls.orbsum; gstats.fails += ls.fails;
    gstats.totnodes += ls.totnodes; gstats.hard += ls.hard;
    if (ls.maxnodes > gstats.maxnodes) gstats.maxnodes = ls.maxnodes;
    pthread_mutex_unlock(&statmu);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: solve p tmin tmax threads [certfile] [-s] [-m samplemod] [-h hardthr]\n"); return 1; }
    P = atoi(argv[1]); int tmin = atoi(argv[2]), tmax = atoi(argv[3]), nth = atoi(argv[4]);
    const char *cf = (argc > 5 && argv[5][0] != '-') ? argv[5] : "/dev/null";
    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i], "-s")) STRONG = 1;
        if (!strcmp(argv[i], "-m") && i + 1 < argc) SAMPLE_MOD = atoi(argv[++i]);
        if (!strcmp(argv[i], "-h") && i + 1 < argc) HARD_THR = atoll(argv[++i]);
    }
    if (P < 3 || P > 61) { fprintf(stderr, "p out of range\n"); return 1; }
    N = P - 1; FULL = (P == 64) ? ~0ULL : ((1ULL << P) - 1);
    for (int a = 0; a < P; a++) for (int b = 0; b < P; b++) MUL[a][b] = (a * b) % P;
    for (int a = 1; a < P; a++) for (int b = 1; b < P; b++) if (MUL[a][b] == 1) INV[a] = b;
    for (int c = 1; c < P; c++) for (int j = 0; j < 8; j++) for (int b = 0; b < 256; b++) {
        u64 m = ((u64)b << (8 * j)) & (FULL & ~1ULL);
        SC[c][j][b] = scale_slow(m, c);
    }
    CERT = fopen(cf, "a"); if (!CERT) { perror("cert"); return 1; }
    printf("# p=%d t=%d..%d threads=%d strong=%d\n", P, tmin, tmax, nth, STRONG); fflush(stdout);
    for (T = tmin; T <= tmax; T++) {
        time_t t0 = time(NULL);
        memset(&gstats, 0, sizeof gstats);
        ntasks = 0;
        LB = P - 2 < 14 ? P - 2 : 14;   /* elements 2..LB+1 fixed per task */
        { /* order tasks by decreasing work C(P-LB-2, k) */
            int rest = P - LB - 2;
            for (int k = 0; k <= rest; k++) {
                /* emit patterns with popcount T-1-k ... sorted later */
            }
            static long long w[1<<16];
            for (int m = 0; m < (1 << LB); m++) {
                int k = T - 1 - __builtin_popcount(m);
                if (k < 0 || k > rest) continue;
                task_a[ntasks] = m; w[ntasks] = (long long)binom(rest, k); ntasks++;
            }
            /* simple sort by weight desc (counting through distinct weights) */
            for (int i = 1; i < ntasks; i++) { int ta = task_a[i]; long long tw = w[i]; int j = i - 1;
                while (j >= 0 && w[j] < tw) { w[j+1] = w[j]; task_a[j+1] = task_a[j]; j--; }
                w[j+1] = tw; task_a[j+1] = ta; }
        }
        atomic_store(&next_task, 0);
        pthread_t th[16];
        for (int i = 0; i < nth; i++) pthread_create(&th[i], NULL, worker, NULL);
        for (int i = 0; i < nth; i++) pthread_join(th[i], NULL);
        u64 bn = binom(N, T);
        printf("p=%d t=%d reps=%lld orbsum=%lld binom=%llu %s fails=%lld maxnodes=%lld avgnodes=%.1f hard=%lld secs=%ld\n",
               P, T, gstats.reps, gstats.orbsum, (unsigned long long)bn,
               ((u64)gstats.orbsum == bn) ? "ORBIT_OK" : "ORBIT_MISMATCH",
               gstats.fails, gstats.maxnodes, gstats.reps ? (double)gstats.totnodes / gstats.reps : 0.0,
               gstats.hard, (long)(time(NULL) - t0));
        fflush(stdout);
    }
    fclose(CERT);
    return 0;
}
