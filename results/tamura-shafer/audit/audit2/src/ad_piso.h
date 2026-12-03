/* ad_piso.h -- AUDIT2 own exact isomorphism decider for magmas on {1..Q} (Q <= 255), written for this audit.
 * Colours are 64-bit values computed as deterministic functions of isomorphism-invariant content
 * (hash of colour + sorted multisets), so equal-labelled-content gives equal colours in both magmas:
 *   - differing colour multisets  => NOT isomorphic (sound: hashing can only merge, never split);
 *   - individualisation-refinement search; any leaf map is verified entry by entry => ISOMORPHIC.
 *   - search is complete (no pruning except colour-multiset mismatch, which is a valid necessary condition).
 * Result: 1 iso, 0 non-iso, -1 undecided (node limit). */
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
static int PQ;                              /* number of elements */
typedef uint8_t mag_t[256][256];
static inline uint64_t hmix(uint64_t z) { z += 0x9e3779b97f4a7c15ULL; z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static int cmpu64(const void *a, const void *b) { uint64_t x = *(const uint64_t*)a, y = *(const uint64_t*)b; return (x > y) - (x < y); }
static int ndistinct(const uint64_t *c) { uint64_t t[256]; memcpy(t, c + 1, 8*PQ); qsort(t, PQ, 8, cmpu64); int d = 0; for (int i = 0; i < PQ; i++) if (!i || t[i] != t[i-1]) d++; return d; }
/* one refinement round (with factorisation multisets if fac) */
static void round1(mag_t P, const uint64_t *c, uint64_t *nc, int fac) {
    static uint64_t fl[256][256*256 / 64 + 512]; static int fn[256];
    static uint64_t *fbuf; static int fcap;
    if (fac) { if (!fbuf) { fbuf = malloc(sizeof(uint64_t) * 256 * 256); fcap = 1; } (void)fl;
        /* bucket factorisations by product */
        static int cnt[256], off[257];
        memset(cnt, 0, sizeof cnt); for (int Y = 1; Y <= PQ; Y++) for (int Z = 1; Z <= PQ; Z++) cnt[P[Y][Z]]++;
        off[0] = 0; for (int v = 0; v < 256; v++) off[v+1] = off[v] + cnt[v]; memset(fn, 0, sizeof fn);
        for (int Y = 1; Y <= PQ; Y++) for (int Z = 1; Z <= PQ; Z++) { int v = P[Y][Z]; fbuf[off[v] + fn[v]++] = hmix(c[Y] * 0x2545F4914F6CDD1DULL ^ hmix(c[Z] + 0x1234567ULL)); }
        for (int X = 1; X <= PQ; X++) { qsort(fbuf + off[X], fn[X], 8, cmpu64); uint64_t h = 0x51ed2701ULL + fn[X]; for (int i = 0; i < fn[X]; i++) h = hmix(h ^ fbuf[off[X] + i]); fl[X][0] = h; }
    }
    for (int X = 1; X <= PQ; X++) {
        uint64_t t[256]; for (int Y = 1; Y <= PQ; Y++) t[Y-1] = hmix(c[Y] ^ hmix(c[P[X][Y]] * 3 + 1) * 5 ^ hmix(c[P[Y][X]] * 7 + 2) * 11);
        qsort(t, PQ, 8, cmpu64); uint64_t h = hmix(c[X] ^ 0xabcdef12345ULL); for (int i = 0; i < PQ; i++) h = hmix(h ^ t[i]);
        if (fac) h = hmix(h ^ fl[X][0]);
        nc[X] = h;
    }
}
/* refine both magmas in lockstep until both stable; returns 0 if colour multisets ever differ */
static int msets_equal(const uint64_t *a, const uint64_t *b) { uint64_t x[256], y[256]; memcpy(x, a + 1, 8*PQ); memcpy(y, b + 1, 8*PQ); qsort(x, PQ, 8, cmpu64); qsort(y, PQ, 8, cmpu64); return !memcmp(x, y, 8*PQ); }
static int refine2(mag_t A, mag_t B, uint64_t *ca, uint64_t *cb, int fac) {
    if (!msets_equal(ca, cb)) return 0;
    int da = ndistinct(ca);
    for (int it = 0; it < 300; it++) {
        uint64_t na[256], nb[256]; round1(A, ca, na, fac); round1(B, cb, nb, fac);
        memcpy(ca + 1, na + 1, 8*PQ); memcpy(cb + 1, nb + 1, 8*PQ);
        if (!msets_equal(ca, cb)) return 0;
        int d = ndistinct(ca); if (d == da) return 1; da = d;
    }
    return 1;
}
/* canonical target cell: smallest size > 1, ties by smallest colour value */
static int pick_cell(const uint64_t *c, uint64_t *colour) {
    uint64_t t[256]; memcpy(t, c + 1, 8*PQ); qsort(t, PQ, 8, cmpu64);
    int best = 0; uint64_t bc = 0;
    for (int i = 0; i < PQ; ) { int j = i; while (j < PQ && t[j] == t[i]) j++; int s = j - i; if (s > 1 && (!best || s < best)) { best = s; bc = t[i]; } i = j; }
    *colour = bc; return best;
}
static long PNODES, PLIMIT = 200000; static int SFAC = 1;
static int verify_map(mag_t A, mag_t B, const int *map) { for (int X = 1; X <= PQ; X++) for (int Y = 1; Y <= PQ; Y++) if (map[A[X][Y]] != B[map[X]][map[Y]]) return 0; return 1; }
static int psearch(mag_t A, mag_t B, const uint64_t *ca0, const uint64_t *cb0, int depth) {
    if (++PNODES > PLIMIT) return -1;
    uint64_t col; int s = pick_cell(ca0, &col);
    if (!s) { int map[256] = {0}; for (int X = 1; X <= PQ; X++) for (int Y = 1; Y <= PQ; Y++) if (cb0[Y] == ca0[X]) { map[X] = Y; break; } return verify_map(A, B, map); }
    int x = 0; for (int X = 1; X <= PQ; X++) if (ca0[X] == col) { x = X; break; }
    int undecided = 0;
    for (int Y = 1; Y <= PQ; Y++) if (cb0[Y] == col) {
        uint64_t ca[256], cb[256]; memcpy(ca, ca0, sizeof ca); memcpy(cb, cb0, sizeof cb);
        uint64_t mark = hmix(0xfeedULL + depth * 0x100000001ULL + col);
        ca[x] = mark; cb[Y] = mark;
        if (!refine2(A, B, ca, cb, SFAC)) continue;
        int r = psearch(A, B, ca, cb, depth + 1); if (r == 1) return 1; if (r < 0) undecided = 1;
        if (PNODES > PLIMIT) return -1;
    }
    return undecided ? -1 : 0;
}
/* individualised-refinement fingerprint multiset on the canonical target cell (invariant) */
static int iwl_equal(mag_t A, mag_t B, const uint64_t *ca, const uint64_t *cb) {
    uint64_t col; int s = pick_cell(ca, &col); if (!s) return 1;
    uint64_t fa[256], fb[256]; int na = 0, nb = 0;
    for (int side = 0; side < 2; side++) { uint8_t (*P)[256] = side ? B : A; const uint64_t *c = side ? cb : ca;
        for (int X = 1; X <= PQ; X++) if (c[X] == col) {
            uint64_t d[256], e[256]; memcpy(d, c, sizeof d); d[X] = hmix(0xbeefULL ^ col);
            /* refine alone (fingerprint = colour multiset hash after stabilising) */
            int dd = ndistinct(d);
            for (int it = 0; it < 300; it++) { round1(P, d, e, 0); memcpy(d + 1, e + 1, 8*PQ); int k = ndistinct(d); if (k == dd) break; dd = k; }
            uint64_t t[256]; memcpy(t, d + 1, 8*PQ); qsort(t, PQ, 8, cmpu64); uint64_t h = 77; for (int i = 0; i < PQ; i++) h = hmix(h ^ t[i]);
            if (side) fb[nb++] = h; else fa[na++] = h; } }
    if (na != nb) return 0; qsort(fa, na, 8, cmpu64); qsort(fb, nb, 8, cmpu64); return !memcmp(fa, fb, 8*na);
}
/* reason: 1 = WL, 2 = IWL, 3 = search exhausted, 4 = iso found */
static int PREASON;
static int decide(mag_t A, mag_t B) {
    uint64_t ca[256] = {0}, cb[256] = {0};
    PNODES = 0;
    if (!refine2(A, B, ca, cb, 1)) { PREASON = 1; return 0; }
    if (!iwl_equal(A, B, ca, cb)) { PREASON = 2; return 0; }
    int r = psearch(A, B, ca, cb, 0); PREASON = r == 1 ? 4 : 3; return r;
}
/* P(S) by definition: elements are bitmasks 1..2^n-1 */
static void powerset_mag(int n, const uint8_t t[8][8], mag_t P) {
    PQ = (1 << n) - 1;
    for (int X = 1; X <= PQ; X++) for (int Y = 1; Y <= PQ; Y++) { int r = 0; for (int x = 0; x < n; x++) if (X >> x & 1) for (int y = 0; y < n; y++) if (Y >> y & 1) r |= 1 << t[x][y]; P[X][Y] = (uint8_t)r; }
}
