/* Auditor's independent implementation (written without reading the authors' src/).
 *
 * Input (stdin): graphs from gen_graphs.py: "<autsize> <m> u1 v1 ... um vm" per line.
 * Usage: audit_recon n nprocs procid weak(0/1) [dump]
 *
 * For each underlying graph G (fixed labelling):
 *   Aut(G) = all n! permutations preserving the edge set (brute force; |Aut| checked
 *            against nauty's group order).
 *   Signatures = bitmasks over the global edge index (bit set = negative edge).
 *   Cut space spanned by the stars cut({v}); fully reduced row echelon basis gives a
 *   unique coset representative reduce(x) (zero on pivot bits) for each switching class.
 *   Switching classes are enumerated by their free bits; Aut-orbits found by applying
 *   every automorphism (weak mode: also composing with global negation x -> x ^ E).
 *   H = { g in Aut : reduce(g.rep) == rep }  (weak: also pairs (g,-1)).
 *   Label of tau in [rep] = min over H of h.tau  (canonical within the class).
 *   Deck of tau_A (= rep ^ cut(A)) = sorted multiset of labels of tau_{A xor {v}}.
 *   Non-reconstructible: two distinct labels with equal decks.
 * Self-checks: decks constant on labels; rank of cut space = n - #components.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, NE;
static int eidx[8][8];
static int nperm;
static unsigned char perms[40320][8];

static void genperms(void) {
    int a[8]; for (int i = 0; i < n; i++) a[i] = i;
    nperm = 0;
    /* Heap's algorithm would do; use simple recursive lexicographic via next_permutation */
    for (;;) {
        for (int i = 0; i < n; i++) perms[nperm][i] = (unsigned char)a[i];
        nperm++;
        int i = n - 2; while (i >= 0 && a[i] > a[i + 1]) i--;
        if (i < 0) break;
        int j = n - 1; while (a[j] < a[i]) j--;
        int t = a[i]; a[i] = a[j]; a[j] = t;
        for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = a[l]; a[l] = a[r]; a[r] = t; }
    }
}

static int eu[28], ev[28];
static int nAut;
static unsigned char autE[40320][28]; /* edge permutation of each automorphism */

static inline uint32_t apply(const unsigned char *ep, uint32_t x) {
    uint32_t y = 0;
    while (x) { int e = __builtin_ctz(x); x &= x - 1; y |= 1u << ep[e]; }
    return y;
}

static int nb; static uint32_t brow[8]; static uint32_t bpiv[8];
static inline uint32_t reduce(uint32_t x) {
    for (int i = 0; i < nb; i++) if (x & bpiv[i]) x ^= brow[i];
    return x;
}
static uint32_t freemask; static int fpos[28]; static int nf;
static inline uint32_t pdep(uint32_t idx) {
    uint32_t y = 0; for (int i = 0; i < nf; i++) if (idx >> i & 1) y |= 1u << fpos[i];
    return y;
}
static inline uint32_t pext(uint32_t x) {
    uint32_t y = 0; for (int i = 0; i < nf; i++) if (x >> fpos[i] & 1) y |= 1u << i;
    return y;
}

