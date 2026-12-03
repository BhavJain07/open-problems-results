/* au_nauty2.c -- AUDIT: canonical forms of P(R) for ALL R in R_n via nauty, with an encoding
 * different from ts_exact.c: element vertices v_x (colour 0) and, per pair (x,y), a path
 * a_xy - b_xy - c_xy (colours 1,2,3) with a_xy ~ v_x, b_xy ~ v_y, c_xy ~ v_{xy}.
 * Each pair-gadget is the unique chain with given a- and b-neighbours, so colour-preserving
 * graph isomorphisms <-> magma isomorphisms.  Canonical graphs are compared exactly
 * (sort by hash, then full comparison of equal-hash neighbours).
 * Usage: au_nauty2 <tables> <sd> <n> [pairsfile mode: decide only listed pairs]           */
#define MAXN 0
#include "nauty.h"
#include "nausparse.h"
#include <stdint.h>
static int n, M, NT; static uint8_t *TB, *SD;
static void buildP(const uint8_t *t, int op, uint8_t *P) {
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) { unsigned r = 0;
        for (int a = 0; a < n; a++) if (A >> a & 1) for (int b = 0; b < n; b++) if (B >> b & 1) r |= 1u << (op ? t[b*n+a] : t[a*n+b]);
        P[(A-1)*M + (B-1)] = r - 1; }
}
static void canon2(const uint8_t *P, int m, sparsegraph *cg) {
    int nv = m + 3*m*m; size_t ne = 2*(size_t)(5*m*m);
    SG_DECL(g); SG_ALLOC(g, nv, ne, "a"); g.nv = nv; g.nde = ne;
    int *deg = calloc(nv, sizeof(int));
#define V(x) (x)
#define A_(x,y) (m + 3*((x)*m+(y)))
#define B_(x,y) (m + 3*((x)*m+(y)) + 1)
#define C_(x,y) (m + 3*((x)*m+(y)) + 2)
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        deg[A_(x,y)] = 2; deg[B_(x,y)] = 3; deg[C_(x,y)] = 2;
        deg[V(x)]++; deg[V(y)]++; deg[V(P[x*m+y])]++;
    }
    size_t pos = 0; for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
#define ADD(a,b) do { g.e[g.v[a] + g.d[a]++] = (b); g.e[g.v[b] + g.d[b]++] = (a); } while (0)
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        ADD(A_(x,y), V(x)); ADD(A_(x,y), B_(x,y)); ADD(B_(x,y), V(y)); ADD(B_(x,y), C_(x,y)); ADD(C_(x,y), V(P[x*m+y]));
    }
    for (int v = 0; v < nv; v++) if (g.d[v] != deg[v]) { fprintf(stderr, "deg\n"); exit(2); }
    int *lab = malloc(nv*sizeof(int)), *ptn = malloc(nv*sizeof(int)), *orb = malloc(nv*sizeof(int));
    int p = 0;
    for (int x = 0; x < m; x++) { lab[p] = V(x); ptn[p++] = 1; } ptn[p-1] = 0;
    for (int c = 0; c < 3; c++) { for (int i = 0; i < m*m; i++) { lab[p] = m + 3*i + c; ptn[p++] = 1; } ptn[p-1] = 0; }
    DEFAULTOPTIONS_SPARSEGRAPH(opt); opt.getcanon = TRUE; opt.defaultptn = FALSE;
    statsblk st; sparsenauty(&g, lab, ptn, orb, &opt, &st, cg); sortlists_sg(cg);
    free(lab); free(ptn); free(orb); free(deg); SG_FREE(g);
}
static uint64_t hsg(sparsegraph *g) {
    uint64_t h = 1469598103934665603ull;
    for (int v = 0; v < g->nv; v++) { h = (h ^ g->d[v]) * 1099511628211ull; for (int i = 0; i < g->d[v]; i++) h = (h ^ (uint64_t)g->e[g->v[v]+i]) * 1099511628211ull; }
    return h;
}
typedef struct { uint64_t h; int k, op; sparsegraph g; } Ob;
static int cmpo(const void *a, const void *b) { const Ob *x = a, *y = b; return x->h < y->h ? -1 : x->h > y->h; }
int main(int argc, char **argv) {
    n = atoi(argv[3]); M = (1 << n) - 1;
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    TB = malloc(sz); if (fread(TB, 1, sz, f) != (size_t)sz) return 1; fclose(f); NT = sz/(n*n);
    f = fopen(argv[2], "rb"); SD = malloc(NT); if (fread(SD, 1, NT, f) != (size_t)NT) return 1; fclose(f);
    uint8_t *P = malloc(M*M);
    if (argc > 4) { /* pairs mode */
        FILE *pf = fopen(argv[4], "r"); int a, b, c, d; long tot = 0, iso = 0;
        while (fscanf(pf, "%d:%d %d:%d", &a, &b, &c, &d) == 4) {
            sparsegraph g1, g2; SG_INIT(g1); SG_INIT(g2);
            buildP(TB + (size_t)a*n*n, b, P); canon2(P, M, &g1);
            buildP(TB + (size_t)c*n*n, d, P); canon2(P, M, &g2);
            int s = aresame_sg(&g1, &g2); tot++; iso += s;
            printf("%d:%d %d:%d iso=%d\n", a, b, c, d, s);
            SG_FREE(g1); SG_FREE(g2);
        }
        printf("pairs=%ld isomorphic=%ld\n", tot, iso); return iso ? 3 : 0;
    }
    Ob *O = malloc(sizeof(Ob) * 2 * NT); int NO = 0;
    for (int k = 0; k < NT; k++) for (int op = 0; op < (SD[k] ? 1 : 2); op++) {
        buildP(TB + (size_t)k*n*n, op, P); SG_INIT(O[NO].g); canon2(P, M, &O[NO].g);
        O[NO].h = hsg(&O[NO].g); O[NO].k = k; O[NO].op = op; NO++;
    }
    qsort(O, NO, sizeof(Ob), cmpo);
    long iso = 0;
    for (int i = 0; i < NO; i++) for (int j = i+1; j < NO && O[j].h == O[i].h; j++)
        if (aresame_sg(&O[i].g, &O[j].g)) { iso++; printf("ISOMORPHIC %d:%d %d:%d\n", O[i].k, O[i].op, O[j].k, O[j].op); }
    printf("n=%d objects=%d isomorphic_pairs=%ld\n", n, NO, iso);
    return iso ? 3 : 0;
}
