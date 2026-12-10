// dsa2: simulated annealing over a shift-add dictionary + exact substring-window Horner DP.
//
// Dictionary D (values < 2^127, sorted, D[0] = 1). Every element v > 1 has a recipe
// v = (a << k) + b with a, b in D (b may be 0), a, b < v; cost k*wS + (b ? wM : 0).
// Horner pass over the exponent n, MSB first: start at a top value n >> i that is in D,
// then repeatedly h <- (h << (j-i)) + w where w = bits [i, j) of n, w == 0 (pure doublings)
// or w in D. The DP over i is exact for a given D. Total cost = Horner cost + recipe cost
// of all elements actually used (transitively).
//
// usage: dsa2 <hex n> <wS> <wM> <maxbits> <iters> <seed> <T0> <T1> [maxD]
// output: BEST <cost> S <s> M <m>, then an acc program (addchain syntax) on stdout.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef unsigned __int128 u128;
#define MAXBITS 1024
#define MAXD 160
#define INF 1000000000

static int nb[MAXBITS];
static int nbits, wS, wM, maxbits = 64, maxD = 64;

typedef struct { u128 v; int a, k, b; int cost; } El;   // b = -1 means no addend

static int bitlen(u128 x) { int l = 0; while (x) { l++; x >>= 1; } return l; }
static int ctz128(u128 x) { int c = 0; if (!x) return 128; while (!(x & 1)) { c++; x >>= 1; } return c; }

static int find(const El *D, int n, u128 v) {
    int lo = 0, hi = n - 1;
    while (lo <= hi) { int m = (lo + hi) >> 1; if (D[m].v == v) return m; if (D[m].v < v) lo = m + 1; else hi = m - 1; }
    return -1;
}

// cheapest single-op recipe for D[idx] using smaller elements; returns 0 if none
static int recipe(El *D, int n, int idx) {
    u128 w = D[idx].v;
    if (w == 1) { D[idx].a = -1; D[idx].k = 0; D[idx].b = -1; D[idx].cost = 0; return 1; }
    int best = INF, ba = -1, bk = 0, bb = -1;
    for (int bi = -1; bi < idx; bi++) {
        u128 b = bi < 0 ? 0 : D[bi].v;
        u128 r = w - b;
        int t = ctz128(r);
        u128 a = r;
        for (int k = 0; k <= t; k++, a >>= 1) {
            if (bi < 0 && k == 0) continue;
            if (a >= w) continue;
            int ai = find(D, idx, a);
            if (ai < 0) continue;
            int c = k * wS + (bi >= 0 ? wM : 0);
            if (c < best) { best = c; ba = ai; bk = k; bb = bi; }
        }
    }
    if (best >= INF) return 0;
    D[idx].a = ba; D[idx].k = bk; D[idx].b = bb; D[idx].cost = best;
    return 1;
}

static int rerecipe(El *D, int n) { for (int i = 0; i < n; i++) if (!recipe(D, n, i)) return 0; return 1; }

// ---------- Horner DP ----------
static int bestc[MAXBITS + 1], choice[MAXBITS + 1], chw[MAXBITS + 1];
static int Wmax;

static u128 window(int i, int j) { u128 w = 0; for (int t = j - 1; t >= i; t--) w = (w << 1) | nb[t]; return w; }

static int horner(const El *D, int n) {
    int L = bitlen(D[n - 1].v);
    Wmax = L;
    for (int i = 0; i <= nbits; i++) { bestc[i] = INF; choice[i] = -2; }
    // top start values
    for (int i = nbits - 1; i >= 0; i--) {
        if (nbits - i > L) break;
        u128 t = window(i, nbits);
        int k = find(D, n, t);
        if (k >= 0) { bestc[i] = 0; choice[i] = -1; chw[i] = k; }
    }
    for (int i = nbits - 1; i >= 0; i--) {
        if (i + 1 <= nbits - 1 && bestc[i + 1] < INF && nb[i] == 0) {
            int c = bestc[i + 1] + wS;
            if (c < bestc[i]) { bestc[i] = c; choice[i] = i + 1; chw[i] = -1; }
        }
        u128 w = 0;
        for (int j = i + 1; j <= nbits - 1 && j - i <= Wmax; j++) {
            w |= (u128)nb[j - 1] << (j - 1 - i);
            if (bestc[j] >= INF || w == 0) continue;
            if (!nb[i]) continue;              // windows end in a 1 bit (even windows are never better)
            int k = find(D, n, w);
            if (k < 0) continue;
            int c = bestc[j] + (j - i) * wS + wM;
            if (c < bestc[i]) { bestc[i] = c; choice[i] = j; chw[i] = k; }
        }
    }
    return bestc[0];
}

