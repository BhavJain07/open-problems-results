/*
 * checkproof: independent checker for tilebb_cert refutation traces.
 *
 * Claim checked: N boxes l x w (rotation allowed) do NOT fit in an L x W pallet.
 * Equivalently the L x W grid cannot be partitioned into boxes plus at most B = LW - N l w
 * unit waste cells.
 *
 * Proof object: a DFS trace over "profile" states (row y covered exactly on [0, prof[y])).
 * At every state the branching cell is (x0, y0) = (min prof, LOWEST row attaining it); the item
 * covering that cell in any completion has its lower-left corner there, so the only options
 * are box (l along x), box (w along x), or a waste cell.  A state is refuted when
 *   3 (PRUNE): one of the following lower bounds on remaining waste exceeds budget B - waste
 *     - rows: row y has R = L - prof[y] contiguous empty cells, waste >= R - K_L(R)
 *     - columns: each maximal vertical run r of empty cells in a column, waste >= r - K_W(r)
 *     - characters: f(x,y) = zeta^x eta^y summing to 0 over every box placement; then
 *       |S_f(pallet) - sum_{waste cells so far} f| <= remaining waste
 *   4 (MEMO): an identical state (or its mirror image y -> W-1-y) was refuted earlier in the
 *     trace with waste <= current waste
 *   5 (CLOSE): every applicable child was entered (0,1,2) and refuted.
 * The trace is valid iff the root state is refuted and the stream then ends.
 * Characters are evaluated from scratch in long double (no drift) with a 1e-6 safety margin.
 *
 * usage: checkproof L W l w N < trace
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define MAXD 1024
static int L, W, l, w, N; static long B;
static int prof[MAXD], KL[MAXD], KW[MAXD];
static int wx[4096], wy[4096], nw = 0;

static void fail(const char *m, long long ev) { printf("INVALID %s at event %lld\n", m, ev); exit(1); }

static void knap(int D, int *K) {
    for (int r = 0; r <= D; r++) {
        int best = 0;
        for (int a = 0; a * l <= r; a++) for (int b = 0; a * l + b * w <= r; b++)
            if (a * l + b * w > best) best = a * l + b * w;
        K[r] = best;
    }
}

/* characters as exponent pairs (p,q) of the M-th root of unity, M = lcm(l,w) */
static int M, nch = 0, chp[8192], chq[8192];
static long double *cs, *sn, SPre[8192], SPim[8192];
static int gcd(int a, int b) { return b ? gcd(b, a % b) : a; }
static void build_chars(void) {
    M = l / gcd(l, w) * w;
    cs = malloc(sizeof(long double) * M); sn = malloc(sizeof(long double) * M);
    const long double PI = 3.141592653589793238462643383279502884L;
    for (int k = 0; k < M; k++) { cs[k] = cosl(2 * PI * k / M); sn[k] = sinl(2 * PI * k / M); }
    int ex[4096], ne = 0;
    for (int p = 0; p < M; p++) if ((long)p * l % M == 0 || (long)p * w % M == 0) ex[ne++] = p;
    for (int a = 0; a < ne; a++) for (int b = 0; b < ne; b++) {
        int p = ex[a], q = ex[b];
        /* sum over an a x b box at (x,y) = zeta^x eta^y (sum_{i<a} zeta^i)(sum_{j<b} eta^j) */
        int zA = (p != 0 && (long)p * l % M == 0) || (q != 0 && (long)q * w % M == 0); /* l along x */
        int zB = (p != 0 && (long)p * w % M == 0) || (q != 0 && (long)q * l % M == 0); /* w along x */
        if (!(zA && zB) || nch >= 8192) continue;
        long double re = 0, im = 0;
        for (int x = 0; x < L; x++) for (int y = 0; y < W; y++) {
            int k = (int)(((long)p * x + (long)q * y) % M); re += cs[k]; im += sn[k];
        }
        chp[nch] = p; chq[nch] = q; SPre[nch] = re; SPim[nch] = im; nch++;
    }
}

static long rowLB(void) { long s = 0; for (int y = 0; y < W; y++) { int R = L - prof[y]; s += R - KL[R]; } return s; }
static long colLB(void) {
    int xmin = L, xmax = 0;
    for (int y = 0; y < W; y++) { if (prof[y] < xmin) xmin = prof[y]; if (prof[y] > xmax) xmax = prof[y]; }
    long s = (long)(L - xmax) * (W - KW[W]);
    for (int x = xmin; x < xmax; x++) {
        int run = 0;
        for (int y = 0; y <= W; y++) {
            if (y < W && prof[y] <= x) run++;
            else { s += run - KW[run]; run = 0; }
        }
    }
    return s;
}
static int charLB_exceeds(long budget) {
    for (int c = 0; c < nch; c++) {
        long double re = SPre[c], im = SPim[c];
        for (int i = 0; i < nw; i++) { int k = (int)(((long)chp[c] * wx[i] + (long)chq[c] * wy[i]) % M); re -= cs[k]; im -= sn[k]; }
        if (sqrtl(re * re + im * im) > (long double)budget + 1e-6L) return 1;
    }
    return 0;
}

