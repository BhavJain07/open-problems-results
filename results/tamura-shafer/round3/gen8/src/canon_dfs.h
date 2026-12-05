/* canon_dfs.h -- canonicity test used by the orderly generator.
 *
 * Objects: e x e tables c[x][y] with values in {0,...,s-1}; 0 is the zero z (fixed), 1..s-1 are the
 * non-zero products (freely permutable).  Group G = Sym(e) x Sym({1..s-1}) [x C2 if anti], acting by
 *   (sigma, tau) c  : (x,y) -> tau(c[sigma^-1 x][sigma^-1 y]),     transpose: (x,y) -> c[y][x].
 * Code order: block 0, block 1, ..., block e-1, where block j lists
 *   c[j][j], c[0][j], c[j][0], c[1][j], c[j][1], ..., c[j-1][j], c[j][j-1]
 * (block j = the cells of {0..j}^2 not in {0..j-1}^2; block j starts at position j^2).
 * c is CANONICAL iff its code is lexicographically minimal (0 < 1 < ... < s-1) in its G-orbit.
 *
 * Test: depth-first search over sequences p_0,p_1,... (p_j = element of c placed at position j, i.e.
 * sigma^-1), building the image block by block.  For fixed (sigma, transpose) the lex-min over tau is
 * "first occurrence" relabelling (non-zero values renamed 1,2,... in order of first appearance in the
 * image code), which is built incrementally as mu[].  A branch whose image prefix exceeds c's prefix is
 * cut (all its completions are larger); an image prefix smaller than c's proves c non-canonical.
 * Full-depth equality = automorphism (eps=0) or anti-automorphism (eps=1 => c self-dual).
 */
#ifndef CANON_DFS_H
#define CANON_DFS_H
#include <stdint.h>

typedef struct {
    int e;                 /* number of elements */
    uint8_t c[8][8];       /* the table under test */
    uint8_t src[8][8];     /* c or its transpose */
    int p[8]; unsigned used;
    int mu[8], minv[8], nlab;
    int less;              /* found a smaller image */
    long naut;             /* number of automorphisms (sigma,tau) found (eps = 0) */
    long nanti;            /* number of anti-automorphisms found (eps = 1) */
    int eps;
} cdfs_t;

static void cdfs_rec(cdfs_t *D, int j) {
    if (j == D->e) { if (D->eps) D->nanti++; else D->naut++; return; }
    for (int v = 0; v < D->e; v++) {
        if (D->used >> v & 1) continue;
        int saved = D->nlab, cmp = 0;
        D->p[j] = v;
#define CDFS_CMP(VAL, TV) do { int x_ = (VAL), y_; \
            if (x_ == 0) y_ = 0; else { if (D->mu[x_] < 0) { D->mu[x_] = D->nlab; D->minv[D->nlab] = x_; D->nlab++; } y_ = D->mu[x_]; } \
            if (y_ != (TV)) { cmp = y_ < (TV) ? -1 : 1; goto done_; } } while (0)
        CDFS_CMP(D->src[v][v], D->c[j][j]);
        for (int i = 0; i < j; i++) {
            CDFS_CMP(D->src[D->p[i]][v], D->c[i][j]);
            CDFS_CMP(D->src[v][D->p[i]], D->c[j][i]);
        }
#undef CDFS_CMP
    done_:
        if (cmp < 0) { D->less = 1; return; }
        if (cmp == 0) {
            D->used |= 1u << v;
            cdfs_rec(D, j + 1);
            D->used &= ~(1u << v);
            if (D->less) return;
        }
        while (D->nlab > saved) { D->nlab--; D->mu[D->minv[D->nlab]] = -1; }
    }
}

/* Returns 1 iff D->c (D->e elements, values < s) is canonical.  If it is, D->naut = |Aut| (in
 * Sym(e) x Sym(values)) and D->nanti = number of anti-automorphisms (>0 iff self-dual). */
static int cdfs_is_canonical(cdfs_t *D, int s, int anti) {
    D->naut = D->nanti = 0; D->less = 0;
    for (D->eps = 0; D->eps <= anti; D->eps++) {
        for (int x = 0; x < D->e; x++) for (int y = 0; y < D->e; y++) D->src[x][y] = D->eps ? D->c[y][x] : D->c[x][y];
        for (int i = 0; i < s; i++) D->mu[i] = -1;
        D->nlab = 1; D->used = 0;
        cdfs_rec(D, 0);
        if (D->less) return 0;
    }
    return 1;
}
#endif
