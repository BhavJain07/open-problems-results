// dpsa: simulated annealing over the dictionary (prefix addition sequence) of a
// two-level addition chain, with an exact dynamic program for the Horner pass.
//
// Chain shape: prefix set S (contains 1, every v>1 in S equals a+b with a,b in S),
// then a Horner pass  m_0 = n,  m_i = v_i + 2^{s_i} m_{i+1}, ..., m_k in S,
// where v_i in S. Pure doublings m = 2 m' are also allowed.
// cost = sum over prefix ops (wS if v/2 in S else wM) + sum over Horner (wM + s*wS) (+ wS per pure doubling).
//
// The DP over states (pos, c) with m = floor(n / 2^pos) - c is exact for a given S.
//
// usage: dpsa <hex n> <wS> <wM> <maxV> <iters> <seed> <T0> [partial] [init list comma sep]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define MAXW 32
static uint64_t NW[MAXW + 2];
static int nbits;
static int wS, wM;
static int PARTIAL = 0;

static uint64_t low64(int pos) {
    int w = pos >> 6, b = pos & 63;
    if (w > MAXW) return 0;
    uint64_t x = NW[w] >> b;
    if (b) x |= NW[w + 1] << (64 - b);
    return x;
}

// ---------------- set S ----------------
#define MAXS 256
static uint64_t S[MAXS];
static int nS;

static int inS(uint64_t v, const uint64_t *A, int n) {
    int lo = 0, hi = n - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        if (A[mid] == v) return 1;
        if (A[mid] < v) lo = mid + 1; else hi = mid - 1;
    }
    return 0;
}

static int derivable(uint64_t v, const uint64_t *A, int n, uint64_t skip) {
    // is v = a + b, a,b in A\{skip}, a,b < v
    for (int i = 0; i < n && A[i] < v; i++) {
        uint64_t a = A[i];
        if (a == skip) continue;
        uint64_t b = v - a;
        if (b < a) break;
        if (b != skip && inS(b, A, n)) return 1;
    }
    return 0;
}

static int prefix_cost(const uint64_t *A, int n) {
    int c = 0;
    for (int i = 1; i < n; i++) {
        if ((A[i] & 1) == 0 && inS(A[i] >> 1, A, n)) c += (wS < wM ? wS : wM);
        else c += wM;
    }
    return c;
}

// ---------------- DP memo ----------------
#define HBITS 22
#define HSIZE (1u << HBITS)
typedef struct { uint64_t c; uint32_t gen; int16_t pos; int32_t cost; int16_t vi; int8_t s; } Ent;
static Ent *H;
static uint32_t GEN = 1;
static long nstates;
#define INF 1000000000

static Ent *hget(int pos, uint64_t c) {
    uint64_t k = (c * 0x9E3779B97F4A7C15ULL) ^ ((uint64_t)pos * 0xC2B2AE3D27D4EB4FULL);
    uint32_t h = (uint32_t)(k >> (64 - HBITS));
    for (;;) {
        Ent *e = &H[h];
        if (e->gen != GEN) { e->gen = GEN; e->pos = pos; e->c = c; e->cost = -1; return e; }
        if (e->pos == pos && e->c == c) return e;
        h = (h + 1) & (HSIZE - 1);
    }
}

static const uint64_t *V; static int nV;
static int overflow;

static int f(int pos, uint64_t c) {
    Ent *e = hget(pos, c);
    if (e->cost >= 0) return e->cost;
    if (++nstates > (long)(HSIZE * 0.7)) { overflow = 1; e->cost = INF; return INF; }
    int exact = (nbits - pos) <= 63;
    uint64_t L = low64(pos);
    uint64_t m = 0;
    if (exact) {
        if (c >= L) { e->cost = INF; return INF; }
        m = L - c;
        if (inS(m, V, nV)) { e->cost = 0; e->vi = -1; e->s = 0; return 0; }
    }
    e->cost = INF - 1;  // in-progress guard
    int best = INF, bvi = -2, bs = 0;
    // pure doubling
    if (((L - c) & 1) == 0) {
        uint64_t b = L & 1;
        int r = f(pos + 1, (c - b) >> 1);
        if (r < INF && r + wS < best) { best = r + wS; bvi = -3; bs = 1; }
    }
    for (int i = 0; i < nV; i++) {
        uint64_t v = V[i];
        if (exact && v >= m) break;
        uint64_t t = L - c - v;
        int smax = t ? __builtin_ctzll(t) : 63;
        if (smax > 63) smax = 63;
        if (smax == 0) continue;
        int smin = smax - PARTIAL; if (smin < 1) smin = 1;
        for (int s = smax; s >= smin; s--) {
            if (exact && ((m - v) >> s) == 0) continue;
            uint64_t r = s >= 64 ? L : (L & ((1ULL << s) - 1));
            uint64_t c2 = (c + v - r) >> s;
            int sub = f(pos + s, c2);
            if (sub >= INF) continue;
            int tot = sub + wM + s * wS;
            if (tot < best) { best = tot; bvi = i; bs = s; }
        }
    }
    e = hget(pos, c);
    e->cost = best; e->vi = bvi; e->s = bs;
    return best;
}

static int evalS(const uint64_t *A, int n) {
    GEN++; nstates = 0; overflow = 0;
    if (GEN == 0) { memset(H, 0, sizeof(Ent) * HSIZE); GEN = 1; }
    V = A; nV = n;
    int d = f(0, 0);
    if (overflow) return INF;
    return d + prefix_cost(A, n);
}

