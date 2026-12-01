/*
 * WEAK-ISOMORPHISM variant (isomorphisms may also swap all signs) of the search for non-reconstructible signed graphs (switching deck).
 *
 * Definitions (Cavaleri-Donno-Spessato, arXiv 2611.13901, Sec. 2):
 *   signed graph (G, s): simple graph G, s : E -> {+1,-1}.
 *   isomorphism: vertex bijection preserving adjacency and signs.
 *   s_v : switching at v (negate all edges at v).
 *   switching deck: multiset of the n isomorphism classes of (G, s_v).
 *   (G,s) reconstructible: every signed graph with the same deck is isomorphic to it.
 *
 * Reduction used: every card (G, s_v) determines G and the switching
 * isomorphism class of s.  Hence two signed graphs with the same deck have
 * isomorphic underlying graphs G and, after relabelling, signatures in the
 * same labelled switching class [s] on G.  Inside [s] = {s_A : A subset V},
 * two signatures are isomorphic iff some automorphism g of G maps one to the
 * other; such g lies in H = Stab_{Aut G}([s]).  So for each graph G (up to
 * iso) and each Aut(G)-orbit of switching classes we label every s_A by the
 * minimum of its H-orbit (as an edge bitmask; bit = 1 means negative edge),
 * compute decks as sorted label lists, and look for two different labels
 * with equal decks.
 *
 * Usage: search n [mod r]   (process only graphs with index % mod == r)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 8
#define MAXM 28
typedef uint32_t u32;
typedef uint64_t u64;

static int n;
#define FULLMASK (m == 64 ? ~0ull : ((1ull << m) - 1))

/* ---------------- canonical form of plain graphs ---------------- */
static int cn, cadj[MAXN], cinv[MAXN], csorted[MAXN], cperm[MAXN], cused[MAXN];
static u32 cbest;
static void canon_rec(int pos) {
  if (pos == cn) {
    u32 c = 0; int k = 0;
    for (int i = 0; i < cn; i++) for (int j = i + 1; j < cn; j++, k++)
      if (cadj[cperm[i]] >> cperm[j] & 1) c |= 1u << k;
    if (c < cbest) cbest = c;
    return;
  }
  for (int v = 0; v < cn; v++) if (!cused[v] && cinv[v] == csorted[pos]) {
    cused[v] = 1; cperm[pos] = v; canon_rec(pos + 1); cused[v] = 0;
  }
}
static int cmpint(const void *a, const void *b) { int x = *(const int*)a, y = *(const int*)b; return (x > y) - (x < y); }
static u32 canon(int nn, const int adj[]) {
  cn = nn;
  int deg[MAXN];
  for (int v = 0; v < nn; v++) { cadj[v] = adj[v]; deg[v] = __builtin_popcount(adj[v]); }
  for (int v = 0; v < nn; v++) { /* invariant: degree, then sorted nbr degrees */
    int nd[MAXN], c = 0;
    for (int w = 0; w < nn; w++) if (adj[v] >> w & 1) nd[c++] = deg[w];
    qsort(nd, c, sizeof(int), cmpint);
    int h = deg[v];
    for (int i = 0; i < c; i++) h = h * 9 + nd[i];
    cinv[v] = h;
  }
  memcpy(csorted, cinv, sizeof(int) * nn);
  qsort(csorted, nn, sizeof(int), cmpint);
  memset(cused, 0, sizeof cused);
  cbest = 0xffffffffu;
  canon_rec(0);
  return cbest;
}
static void decode(int nn, u32 c, int adj[]) {
  int k = 0;
  for (int v = 0; v < nn; v++) adj[v] = 0;
  for (int i = 0; i < nn; i++) for (int j = i + 1; j < nn; j++, k++)
    if (c >> k & 1) { adj[i] |= 1 << j; adj[j] |= 1 << i; }
}
static int cmpu32(const void *a, const void *b) { u32 x = *(const u32*)a, y = *(const u32*)b; return (x > y) - (x < y); }
static u32 *gen_graphs(int N, int *count) {
  u32 *cur = malloc(sizeof(u32)); cur[0] = 0; int cc = 1;
  for (int k = 2; k <= N; k++) {
    u32 *nx = malloc(sizeof(u32) * (size_t)cc << (k - 1)); int nc = 0;
    for (int i = 0; i < cc; i++) {
      int adj[MAXN]; decode(k - 1, cur[i], adj);
      for (int S = 0; S < (1 << (k - 1)); S++) {
        int a2[MAXN];
        for (int v = 0; v < k - 1; v++) a2[v] = adj[v] | ((S >> v & 1) << (k - 1));
        a2[k - 1] = S;
        nx[nc++] = canon(k, a2);
      }
    }
    qsort(nx, nc, sizeof(u32), cmpu32);
    int u = 0;
    for (int i = 0; i < nc; i++) if (i == 0 || nx[i] != nx[i - 1]) nx[u++] = nx[i];
    free(cur); cur = nx; cc = u;
  }
  *count = cc; return cur;
}

