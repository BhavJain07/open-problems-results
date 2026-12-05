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
    long N = sz / (n*n), step = argc > 3 ? atol(argv[3]) : 1;
    long nil3 = 0, bad = 0, exo = 0, badexo = 0;
    static char only[1000000]; int useonly = 0; if (getenv("ONLY")) { FILE *lf = fopen(getenv("ONLY"), "r"); long kk; int oo; useonly = 1; while (fscanf(lf, "%ld %d", &kk, &oo) == 2) only[kk] |= 1 << oo; fclose(lf); }
    for (long k = 0; k < N; k += step) for (int op = 0; op <= (sd[k] ? 0 : 1); op++) {
        if (useonly && !(only[k] >> op & 1)) continue;
        set_table(tab + k*n*n, op); if (!is3nil()) continue; nil3++; build_P();
        int z = zero_of();
        static int isprod[256]; memset(isprod, 0, sizeof isprod); for (int X = 1; X <= Q; X++) for (int Y = 1; Y <= Q; Y++) isprod[PR[X][Y]] = 1;
        int orb[128]; orbits_of(orb);
        int mix = 0, ex = 0;
        for (int X = 1; X <= Q; X++) if (isprod[X]) for (int Y = 1; Y <= Q; Y++) if (isprod[Y] && orb[X] == orb[Y]) {
            if (((X >> z) & 1) != ((Y >> z) & 1)) mix = 1;
            if (__builtin_popcount(X) == 1 && __builtin_popcount(Y) != 1) ex = 1; }
        bad += mix; exo += ex; badexo += mix && ex;
        if (mix) { printf("ZMIX k=%ld op=%d\n", k, op); }
    }
    printf("n=%d step=%ld 3-nil=%ld exotic=%ld orbits mixing z-free/z-containing colours=%ld\n", n, step, nil3, exo, bad);
    return 0;
}
