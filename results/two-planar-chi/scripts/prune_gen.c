/* Generic geng PRUNE hook for the case G = K_A v H, H on PG_HN vertices, generated as its
 * complement T (see WRITEUP.md, Section 3).  Compile-time parameters:
 *   PG_HN  final number of vertices of T (= of H)
 *   PG_KC  H must NOT be PG_KC-colourable (PG_KC = 7 - PG_A)
 *   PG_A   number of universal vertices of G
 *   PG_MB  edge bound offset: a 2-planar graph on N vertices has <= 5N - PG_MB edges
 *       (PG_MB = 11 for 3 <= N <= 19, by BKR + FKR; see WRITEUP)
 * Rejected intermediate graphs T_s (induced subgraphs of the final T):
 *  (P2) complement of T_s is (PG_KC - (PG_HN - s))-colourable  => chi(H) <= PG_KC
 *  (P3) e(K_A v H[T_s]) > 5(s+PG_A) - PG_MB
 *  (P1) some (8-PG_A)-set containing the newest vertex spans <= 1 edge of T
 *       => K_A v H contains K_8 - e (not 2-planar)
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
#define P1SZ (8 - PG_A)
static int p1_fails(graph *g, int n) {
    int last = n-1, k = P1SZ - 1, no = last, idx[16];
    if (n < P1SZ) return 0;
    for (int i=0;i<k;i++) idx[i]=i;
    while (1) {
        int vs[16]; for (int i=0;i<k;i++) vs[i]=idx[i]; vs[k]=last;
        int e=0;
        for (int i=0;i<=k && e<=1;i++) for (int j=i+1;j<=k;j++) if (ISELEMENT(GRAPHROW(g,vs[i],1),vs[j])) e++;
        if (e<=1) return 1;
        int i=k-1; while (i>=0 && idx[i]==no-k+i) i--; if (i<0) break;
        idx[i]++; for (int j=i+1;j<k;j++) idx[j]=idx[j-1]+1;
    }
    return 0;
}
int prune_gen(graph *g, int n, int maxn) {
    int e = 0;
    for (int i=0;i<n;i++) e += POPCOUNT(g[i]);
    e /= 2;
    int eH = n*(n-1)/2 - e;
    if (n + PG_A >= 3 && PG_A*(PG_A-1)/2 + PG_A*n + eH > 5*(n+PG_A) - PG_MB) return 1;          /* P3 */
    int K = PG_KC - (PG_HN - n);
    if (K >= 1) {                                                              /* P2 */
        nn=n;
        for (int i=0;i<n;i++) { cadj[i]=0; for (int j=0;j<n;j++) if (j!=i && !ISELEMENT(GRAPHROW(g,i,1),j)) cadj[i]|=1ULL<<j; ccol[i]=-1; }
        if (crec(K, 0, 0)) return 1;
    }
    if (p1_fails(g, n)) return 1;                                              /* P1 */
    return 0;
}
