// Hub-gadget search on arc-transitive Cayley graphs of permutation groups.
// Base H = Cay(Gamma, S), S = {g^i s g^-i} (orbit of s under conjugation by g), closed under inverses.
// Each x in Gamma -> d ports (x,i) (arc x -> x s_i) + r hubs adjacent to all ports at x.
// Port graph: (x,i) ~ (x,i+delta), delta in Dmask (bits for delta = 1..d/2).
// External edges: (x,i) ~ (x s_i, i+k) where s_{i+k} = s_i^{-1}.
// Conjugation by g and left translations act transitively on ports (and on hubs).
// usage: cayleygad family param dmin dmax rmin rmax samples seed
//   family: psl p | pgl p | agl p | sym n | alt n
#include "graph.h"
#include <time.h>

#define MAXDEG 32
static int DEG;                 // permutation degree
static int ORD;                 // group order
static unsigned char *EL;       // elements, ORD x DEG
static int HSIZE; static int *HT;

static uint64_t hperm(const unsigned char *p) { uint64_t h = 1469598103934665603ULL; for (int i = 0; i < DEG; i++) { h ^= p[i]; h *= 1099511628211ULL; } return h; }
static int lookup(const unsigned char *p) {
  uint64_t h = hperm(p) & (HSIZE-1);
  while (HT[h] >= 0) { if (!memcmp(EL + (size_t)HT[h]*DEG, p, DEG)) return HT[h]; h = (h+1) & (HSIZE-1); }
  return -1;
}
static void insert(int idx) {
  uint64_t h = hperm(EL + (size_t)idx*DEG) & (HSIZE-1);
  while (HT[h] >= 0) h = (h+1) & (HSIZE-1);
  HT[h] = idx;
}
// (p*q)(x) = q(p(x)) : apply p then q  (right action)
static void pmul(const unsigned char *p, const unsigned char *q, unsigned char *out) { for (int i = 0; i < DEG; i++) out[i] = q[p[i]]; }
static void pinv(const unsigned char *p, unsigned char *out) { for (int i = 0; i < DEG; i++) out[p[i]] = i; }

static int gen_group(unsigned char gens[][MAXDEG], int ngens, int maxord) {
  int cap = 1024; EL = malloc((size_t)cap*DEG);
  HSIZE = 1; while (HSIZE < 4*maxord) HSIZE <<= 1;
  HT = malloc(sizeof(int)*HSIZE); for (int i = 0; i < HSIZE; i++) HT[i] = -1;
  for (int i = 0; i < DEG; i++) EL[i] = i;
  ORD = 1; insert(0);
  unsigned char tmp[MAXDEG];
  for (int h = 0; h < ORD; h++) {
    for (int j = 0; j < ngens; j++) {
      pmul(EL + (size_t)h*DEG, gens[j], tmp);
      if (lookup(tmp) < 0) {
        if (ORD >= maxord) return -1;
        if (ORD == cap) { cap *= 2; EL = realloc(EL, (size_t)cap*DEG); }
        memcpy(EL + (size_t)ORD*DEG, tmp, DEG); insert(ORD); ORD++;
      }
    }
  }
  return ORD;
}

static int modinv(int a, int p) { for (int x = 1; x < p; x++) if (a*x % p == 1) return x; return -1; }

static unsigned long long rng = 88172645463325252ULL;
static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