static int used[MAXD];
static void markuse(const El *D, int k) {
    if (k < 0 || used[k]) return;
    used[k] = 1; markuse(D, D[k].a); markuse(D, D[k].b);
}
static int total(const El *D, int n) {
    int h = horner(D, n);
    if (h >= INF) return INF;
    memset(used, 0, sizeof(int) * n);
    int i = 0;
    while (choice[i] != -1) { if (chw[i] >= 0) markuse(D, chw[i]); i = choice[i]; }
    markuse(D, chw[i]);
    int c = h;
    for (int k = 0; k < n; k++) if (used[k]) c += D[k].cost;
    return c;
}

static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static double ur(void) { return (xr() >> 11) * (1.0 / 9007199254740992.0); }

static int insert(El *D, int n, u128 v) {
    if (n >= maxD || v < 2 || bitlen(v) > maxbits || find(D, n, v) >= 0) return n;
    int i = n;
    while (i > 0 && D[i - 1].v > v) { D[i] = D[i - 1]; i--; }
    D[i].v = v; D[i].cost = 0;
    return n + 1;
}
static int remove_at(El *D, int n, int k) { for (int i = k; i < n - 1; i++) D[i] = D[i + 1]; return n - 1; }

// insert v, adding helper elements (depth-limited) so that it has a recipe
static int insert_derivable(El *D, int n, u128 v, int depth) {
    if (v < 2 || bitlen(v) > maxbits) return n;
    if (find(D, n, v) >= 0) return n;
    int n2 = insert(D, n, v);
    if (n2 == n) return n;
    int idx = find(D, n2, v);
    if (recipe(D, n2, idx)) return n2;
    n2 = remove_at(D, n2, idx);
    if (depth <= 0) return n;
    // pick helper: v = (a << k) + b with b random in D (or 0), a new
    for (int tries = 0; tries < 8; tries++) {
        u128 b;
        int r = xr() % 4;
        if (r == 0) b = 0; else { int bi = xr() % n2; b = D[bi].v; }
        if (b >= v) continue;
        u128 rr = v - b; int t = ctz128(rr);
        int k = (b == 0) ? (t > 0 ? 1 + (int)(xr() % t) : 0) : (t ? (int)(xr() % (t + 1)) : 0);
        if (b == 0 && k == 0) continue;
        u128 a = rr >> k;
        if (a < 1 || a >= v) continue;
        int n3 = insert_derivable(D, n2, a, depth - 1);
        if (find(D, n3, a) < 0 && a != 1) { n2 = n3; continue; }
        n2 = n3;
        int n4 = insert(D, n2, v);
        int id = find(D, n4, v);
        if (id >= 0 && recipe(D, n4, id)) return n4;
        if (id >= 0) n2 = remove_at(D, n4, id);
    }
    return n2;
}

static void emit(const El *D, int n) {
    total(D, n);
    char name[MAXD][16];
    for (int k = 0; k < n; k++) { if (k == 0) strcpy(name[k], "1"); else sprintf(name[k], "d%d", k); }
    for (int k = 1; k < n; k++) {
        if (!used[k]) continue;
        const El *e = &D[k];
        if (e->b < 0) {
            if (e->k == 1) printf("%s = 2*%s\n", name[k], name[e->a]);
            else printf("%s = %s << %d\n", name[k], name[e->a], e->k);
        } else if (e->k == 0) printf("%s = %s + %s\n", name[k], name[e->a], name[e->b]);
        else printf("%s = %s << %d + %s\n", name[k], name[e->a], e->k, name[e->b]);
    }
    // Horner path
    int path[MAXBITS + 1], np = 0, i = 0;
    while (choice[i] != -1) { path[np++] = i; i = choice[i]; }
    // i is top start
    char cur[32]; strcpy(cur, name[chw[i]]);
    int h = 0, zero = 0;
    for (int q = np - 1; q >= 0; q--) {
        int s = path[q];
        int j = choice[s];
        if (chw[s] < 0) { zero += j - s; continue; }
        printf("h%d = %s << %d + %s\n", h, cur, (j - s) + zero, name[chw[s]]);
        zero = 0; sprintf(cur, "h%d", h); h++;
    }
    if (zero) printf("return %s << %d\n", cur, zero);
    else printf("return %s\n", cur);
}

static void counts(const El *D, int n, int *S, int *M) {
    int wS0 = wS, wM0 = wM;
    (void)wS0; (void)wM0;
    *S = *M = 0;
    total(D, n);
    for (int k = 1; k < n; k++) if (used[k]) { *S += D[k].k; if (D[k].b >= 0) (*M)++; }
    int i = 0;
    while (choice[i] != -1) { int j = choice[i]; *S += j - i; if (chw[i] >= 0) (*M)++; i = j; }
}