/* ---------------- per-graph data ---------------- */
static int adj[MAXN], m, eu[MAXM], ev[MAXM], eidx[MAXN][MAXN];
static u64 cut[1 << MAXN];
static int bfsorder[MAXN], par[MAXN], pe[MAXN], isroot[MAXN];
static int k_nt, ntpos[MAXM];
static unsigned char (*auts)[MAXN]; static int naut, autcap;
static int eperm_buf[40320][MAXM];

static int ap[MAXN], aused[MAXN];
static void aut_rec(int v) {
  if (v == n) {
    if (naut == autcap) { autcap *= 2; auts = realloc(auts, sizeof(*auts) * autcap); }
    for (int i = 0; i < n; i++) auts[naut][i] = ap[i];
    naut++; return;
  }
  for (int w = 0; w < n; w++) if (!aused[w]) {
    if (__builtin_popcount(adj[v]) != __builtin_popcount(adj[w])) continue;
    int ok = 1;
    for (int u = 0; u < v && ok; u++)
      if (((adj[v] >> u) & 1) != ((adj[w] >> ap[u]) & 1)) ok = 0;
    if (!ok) continue;
    aused[w] = 1; ap[v] = w; aut_rec(v + 1); aused[w] = 0;
  }
}

static inline u64 norm(u64 mask, int *Sout) {
  int s[MAXN]; int S = 0;
  for (int i = 0; i < n; i++) {
    int v = bfsorder[i];
    if (isroot[v]) s[v] = 0; else s[v] = s[par[v]] ^ (int)((mask >> pe[v]) & 1);
    if (s[v]) S |= 1 << v;
  }
  *Sout = S;
  return mask ^ cut[S];
}
static inline u32 gather(u64 mask) {
  u32 x = 0;
  for (int i = 0; i < k_nt; i++) x |= (u32)((mask >> ntpos[i]) & 1) << i;
  return x;
}
static inline u64 scatter(u32 x) {
  u64 m2 = 0;
  for (int i = 0; i < k_nt; i++) m2 |= (u64)((x >> i) & 1) << ntpos[i];
  return m2;
}
static inline u64 permute(u64 mask, const int *ep) {
  u64 r = 0;
  for (int e = 0; e < m; e++) if (mask >> e & 1) r |= 1ull << ep[e];
  return r;
}

typedef struct { u64 d[MAXN]; u64 label; int A; } deckrec;
static int cmpdeck(const void *a, const void *b) {
  const deckrec *x = a, *y = b;
  for (int i = 0; i < n; i++) if (x->d[i] != y->d[i]) return x->d[i] < y->d[i] ? -1 : 1;
  return (x->label > y->label) - (x->label < y->label);
}
static int cmpu64(const void *a, const void *b) { u64 x = *(const u64*)a, y = *(const u64*)b; return (x > y) - (x < y); }