int main(int argc, char **argv) {
  const char *fam = argv[1]; int par = atoi(argv[2]);
  int dmin = atoi(argv[3]), dmax = atoi(argv[4]), rmin = atoi(argv[5]), rmax = atoi(argv[6]);
  int samples = atoi(argv[7]); rng ^= (unsigned long long)atoll(argv[8]) * 2654435761ULL; if (!rng) rng = 1;
  int maxn = argc > 9 ? atoi(argv[9]) : 30000; int mingirth = argc > 10 ? atoi(argv[10]) : 0;
  unsigned char gens[4][MAXDEG]; int ngens = 0;
  if (!strcmp(fam, "psl") || !strcmp(fam, "pgl")) {
    int p = par; DEG = p+1; // points 0..p-1, inf = p
    for (int z = 0; z <= p; z++) gens[0][z] = z == p ? p : (z+1)%p;              // z+1
    for (int z = 0; z <= p; z++) gens[1][z] = z == p ? 0 : (z == 0 ? p : (p - modinv(z,p))%p); // -1/z
    ngens = 2;
    if (!strcmp(fam, "pgl")) { int a = 0; for (int c = 2; c < p; c++) { int o = 1, x = c; while (x != 1) { x = x*c%p; o++; } if (o == p-1) { a = c; break; } }
      for (int z = 0; z <= p; z++) gens[2][z] = z == p ? p : a*z%p; ngens = 3; }
  } else if (!strcmp(fam, "agl")) {
    int p = par; DEG = p; int a = 0; for (int c = 2; c < p; c++) { int o = 1, x = c; while (x != 1) { x = x*c%p; o++; } if (o == p-1) { a = c; break; } }
    for (int z = 0; z < p; z++) gens[0][z] = (z+1)%p;
    for (int z = 0; z < p; z++) gens[1][z] = a*z%p; ngens = 2;
  } else if (!strcmp(fam, "sym") || !strcmp(fam, "alt")) {
    int n = par; DEG = n;
    if (!strcmp(fam, "sym")) { for (int z = 0; z < n; z++) gens[0][z] = (z+1)%n; for (int z = 0; z < n; z++) gens[1][z] = z; gens[1][0] = 1; gens[1][1] = 0; }
    else { for (int z = 0; z < n; z++) gens[0][z] = z; gens[0][0]=1; gens[0][1]=2; gens[0][2]=0; // (012)
           // (1..n-1) or (0..n-1) cycle depending on parity: use (2 3 ... n-1) etc. simple: 3-cycles (0 1 k)
           for (int z = 0; z < n; z++) gens[1][z] = z;
           if (n % 2) { for (int z = 0; z < n; z++) gens[1][z] = (z+1)%n; } else { for (int z = 1; z < n; z++) gens[1][z] = z == n-1 ? 1 : z+1; gens[1][0] = 0; }
         }
    ngens = 2;
  }
  if (gen_group(gens, ngens, 200000) < 0) { fprintf(stderr, "group too big\n"); return 1; }
  fprintf(stderr, "%s %d order %d\n", fam, par, ORD);
  // seen fingerprints
  int nseen = 0; static long long seen[100000][3];
  unsigned char g[MAXDEG], gi[MAXDEG], t1[MAXDEG], t2[MAXDEG];
  int Sidx[64];
  for (int smp = 0; smp < samples; smp++) {
    int gi_ = xr() % ORD, si = xr() % ORD; if (si == 0) continue;
    memcpy(g, EL + (size_t)gi_*DEG, DEG); pinv(g, gi);
    int d = 0; int cur = si;
    while (1) {
      Sidx[d++] = cur; if (d > dmax) break;
      // next = g^-1 * cur * g in right-action convention: conj
      pmul(gi, EL + (size_t)cur*DEG, t1); pmul(t1, g, t2); cur = lookup(t2);
      if (cur == si) break;
    }
    if (d < dmin || d > dmax) continue;
    // inverse of s
    pinv(EL + (size_t)si*DEG, t1); int sinv = lookup(t1); int k = -1;
    for (int i = 0; i < d; i++) if (Sidx[i] == sinv) { k = i; break; }
    if (k < 0) continue;
    // right multiplication table
    int *R = malloc(sizeof(int)*(size_t)ORD*d);
    for (int x = 0; x < ORD; x++) for (int i = 0; i < d; i++) { pmul(EL + (size_t)x*DEG, EL + (size_t)Sidx[i]*DEG, t1); R[(size_t)x*d+i] = lookup(t1); }
    // connectivity of Cayley graph
    { int *vis = calloc(ORD, sizeof(int)), *q = malloc(sizeof(int)*ORD); int h = 0, t = 0; q[t++] = 0; vis[0] = 1;
      while (h < t) { int x = q[h++]; for (int i = 0; i < d; i++) { int y = R[(size_t)x*d+i]; if (!vis[y]) { vis[y] = 1; q[t++] = y; } } }
      free(vis); free(q); if (t != ORD) { free(R); continue; } }
    int girth = 1000;
    { int *dd = malloc(sizeof(int)*ORD), *par = malloc(sizeof(int)*ORD), *q = malloc(sizeof(int)*ORD); for (int x = 0; x < ORD; x++) dd[x] = -1;
      int h = 0, t = 0; q[t++] = 0; dd[0] = 0; par[0] = -1;
      while (h < t) { int x = q[h++]; for (int i = 0; i < d; i++) { int y = R[(size_t)x*d+i]; if (dd[y] < 0) { dd[y] = dd[x]+1; par[y] = x; q[t++] = y; } else if (y != par[x] && !(par[y] == x)) { int c = dd[x]+dd[y]+1; if (c < girth) girth = c; } } }
      free(dd); free(par); free(q); }
    if (girth < mingirth) { free(R); continue; }
    for (int r = rmin; r <= rmax; r++) for (int Dm = 0; Dm < (1 << (d/2)); Dm++) {
      if (r == 0 && Dm == 0) continue;
      int B = d + r, n = ORD*B; if (n > maxn) continue;
      EdgeList e; el_init(&e, n);
      for (int x = 0; x < ORD; x++) for (int i = 0; i < d; i++) {
        int y = R[(size_t)x*d+i], j = (i + k) % d;
        el_add(&e, x*B+i, y*B+j);
        for (int dl = 1; dl <= d/2; dl++) if (Dm >> (dl-1) & 1) el_add(&e, x*B+i, x*B+(i+dl)%d);
        for (int t = 0; t < r; t++) el_add(&e, x*B+i, x*B+d+t);
      }
      Graph G = g_build(&e); el_free(&e);
      int *dist = malloc(sizeof(int)*n), *queue = malloc(sizeof(int)*n);
      int64_t Tp = bfs_sum(&G, 0, -1, dist, queue);
      int64_t Th = r ? bfs_sum(&G, d, -1, dist, queue) : 0;
      int dup = 0;
      for (int q = 0; q < nseen; q++) if (seen[q][0] == n && seen[q][1] == Tp && seen[q][2] == Th*1000+Dm) { dup = 1; break; }
      if (!dup && nseen < 100000) { seen[nseen][0] = n; seen[nseen][1] = Tp; seen[nseen][2] = Th*1000+Dm; nseen++; }
      if (dup) { g_free(&G); free(dist); free(queue); continue; }
      int64_t W = ((int64_t)ORD*d*Tp + (int64_t)ORD*r*Th)/2;
      int64_t Wp = wiener(&G, 0, dist, queue);
      long long dp = Wp < 0 ? 999999999LL : (long long)(W - Wp);
      printf("girth<=%d %s %d ord=%d d=%d k=%d r=%d D=%d n=%d g=%d s=%d W=%lld Tp=%lld Th=%lld dport=%lld\n", girth, fam, par, ORD, d, k, r, Dm, n, gi_, si, (long long)W, (long long)Tp, (long long)Th, dp);
      fflush(stdout);
      g_free(&G); free(dist); free(queue);
    }
    free(R);
  }
  return 0;
}