static void print_solution(const uint64_t *A, int n) {
    evalS(A, n);
    printf("PREFIX");
    for (int i = 0; i < n; i++) printf(" %llu", (unsigned long long)A[i]);
    printf("\nHORNER");
    int pos = 0; uint64_t c = 0;
    for (;;) {
        Ent *e = hget(pos, c);
        if (e->vi == -1) {
            uint64_t m = low64(pos) - c;
            printf(" T%llu\n", (unsigned long long)m);
            break;
        }
        if (e->vi == -3) {
            printf(" D");
            uint64_t b = low64(pos) & 1;
            c = (c - b) >> 1; pos += 1;
            continue;
        }
        uint64_t v = V[e->vi]; int s = e->s;
        printf(" %llu:%d", (unsigned long long)v, s);
        uint64_t L = low64(pos);
        uint64_t r = L & ((1ULL << s) - 1);
        c = (c + v - r) >> s; pos += s;
    }
    fflush(stdout);
}

static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static int insert_sorted(uint64_t *A, int n, uint64_t v) {
    int i = n;
    while (i > 0 && A[i - 1] > v) { A[i] = A[i - 1]; i--; }
    A[i] = v; return n + 1;
}
static int remove_at(uint64_t *A, int n, int k) {
    for (int i = k; i < n - 1; i++) A[i] = A[i + 1];
    return n - 1;
}
static int valid_without(const uint64_t *A, int n, uint64_t x) {
    for (int i = 0; i < n; i++) if (A[i] > x && !derivable(A[i], A, n, x)) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage\n"); return 1; }
    // parse hex
    const char *hx = argv[1]; if (hx[0] == '0' && hx[1] == 'x') hx += 2;
    int len = strlen(hx);
    memset(NW, 0, sizeof NW);
    for (int i = 0; i < len; i++) {
        char ch = hx[len - 1 - i]; int d = (ch >= 'a') ? ch - 'a' + 10 : (ch >= 'A') ? ch - 'A' + 10 : ch - '0';
        NW[(4 * i) >> 6] |= (uint64_t)d << ((4 * i) & 63);
    }
    nbits = 0;
    for (int i = MAXW - 1; i >= 0; i--) if (NW[i]) { nbits = 64 * i + 64 - __builtin_clzll(NW[i]); break; }
    wS = atoi(argv[2]); wM = atoi(argv[3]);
    uint64_t maxV = strtoull(argv[4], 0, 10);
    long iters = atol(argv[5]);
    rng ^= strtoull(argv[6], 0, 10) * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 10; i++) xr();
    double T0 = atof(argv[7]);
    if (argc > 8) PARTIAL = atoi(argv[8]);
    H = calloc(HSIZE, sizeof(Ent));

    uint64_t A[MAXS], B[MAXS], BEST[MAXS]; int nA = 0, nB, nBest;
    if (argc > 9) {
        char *s = strdup(argv[9]); char *tok = strtok(s, ",");
        while (tok) { nA = insert_sorted(A, nA, strtoull(tok, 0, 10)); tok = strtok(0, ","); }
    } else {
        nA = 0; nA = insert_sorted(A, nA, 1); nA = insert_sorted(A, nA, 2);
        for (uint64_t v = 3; v < 32; v += 2) nA = insert_sorted(A, nA, v);
    }
    int cur = evalS(A, nA), best = cur;
    memcpy(BEST, A, sizeof(uint64_t) * nA); nBest = nA;
    fprintf(stderr, "init %d\n", cur);
    clock_t t0 = clock();
    for (long it = 0; it < iters; it++) {
        double T = T0 * (1.0 - (double)it / iters) + 1e-9;
        memcpy(B, A, sizeof(uint64_t) * nA); nB = nA;
        int nm = 1 + (ur() < 0.3) + (ur() < 0.1);
        int ok = 1;
        for (int k = 0; k < nm && ok; k++) {
            double u = ur();
            if (u < 0.45 && nB < MAXS - 1) {
                // add a+b
                for (int tries = 0; tries < 50; tries++) {
                    uint64_t a = B[xr() % nB], b = B[xr() % nB];
                    uint64_t v = a + b;
                    if (v > maxV || inS(v, B, nB)) continue;
                    nB = insert_sorted(B, nB, v); break;
                }
            } else if (u < 0.85) {
                if (nB <= 1) { ok = 0; break; }
                int kk = 1 + xr() % (nB - 1);
                if (!valid_without(B, nB, B[kk])) { ok = 0; break; }
                nB = remove_at(B, nB, kk);
            } else {
                // replace: remove a leaf then add
                if (nB <= 2) { ok = 0; break; }
                int kk = 1 + xr() % (nB - 1);
                if (!valid_without(B, nB, B[kk])) { ok = 0; break; }
                nB = remove_at(B, nB, kk);
                for (int tries = 0; tries < 50; tries++) {
                    uint64_t a = B[xr() % nB], b = B[xr() % nB];
                    uint64_t v = a + b;
                    if (v > maxV || inS(v, B, nB)) continue;
                    nB = insert_sorted(B, nB, v); break;
                }
            }
        }
        if (!ok) continue;
        int c = evalS(B, nB);
        if (c >= INF) continue;
        if (c <= cur || ur() < exp((cur - c) / T)) {
            memcpy(A, B, sizeof(uint64_t) * nB); nA = nB; cur = c;
            if (c < best) {
                best = c; memcpy(BEST, A, sizeof(uint64_t) * nA); nBest = nA;
                fprintf(stderr, "it %ld best %d (|S|=%d) %.1fs\n", it, best, nBest, (double)(clock() - t0) / CLOCKS_PER_SEC);
            }
        }
    }
    printf("BEST %d\n", best);
    print_solution(BEST, nBest);
    return 0;
}