typedef struct { uint32_t d[8]; uint32_t lab; } DL;
static int cmpu(const void *a, const void *b) { uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b; return x < y ? -1 : x > y; }
static int cmpdl(const void *a, const void *b) {
    const DL *x = a, *y = b;
    for (int i = 0; i < n; i++) if (x->d[i] != y->d[i]) return x->d[i] < y->d[i] ? -1 : 1;
    return x->lab < y->lab ? -1 : x->lab > y->lab;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); int P = atoi(argv[2]), id = atoi(argv[3]); int weak = atoi(argv[4]);
    int dump = argc > 5 ? atoi(argv[5]) : 0;
    NE = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eidx[i][j] = eidx[j][i] = NE; eu[NE] = i; ev[NE] = j; NE++; }
    genperms();
    static unsigned char pE[40320][28];
    for (int p = 0; p < nperm; p++) for (int e = 0; e < NE; e++) pE[p][e] = (unsigned char)eidx[perms[p][eu[e]]][perms[p][ev[e]]];
    uint8_t *visited = malloc((1u << 21) + 8);
    uint32_t *H = malloc(sizeof(uint32_t) * 40320 * 2); /* indices into autE; neg flag in bit 31 */
    uint32_t *lab = malloc(sizeof(uint32_t) << n);
    DL *dl = malloc(sizeof(DL) << n);
    uint32_t *tmp = malloc(sizeof(uint32_t) << n);
    DL *gdl = NULL; long gcnt = 0, gcap = 0; long long gdistinct = 0;
    long long ngraphs = 0, nclassorb = 0, niso = 0, nonrec = 0, ngroups = 0, nclasses_lab = 0;
    char line[4096]; int gi = -1;
    while (fgets(line, sizeof line, stdin)) {
        gi++;
        if (gi % P != id) continue;
        ngraphs++;
        char *s = line; long autsz = strtol(s, &s, 10); int m = (int)strtol(s, &s, 10);
        uint32_t E = 0;
        int par[8]; for (int i = 0; i < n; i++) par[i] = i;
        for (int k = 0; k < m; k++) {
            int u = (int)strtol(s, &s, 10), v = (int)strtol(s, &s, 10);
            E |= 1u << eidx[u][v];
            int a = u, b = v; while (par[a] != a) a = par[a]; while (par[b] != b) b = par[b]; if (a != b) par[a] = b;
        }
        int comps = 0; for (int i = 0; i < n; i++) if (par[i] == i) comps++;
        /* Aut by brute force */
        nAut = 0;
        for (int p = 0; p < nperm; p++) {
            if (apply(pE[p], E) == E) { memcpy(autE[nAut], pE[p], NE); nAut++; }
        }
        if (nAut != autsz) { fprintf(stderr, "AUT MISMATCH graph %d: %d vs %ld\n", gi, nAut, autsz); return 1; }
        /* cuts */
        uint32_t cut[256];
        for (int A = 0; A < (1 << n); A++) {
            uint32_t c = 0;
            for (int e = 0; e < NE; e++) if ((E >> e & 1) && (((A >> eu[e]) ^ (A >> ev[e])) & 1)) c |= 1u << e;
            cut[A] = c;
        }
        /* RREF of span{cut({v})} */
        nb = 0;
        for (int v = 0; v < n; v++) {
            uint32_t x = cut[1 << v];
            for (int i = 0; i < nb; i++) if (x & bpiv[i]) x ^= brow[i];
            if (!x) continue;
            uint32_t pv = 1u << (31 - __builtin_clz(x));
            for (int i = 0; i < nb; i++) if (brow[i] & pv) brow[i] ^= x;
            brow[nb] = x; bpiv[nb] = pv; nb++;
        }
        /* full reduction check: each pivot only in its own row */
        for (int i = 0; i < nb; i++) for (int j = 0; j < nb; j++) if (i != j && (brow[j] & bpiv[i])) { fprintf(stderr, "RREF bug\n"); return 1; }
        if (nb != n - comps) { fprintf(stderr, "rank mismatch\n"); return 1; }
        uint32_t piv = 0; for (int i = 0; i < nb; i++) piv |= bpiv[i];
        freemask = E & ~piv; nf = 0;
        for (int e = 0; e < NE; e++) if (freemask >> e & 1) fpos[nf++] = e;
        memset(visited, 0, ((size_t)1 << nf));
        gcnt = 0;
        for (uint32_t ci = 0; ci < (1u << nf); ci++) {
            if (visited[ci]) continue;
            uint32_t rep = pdep(ci);
            int nH = 0;
            for (int g = 0; g < nAut; g++) {
                uint32_t y = reduce(apply(autE[g], rep));
                visited[pext(y)] = 1;
                if (y == rep) H[nH++] = (uint32_t)g;
                if (weak == 1) {
                    uint32_t z = reduce(y ^ E);
                    visited[pext(z)] = 1;
                    if (z == rep) H[nH++] = (uint32_t)g | 0x80000000u;
                }
            }
            nclassorb++;
            for (int A = 0; A < (1 << n); A++) {
                uint32_t t = rep ^ cut[A];
                uint32_t best = 0xffffffffu;
                if (weak == 2) {
                    for (int g = 0; g < nAut; g++) { uint32_t y = apply(autE[g], t); if (y < best) best = y; }
                    lab[A] = best; continue;
                }
                for (int h = 0; h < nH; h++) {
                    uint32_t y = apply(autE[H[h] & 0x7fffffffu], t);
                    if (H[h] >> 31) y ^= E;
                    if (y < best) best = y;
                }
                lab[A] = best;
            }
            /* distinct labels */
            memcpy(tmp, lab, sizeof(uint32_t) << n);
            qsort(tmp, 1u << n, sizeof(uint32_t), cmpu);
            int nd = 0; for (int i = 0; i < (1 << n); i++) if (i == 0 || tmp[i] != tmp[i - 1]) nd++;
            niso += nd;
            /* decks for every A; check consistency per label */
            for (int A = 0; A < (1 << n); A++) {
                for (int v = 0; v < n; v++) dl[A].d[v] = lab[A ^ (1 << v)];
                qsort(dl[A].d, n, sizeof(uint32_t), cmpu);
                dl[A].lab = lab[A];
            }
            qsort(dl, 1u << n, sizeof(DL), cmpdl);
            /* consistency: same label -> same deck. After sorting by (deck,lab), check that each
               label appears in exactly one deck block. */
            {
                int cnt = 0;
                for (int i = 0; i < (1 << n); i++) {
                    if (i > 0 && dl[i].lab == dl[i - 1].lab && memcmp(dl[i].d, dl[i - 1].d, n * 4) == 0) continue;
                    tmp[cnt++] = dl[i].lab;
                }
                if (cnt != nd) { fprintf(stderr, "DECK NOT INVARIANT graph %d\n", gi); return 1; }
            }
            if (weak == 2) {
                for (int k = 0; k < (1 << n); k++) if (k == 0 || dl[k].lab != dl[k - 1].lab || memcmp(dl[k].d, dl[k-1].d, n*4)) {
                    if (gcnt >= gcap) { gcap = gcap ? 2 * gcap : 1 << 16; gdl = realloc(gdl, sizeof(DL) * gcap); }
                    gdl[gcnt++] = dl[k];
                }
                nclasses_lab++;
                continue;
            }
            /* collisions */
            int i = 0;
            while (i < (1 << n)) {
                int j = i; int distinct = 1;
                while (j + 1 < (1 << n) && memcmp(dl[j + 1].d, dl[i].d, n * 4) == 0) {
                    if (dl[j + 1].lab != dl[j].lab) distinct++;
                    j++;
                }
                if (distinct >= 2) {
                    ngroups++; nonrec += distinct;
                    if (dump) {
                        printf("COLLISION graph %d E=%08x:", gi, E);
                        for (int k = i; k <= j; k++) if (k == i || dl[k].lab != dl[k - 1].lab) printf(" %08x", dl[k].lab);
                        printf("\n");
                    }
                }
                i = j + 1;
            }
            nclasses_lab++;
        }
        if (weak == 2) {
            qsort(gdl, gcnt, sizeof(DL), cmpdl);
            /* labels must be globally distinct across classes (each iso class once) */
            uint32_t *L = malloc(sizeof(uint32_t) * (gcnt + 1));
            for (long k = 0; k < gcnt; k++) L[k] = gdl[k].lab;
            qsort(L, gcnt, sizeof(uint32_t), cmpu);
            for (long k = 1; k < gcnt; k++) if (L[k] == L[k - 1]) { fprintf(stderr, "LABEL IN TWO CLASSES graph %d\n", gi); return 1; }
            free(L);
            gdistinct += gcnt;
            long i = 0;
            while (i < gcnt) {
                long j = i;
                while (j + 1 < gcnt && memcmp(gdl[j + 1].d, gdl[i].d, n * 4) == 0) j++;
                if (j > i) { ngroups++; nonrec += j - i + 1; if (dump) printf("COLLISION graph %d E=%08x\n", gi, E); }
                i = j + 1;
            }
        }
    }
    if (weak == 2) niso = gdistinct;
    printf("n=%d weak=%d part=%d/%d graphs=%lld classorbits=%lld isoclasses=%lld nonrecon=%lld groups=%lld\n",
           n, weak, id, P, ngraphs, nclassorb, niso, nonrec, ngroups);
    return 0;
}
