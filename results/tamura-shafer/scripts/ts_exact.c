/* ts_exact.c -- exact isomorphism test (nauty canonical forms) for collision groups.
 *
 * For each line of a collisions file ("<inv> <g> k:op k:op ..."), build P(S) for
 * every member, encode the Cayley table of P(S) as a vertex-coloured graph,
 * canonically label it with nauty (sparse), and compare canonical graphs.
 * Equal canonical graphs  <=> P(S) ~= P(T) (as semigroups).
 * Any equality between members with different (k,op) is reported as a
 * POTENTIAL COUNTEREXAMPLE and the program exits with status 3.
 *
 * Graph for a magma (X, .) with m elements:
 *   E_x (m, colour 0), L_x (m, colour 1), R_x (m, colour 2), O_x (m, colour 3),
 *   Q_{x,y} (m^2, colour 4); edges E_x-L_x, E_x-R_x, E_x-O_x,
 *   Q_{x,y}-L_x, Q_{x,y}-R_y, Q_{x,y}-O_{x.y}.
 * Colour-preserving graph isomorphisms correspond exactly to magma isomorphisms.
 *
 * Usage: ts_exact <tables.bin> <n> <collisions.txt> [also_iso_check_S]
 */
#define MAXN 0
#include "nauty.h"
#include "nausparse.h"
#include <stdint.h>

static int n, M;
static uint8_t *T;

static void build_P(const uint8_t *t, int op, uint8_t *P) {
    /* direct definition: AB = { a*b : a in A, b in B } */
    for (int A = 1; A <= M; A++) for (int B = 1; B <= M; B++) {
        int r = 0;
        for (int a = 0; a < n; a++) if (A >> a & 1)
            for (int b = 0; b < n; b++) if (B >> b & 1)
                r |= 1 << (op ? t[b*n+a] : t[a*n+b]);
        P[(A-1)*M + (B-1)] = r - 1;
    }
}

static void canon(const uint8_t *P, int m, sparsegraph *cg) {
    int nv = 4*m + m*m;
    SG_DECL(g);
    size_t ne = 2*(3*(size_t)m + 3*(size_t)m*m);
    SG_ALLOC(g, nv, ne, "alloc");
    g.nv = nv; g.nde = ne;
    /* adjacency lists */
    int *deg = calloc(nv, sizeof(int));
    #define E(x) (x)
    #define Lv(x) (m + (x))
    #define Rv(x) (2*m + (x))
    #define Ov(x) (3*m + (x))
    #define Qv(x,y) (4*m + (x)*m + (y))
    for (int x = 0; x < m; x++) { deg[E(x)] = 3; deg[Lv(x)] = 1 + m; deg[Rv(x)] = 1 + m; deg[Ov(x)] = 1; }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) { deg[Qv(x,y)] = 3; deg[Ov(P[x*m+y])]++; }
    size_t pos = 0;
    for (int v = 0; v < nv; v++) { g.v[v] = pos; g.d[v] = 0; pos += deg[v]; }
    #define ADD(a,b) do { g.e[g.v[a] + g.d[a]++] = (b); g.e[g.v[b] + g.d[b]++] = (a); } while (0)
    for (int x = 0; x < m; x++) { ADD(E(x), Lv(x)); ADD(E(x), Rv(x)); ADD(E(x), Ov(x)); }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        ADD(Qv(x,y), Lv(x)); ADD(Qv(x,y), Rv(y)); ADD(Qv(x,y), Ov(P[x*m+y]));
    }
    for (int v = 0; v < nv; v++) if (g.d[v] != deg[v]) { fprintf(stderr, "deg mismatch\n"); exit(2); }
    free(deg);
    int *lab = malloc(nv*sizeof(int)), *ptn = malloc(nv*sizeof(int)), *orb = malloc(nv*sizeof(int));
    for (int v = 0; v < nv; v++) { lab[v] = v; ptn[v] = 1; }
    ptn[m-1] = ptn[2*m-1] = ptn[3*m-1] = ptn[4*m-1] = ptn[nv-1] = 0;
    DEFAULTOPTIONS_SPARSEGRAPH(opt);
    opt.getcanon = TRUE; opt.defaultptn = FALSE;
    statsblk st;
    sparsenauty(&g, lab, ptn, orb, &opt, &st, cg);
    sortlists_sg(cg);
    free(lab); free(ptn); free(orb);
    SG_FREE(g);
}

int main(int argc, char **argv) {
    n = atoi(argv[2]); M = (1 << n) - 1;
    FILE *f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f);
    T = malloc(sz); if (fread(T, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    FILE *c = fopen(argv[3], "r");
    char line[1 << 16];
    uint8_t *P = malloc(256*256);
    long groups = 0, members = 0, isoPairs = 0;
    while (fgets(line, sizeof line, c)) {
        char *tok = strtok(line, " \n"); /* inv */
        tok = strtok(NULL, " \n"); int g = atoi(tok);
        int *ks = malloc(g*sizeof(int)), *ops = malloc(g*sizeof(int));
        for (int i = 0; i < g; i++) { tok = strtok(NULL, " \n"); sscanf(tok, "%d:%d", &ks[i], &ops[i]); }
        sparsegraph *cg = calloc(g, sizeof(sparsegraph));
        for (int i = 0; i < g; i++) {
            SG_INIT(cg[i]);
            build_P(T + (size_t)ks[i]*n*n, ops[i], P);
            canon(P, M, &cg[i]);
        }
        for (int i = 0; i < g; i++) for (int j = i+1; j < g; j++)
            if (aresame_sg(&cg[i], &cg[j])) {
                printf("ISOMORPHIC P: %d:%d %d:%d  -- POTENTIAL COUNTEREXAMPLE\n", ks[i], ops[i], ks[j], ops[j]);
                isoPairs++;
            }
        for (int i = 0; i < g; i++) SG_FREE(cg[i]);
        free(cg); free(ks); free(ops);
        groups++; members += g;
        if (groups % 1000 == 0) { fprintf(stderr, "groups %ld\n", groups); }
    }
    printf("groups=%ld members=%ld isomorphic_pairs=%ld\n", groups, members, isoPairs);
    return isoPairs ? 3 : 0;
}