int main(int argc, char **argv) {
    if (argc < 9) { fprintf(stderr, "usage: dsa2 hex wS wM maxbits iters seed T0 T1 [maxD] [init-file]\n"); return 1; }
    const char *hx = argv[1]; if (hx[0] == '0' && hx[1] == 'x') hx += 2;
    int len = strlen(hx);
    memset(nb, 0, sizeof nb);
    for (int i = 0; i < len; i++) {
        char ch = hx[len - 1 - i]; int d = (ch >= 'a') ? ch - 'a' + 10 : (ch >= 'A') ? ch - 'A' + 10 : ch - '0';
        for (int b = 0; b < 4; b++) nb[4 * i + b] = (d >> b) & 1;
    }
    nbits = 4 * len; while (nbits > 0 && !nb[nbits - 1]) nbits--;
    wS = atoi(argv[2]); wM = atoi(argv[3]); maxbits = atoi(argv[4]); if (maxbits > 127) maxbits = 127;
    long iters = atol(argv[5]);
    rng ^= strtoull(argv[6], 0, 10) * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) xr();
    double T0 = atof(argv[7]), T1 = atof(argv[8]);
    if (argc > 9) maxD = atoi(argv[9]); if (maxD > MAXD) maxD = MAXD;

    static El A[MAXD], B[MAXD], BEST[MAXD];
    int nA = 0;
    A[0].v = 1; nA = 1;
    if (argc > 10) {   // init values, one decimal/hex per line (0x prefix)
        FILE *f = fopen(argv[10], "r"); char buf[256];
        while (f && fgets(buf, sizeof buf, f)) {
            u128 v = 0; char *p = buf;
            if (p[0] == '0' && p[1] == 'x') { p += 2; for (; *p && *p != '\n'; p++) { int d = (*p >= 'a') ? *p - 'a' + 10 : *p - '0'; v = v * 16 + d; } }
            else for (; *p >= '0' && *p <= '9'; p++) v = v * 10 + (*p - '0');
            nA = insert_derivable(A, nA, v, 6);
        }
        if (f) fclose(f);
    } else {
        nA = insert(A, nA, 2); for (u128 v = 3; v < 32; v += 2) nA = insert(A, nA, v);
    }
    if (!rerecipe(A, nA)) { fprintf(stderr, "init not derivable\n"); return 1; }
    int cur = total(A, nA), best = cur, nBest = nA;
    memcpy(BEST, A, sizeof(El) * nA);
    fprintf(stderr, "init %d |D|=%d\n", cur, nA);
    clock_t t0 = clock();
    for (long it = 0; it < iters; it++) {
        double fr = (double)it / iters;
        double T = T0 * pow(T1 / T0, fr);
        memcpy(B, A, sizeof(El) * nA); int nB = nA;
        int nm = 1 + (ur() < 0.3) + (ur() < 0.1);
        for (int m = 0; m < nm; m++) {
            double u = ur();
            if (u < 0.30) {            // add a window of n
                int w = 2 + xr() % (maxbits - 1);
                int i = xr() % nbits;
                if (i + w > nbits) w = nbits - i;
                while (w > 1 && !nb[i]) { i++; w--; }
                u128 v = window(i, i + w);
                nB = insert_derivable(B, nB, v, 3);
            } else if (u < 0.45) {     // concatenation / shift-add of two elements
                El *a = &B[xr() % nB], *b = &B[xr() % nB];
                int k = (ur() < 0.5) ? bitlen(b->v) : (int)(xr() % 12);
                if (bitlen(a->v) + k <= maxbits) nB = insert(B, nB, (a->v << k) + (ur() < 0.15 ? 0 : b->v));
            } else if (u < 0.85) {     // remove
                if (nB > 1) nB = remove_at(B, nB, 1 + xr() % (nB - 1));
            } else {                   // replace: remove then add window
                if (nB > 1) nB = remove_at(B, nB, 1 + xr() % (nB - 1));
                int w = 2 + xr() % 16;
                int i = xr() % nbits;
                if (i + w > nbits) w = nbits - i;
                while (w > 1 && !nb[i]) { i++; w--; }
                nB = insert_derivable(B, nB, window(i, i + w), 3);
            }
        }
        if (!rerecipe(B, nB)) continue;
        int c = total(B, nB);
        if (c >= INF) continue;
        if (c <= cur || ur() < exp((cur - c) / T)) {
            // prune unused elements occasionally to keep D small
            if (nB > maxD - 8) {
                int keep[MAXD]; memcpy(keep, used, sizeof(int) * nB);
                int n2 = 0; El C[MAXD];
                for (int k = 0; k < nB; k++) if (keep[k] || k == 0) C[n2++] = B[k];
                if (rerecipe(C, n2) && total(C, n2) == c) { memcpy(B, C, sizeof(El) * n2); nB = n2; }
            }
            memcpy(A, B, sizeof(El) * nB); nA = nB; cur = c;
            if (c < best) {
                best = c; memcpy(BEST, A, sizeof(El) * nA); nBest = nA;
                fprintf(stderr, "it %ld best %d |D|=%d %.1fs\n", it, best, nBest, (double)(clock() - t0) / CLOCKS_PER_SEC);
            }
        }
    }
    int S, M; counts(BEST, nBest, &S, &M);
    printf("BEST %d S %d M %d\n", best, S, M);
    emit(BEST, nBest);
    return 0;
}
