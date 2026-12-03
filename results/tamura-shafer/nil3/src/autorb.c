/* autorb: exact Aut(P(S))-orbits (nauty) for every 3-nilpotent S of order n.
 * Reports S for which some automorphism of P(S) maps an atomic colour {b} (b in S^2)
 * to a non-singleton ("exotic"), and classifies them by whether A1 (non-annihilators)
 * contains two distinct elements with equal rows or with equal columns.
 * Graph: E_X (all X), L_X, R_X, O_X, plus Q_{X,Y} only for pairs with XY != Z,
 * zero element Z = {0} individually coloured (it is the unique zero of P(S)). */
#define MAXN 0
#include "nauty.h"
#include "nausparse.h"
#include "common.h"
static int orbits_of(int *eorb) {
    int m = Q, zi = -1; for (int X = 1; X <= Q; X++) if (__builtin_popcount(X) == 1 && (X >> zero_of() & 1)) zi = X - 1;
    int npair = 0; for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) if (PR[X][Y] != (1 << zero_of())) npair++;
    int nv = 4*m + npair; size_t ne = 2*(3*(size_t)m + 3*(size_t)npair);
    SG_DECL(g); SG_ALLOC(g, nv, ne, "alloc"); g.nv = nv; g.nde = ne;
    int *deg = calloc(nv, sizeof(int)), *qv = malloc(sizeof(int)*m*m);
    int q = 4*m; for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) qv[x*m+y] = (PR[x+1][y+1] != (1 << zero_of())) ? q++ : -1;
    for (int x = 0; x < m; x++) { deg[x] = 3; deg[m+x] = 1; deg[2*m+x] = 1; deg[3*m+x] = 1; }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) if (qv[x*m+y] >= 0) { deg[qv[x*m+y]] = 3; deg[m+x]++; deg[2*m+y]++; deg[3*m+PR[x+1][y+1]-1]++; }
    size_t pos = 0; for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
    #define ADD(a,b) do { g.e[g.v[a] + g.d[a]++] = (b); g.e[g.v[b] + g.d[b]++] = (a); } while (0)
    for (int x = 0; x < m; x++) { ADD(x, m+x); ADD(x, 2*m+x); ADD(x, 3*m+x); }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) if (qv[x*m+y] >= 0) { int v = qv[x*m+y]; ADD(v, m+x); ADD(v, 2*m+y); ADD(v, 3*m+PR[x+1][y+1]-1); }
    int *lab = malloc(nv*sizeof(int)), *ptn = malloc(nv*sizeof(int)), *orb = malloc(nv*sizeof(int));
    /* cells: {E_Z}, E rest, L, R, O, Qpairs */
    int k = 0; lab[k] = zi; ptn[k++] = 0; for (int x = 0; x < m; x++) if (x != zi) { lab[k] = x; ptn[k++] = 1; } ptn[k-1] = 0;
    for (int c = 1; c <= 3; c++) { for (int x = 0; x < m; x++) { lab[k] = c*m + x; ptn[k++] = 1; } ptn[k-1] = 0; }
    for (int v = 4*m; v < nv; v++) { lab[k] = v; ptn[k++] = 1; } if (nv > 4*m) ptn[k-1] = 0;
    DEFAULTOPTIONS_SPARSEGRAPH(opt); opt.getcanon = FALSE; opt.defaultptn = FALSE; statsblk st;
    sparsenauty(&g, lab, ptn, orb, &opt, &st, NULL);
    for (int x = 0; x < m; x++) eorb[x+1] = orb[x];
    free(lab); free(ptn); free(orb); free(deg); free(qv); SG_FREE(g); return 0;
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); Q = (1 << n) - 1; char p[256]; long sz, sz2;
    snprintf(p, sizeof p, "%s/au_n%d.tables", argv[2], n); uint8_t *tab = load(p, &sz);
    snprintf(p, sizeof p, "%s/au_n%d.sd", argv[2], n); uint8_t *sd = load(p, &sz2);
    long N = sz / (n*n), k0 = argc > 4 ? atol(argv[3]) : 0, k1 = argc > 4 ? atol(argv[4]) : N;
    int verbose = argc > 5 ? atoi(argv[5]) : 0;
    static char only[1000000]; int useonly = 0;
    if (argc > 6) { FILE *lf = fopen(argv[6], "r"); long kk; int oo; useonly = 1; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) only[kk] |= 1 << oo; fclose(lf); }
    long nil3 = 0, exotic = 0, exo_cls[4] = {0}, all_cls[4] = {0};
    for (long k = k0; k < k1 && k < N; k++) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        if (useonly && !(only[k] >> op & 1)) continue;
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        int z = zero_of(), Nm = 0; for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (ann) Nm |= 1 << x; }
        int eqrow = 0, eqcol = 0;
        for (int a = 0; a < n; a++) for (int b = a+1; b < n; b++) if (!(Nm >> a & 1) && !(Nm >> b & 1)) {
            int r = 1, c = 1; for (int y = 0; y < n; y++) { if (T[a][y] != T[b][y]) r = 0; if (T[y][a] != T[y][b]) c = 0; }
            eqrow |= r; eqcol |= c; }
        int cls = eqrow + 2*eqcol; all_cls[cls]++;
        static int isprod[256]; memset(isprod, 0, sizeof isprod); for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) isprod[PR[X][Y]] = 1;
        int orb[128]; orbits_of(orb);
        int bad = 0;
        for (int X = 1; X <= Q; X++) if (isprod[X] && __builtin_popcount(X) == 1) for (int Y = 1; Y <= Q; Y++) if (orb[Y] == orb[X] && __builtin_popcount(Y) != 1) bad = 1;
        if (bad) { exotic++; exo_cls[cls]++;
            if (verbose) { printf("EXOTIC k=%ld op=%d eqrow=%d eqcol=%d\n", k, op, eqrow, eqcol); for (int x = 0; x < n; x++) { printf("  "); for (int y = 0; y < n; y++) printf("%d", T[x][y]); printf("\n"); } } }
    }
    printf("n=%d range=[%ld,%ld) 3-nil=%ld exotic=%ld | by class (none, eqrow, eqcol, both): all %ld %ld %ld %ld ; exotic %ld %ld %ld %ld\n",
           n, k0, k1, nil3, exotic, all_cls[0], all_cls[1], all_cls[2], all_cls[3], exo_cls[0], exo_cls[1], exo_cls[2], exo_cls[3]);
    return 0;
}
