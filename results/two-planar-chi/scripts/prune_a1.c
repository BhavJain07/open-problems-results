/* geng PRUNE hook for the n=14, a=1 case (see WRITEUP.md, Section 3).
 * We generate T = complement of H (13 vertices).  An intermediate graph T_s on s vertices
 * is an induced subgraph of the final T, and we reject it if
 *  (P1) some 7 vertices containing the newest vertex span <= 1 edge
 *       (otherwise H contains K_7 - e, so K_1 v H contains K_8 - e: not 2-planar), or
 *  (P2) s >= 9 and the complement of T_s is (s-7)-colourable, i.e. T_s can be split into
 *       s-7 cliques; then T could be split into 6 cliques and chi(H) <= 6.
 *  (P3) s >= 9 and e(T_s) < C(s,2) - 4s + 5: then K_1 v H[T_s] would be a graph on s+1
 *       vertices with more than 5(s+1)-10 edges, impossible for a 2-planar graph.
 */
#include "gtools.h"
static int nn; static unsigned long long cadj[64]; static int ccol[64];
static int crec(int K, int done, int ncol) {
    if (done == nn) return 1;
    int best=-1, bs=-1; unsigned long long bu=0;
    for (int v=0; v<nn; v++) if (ccol[v]<0) {
        unsigned long long u=0, nb=cadj[v];
        while (nb) { int w=__builtin_ctzll(nb); nb&=nb-1; if (ccol[w]>=0) u|=1ULL<<ccol[w]; }
        int s=__builtin_popcountll(u);
        if (s>=K) return 0;
        if (s>bs) { bs=s; best=v; bu=u; }
    }
    for (int c=0; c<K && c<=ncol; c++) if (!(bu>>c&1)) {
        ccol[best]=c;
        if (crec(K, done+1, c==ncol?ncol+1:ncol)) return 1;
        ccol[best]=-1;
    }
    return 0;
}
static int p1_fails(graph *g, int n) {
    /* some 7-set containing the newest vertex n-1 spans <= 1 edge */
    int last = n-1, idx[6], k = 6, no = last;
    for (int i=0;i<k;i++) idx[i]=i;
    while (1) {
        int vs[7]; for (int i=0;i<6;i++) vs[i]=idx[i]; vs[6]=last;
        int e=0;
        for (int i=0;i<7 && e<=1;i++) for (int j=i+1;j<7;j++) if (ISELEMENT(GRAPHROW(g,vs[i],1),vs[j])) e++;
        if (e<=1) return 1;
        int i=k-1; while (i>=0 && idx[i]==no-k+i) i--; if (i<0) break;
        idx[i]++; for (int j=i+1;j<k;j++) idx[j]=idx[j-1]+1;
    }
    return 0;
}
int prune_a1(graph *g, int n, int maxn) {
    /* Order of tests: cheap/strong first; the set of rejected graphs is the same. */
    if (n >= 9) {
#ifndef NO_P3
        int e = 0;
        for (int i=0;i<n;i++) e += POPCOUNT(g[i]);
        e /= 2;
        if (e < n*(n-1)/2 - 4*n + 5) return 1;
#endif
        nn=n;
        for (int i=0;i<n;i++) { cadj[i]=0; for (int j=0;j<n;j++) if (j!=i && !ISELEMENT(GRAPHROW(g,i,1),j)) cadj[i]|=1ULL<<j; ccol[i]=-1; }
#ifndef NO_P2
        if (crec(n-7, 0, 0)) return 1;
#endif
    }
    if (n >= 7 && p1_fails(g, n)) return 1;
    return 0;
}