/* exact memo of refuted states: canonical profile -> minimal waste */
typedef struct { uint16_t *p; int waste; } ent;
static ent *tab; static uint64_t tmask, tcount = 0;
static uint16_t canon_buf[MAXD];
static uint64_t canon(void) {
    int mir = 0;
    for (int y = 0; y < W; y++) { int a = prof[y], b = prof[W - 1 - y]; if (a != b) { mir = b < a; break; } }
    uint64_t h = 1469598103934665603ULL;
    for (int y = 0; y < W; y++) { canon_buf[y] = (uint16_t)(mir ? prof[W - 1 - y] : prof[y]); h = (h ^ canon_buf[y]) * 1099511628211ULL; }
    return h;
}
static ent *find(uint64_t h, int create) {
    for (uint64_t i = h & tmask;; i = (i + 1) & tmask) {
        ent *e = &tab[i];
        if (!e->p) {
            if (!create) return NULL;
            e->p = malloc(sizeof(uint16_t) * W); memcpy(e->p, canon_buf, sizeof(uint16_t) * W); e->waste = 1 << 30;
            if (++tcount * 2 > tmask) { fprintf(stderr, "memo table full\n"); exit(2); }
            return e;
        }
        if (!memcmp(e->p, canon_buf, sizeof(uint16_t) * W)) return e;
    }
}

typedef struct { int x0, y0, move, mask; } frame;
static frame st[8192]; static int depth = 0; static long waste = 0;

static void locate(frame *f) {
    f->x0 = L; f->y0 = -1;
    for (int y = 0; y < W; y++) if (prof[y] < f->x0) { f->x0 = prof[y]; f->y0 = y; }
    f->mask = 0;
}
static int fits(frame *f, int o) {
    if (f->y0 < 0) return 0;
    int dx = o == 0 ? l : w, dy = o == 0 ? w : l;
    if (f->x0 + dx > L || f->y0 + dy > W) return 0;
    for (int y = f->y0; y < f->y0 + dy; y++) if (prof[y] != f->x0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: checkproof L W l w N < trace\n"); return 2; }
    L = atoi(argv[1]); W = atoi(argv[2]); l = atoi(argv[3]); w = atoi(argv[4]); N = atoi(argv[5]);
    if (L < 1 || W < 1 || l < 1 || w < 1 || L >= MAXD || W >= MAXD) { fprintf(stderr, "bad dims\n"); return 2; }
    B = (long)L * W - (long)N * l * w;
    if (B < 0) { printf("CERTIFIED UNSAT (area) L=%d W=%d l=%d w=%d N=%d\n", L, W, l, w, N); return 0; }
    knap(L, KL); knap(W, KW); build_chars();
    int mlog = argc > 6 ? atoi(argv[6]) : 24;
    tmask = (1ULL << mlog) - 1; tab = calloc(tmask + 1, sizeof(ent));
    for (int y = 0; y < W; y++) prof[y] = 0;
    depth = 0; locate(&st[0]); st[0].move = -1;
    long long ev = 0, nprune = 0, nmemo = 0, nclose = 0;
    int c, root_done = 0;
    while ((c = getchar()) != EOF) {
        ev++;
        if (root_done) fail("data after root refuted", ev);
        frame *f = &st[depth];
        long budget = B - waste;
        int popnow = 0;
        if (c == 0 || c == 1 || c == 2) {
            if (f->mask & (1 << c)) fail("child entered twice", ev);
            if (c < 2) {
                if (!fits(f, c)) fail("box does not fit", ev);
                int dx = c == 0 ? l : w, dy = c == 0 ? w : l;
                for (int y = f->y0; y < f->y0 + dy; y++) prof[y] = f->x0 + dx;
            } else {
                if (f->y0 < 0 || budget < 1) fail("waste not allowed", ev);
                wx[nw] = f->x0; wy[nw] = f->y0; nw++; prof[f->y0] = f->x0 + 1; waste++;
            }
            f->mask |= 1 << c;
            if (depth + 1 >= 8192) fail("too deep", ev);
            depth++; st[depth].move = c; locate(&st[depth]);
        } else if (c == 3) {
            if (!(rowLB() > budget || colLB() > budget || charLB_exceeds(budget))) fail("prune not justified", ev);
            nprune++; popnow = 1;
        } else if (c == 4) {
            ent *e = find(canon(), 0);
            if (!e || e->waste > waste) fail("memo reference not justified", ev);
            nmemo++; popnow = 1;
        } else if (c == 5) {
            if (f->y0 < 0) fail("closing a complete packing", ev);
            for (int o = 0; o < 2; o++) if (fits(f, o) && !(f->mask & (1 << o))) fail("box child missing", ev);
            if (budget >= 1 && !(f->mask & 4)) fail("waste child missing", ev);
            ent *e = find(canon(), 1);
            if (waste < e->waste) e->waste = (int)waste;
            nclose++; popnow = 1;
        } else fail("bad event byte", ev);
        if (popnow) {
            if (depth == 0) { root_done = 1; continue; }
            int mv = st[depth].move; depth--;
            frame *p = &st[depth];
            if (mv < 2) { int dy = mv == 0 ? w : l; for (int y = p->y0; y < p->y0 + dy; y++) prof[y] = p->x0; }
            else { nw--; waste--; prof[p->y0] = p->x0; }
        }
    }
    if (!root_done) fail("trace ended before root refuted", ev);
    printf("CERTIFIED UNSAT L=%d W=%d l=%d w=%d N=%d B=%ld events=%lld prunes=%lld memo=%lld closed=%lld chars=%d\n",
           L, W, l, w, N, B, ev, nprune, nmemo, nclose, nch);
    return 0;
}