int main(int argc, char **argv) {
  n = atoi(argv[1]);
  int mod = argc > 2 ? atoi(argv[2]) : 1, rem = argc > 3 ? atoi(argv[3]) : 0;
  int ng; u32 *graphs = gen_graphs(n, &ng);
  fprintf(stderr, "n=%d graphs=%d\n", n, ng);
  autcap = 1024; auts = malloc(sizeof(*auts) * autcap);
  unsigned char *visited = NULL; size_t viscap = 0;
  u64 tot_iso = 0, tot_classes = 0, tot_nonrec = 0, tot_pairs = 0;
  int hS[80640]; int hidx[80640]; int nh;
  u64 label[1 << MAXN];
  deckrec recs[1 << MAXN];
  for (int gi = 0; gi < ng; gi++) {
    if (gi % mod != rem) continue;
    decode(n, graphs[gi], adj);
    m = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++)
      if (adj[i] >> j & 1) { eu[m] = i; ev[m] = j; eidx[i][j] = eidx[j][i] = m; m++; }
    for (int A = 0; A < (1 << n); A++) {
      u64 c = 0;
      for (int e = 0; e < m; e++) if (((A >> eu[e]) ^ (A >> ev[e])) & 1) c |= 1ull << e;
      cut[A] = c;
    }
    /* spanning forest by BFS */
    int seen[MAXN] = {0}, istree[MAXM] = {0}, q = 0;
    for (int r = 0; r < n; r++) if (!seen[r]) {
      seen[r] = 1; isroot[r] = 1; bfsorder[q++] = r;
      for (int h = q - 1; h < q; h++) {
        int v = bfsorder[h];
        for (int w = 0; w < n; w++) if ((adj[v] >> w & 1) && !seen[w]) {
          seen[w] = 1; isroot[w] = 0; par[w] = v; pe[w] = eidx[v][w]; istree[pe[w]] = 1;
          bfsorder[q++] = w;
        }
      }
    }
    k_nt = 0;
    for (int e = 0; e < m; e++) if (!istree[e]) ntpos[k_nt++] = e;
    naut = 0; memset(aused, 0, sizeof aused); aut_rec(0);
    for (int a = 0; a < naut; a++)
      for (int e = 0; e < m; e++) eperm_buf[a][e] = eidx[auts[a][eu[e]]][auts[a][ev[e]]];
    size_t nclass = (size_t)1 << k_nt;
    if (nclass > viscap) { free(visited); visited = malloc(nclass); viscap = nclass; }
    memset(visited, 0, nclass);
    for (u32 x = 0; x < nclass; x++) {
      if (visited[x]) continue;
      u64 sigma = scatter(x);
      nh = 0;
      for (int ae = 0; ae < 2 * naut; ae++) {
        int a = ae >> 1; u64 neg = (ae & 1) ? FULLMASK : 0;
        int S; u64 t = norm(permute(sigma, eperm_buf[a]) ^ neg, &S);
        u32 y = gather(t);
        visited[y] = 1;
        (void)S;
        /* independent stabilizer test: g(sigma) XOR sigma must be a cut (brute force over all A) */
        { u64 d = permute(sigma, eperm_buf[a]) ^ neg ^ sigma; int isc = 0;
          for (int A = 0; A < (1 << n) && !isc; A++) if (cut[A] == d) isc = 1;
          if (isc != (y == x)) { fprintf(stderr, "BUG: stabilizer mismatch\n"); exit(1); }
          if (isc) { hS[nh] = (int)(ae & 1); hidx[nh] = a; nh++; } }
      }
      tot_classes++;
      /* labels */
      for (int A = 0; A < (1 << n); A++) {
        u64 best = ~0ull;
        for (int h = 0; h < nh; h++) {
          u64 l = permute(sigma ^ cut[A], eperm_buf[hidx[h]]) ^ (hS[h] ? FULLMASK : 0);
          if (l < best) best = l;
        }
        label[A] = best;
      }
      /* decks, one record per distinct label */
      int nr = 0;
      for (int A = 0; A < (1 << n); A++) {
        deckrec r;
        for (int v = 0; v < n; v++) r.d[v] = label[A ^ (1 << v)];
        qsort(r.d, n, sizeof(u64), cmpu64);
        r.label = label[A]; r.A = A;
        recs[nr++] = r;
      }
      qsort(recs, nr, sizeof(deckrec), cmpdeck);
      /* dedupe by label, checking deck consistency */
      int u = 0;
      for (int i = 0; i < nr; i++) {
        if (u > 0 && recs[u - 1].label == recs[i].label) {
          if (memcmp(recs[u - 1].d, recs[i].d, sizeof(u64) * n)) { fprintf(stderr, "BUG: inconsistent deck\n"); return 1; }
          continue;
        }
        /* a same label might be non-adjacent after sort only if decks differ -> bug check */
        recs[u++] = recs[i];
      }
      /* verify labels unique (decks consistent) */
      { u64 ls[1 << MAXN]; for (int i = 0; i < u; i++) ls[i] = recs[i].label;
        qsort(ls, u, sizeof(u64), cmpu64);
        for (int i = 1; i < u; i++) if (ls[i] == ls[i - 1]) { fprintf(stderr, "BUG: label with two decks\n"); return 1; } }
      tot_iso += u;
      for (int i = 0; i < u;) {
        int j = i + 1;
        while (j < u && !memcmp(recs[j].d, recs[i].d, sizeof(u64) * n)) j++;
        if (j - i > 1) {
          tot_nonrec += j - i; tot_pairs++;
          printf("COLLISION graph=%u m=%d |Aut|=%d |H|=%d sigma=%llx group=%d :", graphs[gi], m, naut, nh,
                 (unsigned long long)sigma, j - i);
          for (int t = i; t < j; t++) printf(" A=%d label=%llx", recs[t].A, (unsigned long long)recs[t].label);
          printf("\n"); fflush(stdout);
        }
        i = j;
      }
    }
  }
  printf("DONE n=%d mod=%d rem=%d graphs=%d switching_classes_up_to_iso=%llu signed_graphs_up_to_iso=%llu nonreconstructible_iso_classes=%llu collision_groups=%llu\n",
         n, mod, rem, ng, (unsigned long long)tot_classes, (unsigned long long)tot_iso,
         (unsigned long long)tot_nonrec, (unsigned long long)tot_pairs);
  return 0;
}
