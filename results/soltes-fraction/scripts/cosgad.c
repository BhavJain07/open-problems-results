// Coset-gadget lottery.  Gamma = <k, t> (k of order d, t an involution, <k> ∩ t<k>t = 1).
// Ports = elements of Gamma; port g ~ g t (external edge), g ~ g k^j for j in D (port graph Cay(Z_d, D));
// one hub per left coset g<k>, adjacent to its d ports (r hubs per coset).
// Left multiplication by Gamma is a group of automorphisms acting regularly on ports, transitively on hubs:
// the Soltes condition for ports is a single equation.
// usage: cosgad family param d r samples seed maxorder [mingirthH]
#include "graph.h"
#define MAXDEG 40
static int DEG, ORD; static unsigned char *EL; static int HSIZE; static int *HT;
static uint64_t hperm(const unsigned char *p) { uint64_t h = 1469598103934665603ULL; for (int i = 0; i < DEG; i++) { h ^= p[i]; h *= 1099511628211ULL; } return h; }
static int lookup(const unsigned char *p) { uint64_t h = hperm(p) & (HSIZE-1); while (HT[h] >= 0) { if (!memcmp(EL + (size_t)HT[h]*DEG, p, DEG)) return HT[h]; h = (h+1) & (HSIZE-1); } return -1; }
static void insert(int idx) { uint64_t h = hperm(EL + (size_t)idx*DEG) & (HSIZE-1); while (HT[h] >= 0) h = (h+1) & (HSIZE-1); HT[h] = idx; }
static void pmul(const unsigned char *p, const unsigned char *q, unsigned char *out) { for (int i = 0; i < DEG; i++) out[i] = q[p[i]]; }
static int cap_el = 0;
static int gen_group(unsigned char gens[][MAXDEG], int ngens, int maxord) {
  if (!EL) { cap_el = 1024; EL = malloc((size_t)cap_el*DEG); }
  int hs = 1; while (hs < 4*maxord) hs <<= 1;
  if (hs != HSIZE) { free(HT); HSIZE = hs; HT = malloc(sizeof(int)*HSIZE); }
  for (int i = 0; i < HSIZE; i++) HT[i] = -1;
  for (int i = 0; i < DEG; i++) EL[i] = i;
  ORD = 1; insert(0); unsigned char tmp[MAXDEG];
  for (int h = 0; h < ORD; h++) for (int j = 0; j < ngens; j++) {
    pmul(EL + (size_t)h*DEG, gens[j], tmp);
    if (lookup(tmp) < 0) { if (ORD >= maxord) return -1;
      if (ORD == cap_el) { cap_el *= 2; EL = realloc(EL, (size_t)cap_el*DEG); }
      memcpy(EL + (size_t)ORD*DEG, tmp, DEG); insert(ORD); ORD++; }
  }
  return ORD;
}
static int modinv(int a, int p) { for (int x = 1; x < p; x++) if (a*x % p == 1) return x; return -1; }
static unsigned long long rng = 88172645463325252ULL;
static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static int porder(const unsigned char *p) { unsigned char a[MAXDEG], b[MAXDEG]; memcpy(a, p, DEG); int o = 1;
  while (1) { int id = 1; for (int i = 0; i < DEG; i++) if (a[i] != i) { id = 0; break; } if (id) return o; pmul(a, p, b); memcpy(a, b, DEG); o++; if (o > 1000) return -1; } }

int main(int argc, char **argv) {
  const char *fam = argv[1]; int par = atoi(argv[2]); int d = atoi(argv[3]); int r = atoi(argv[4]);
  int samples = atoi(argv[5]); rng ^= (unsigned long long)atoll(argv[6]) * 2654435761ULL; int maxord = atoi(argv[7]);
  int mingirth = argc > 8 ? atoi(argv[8]) : 0;
  unsigned char gens[4][MAXDEG]; int ngens = 0;
  if (!strcmp(fam, "psl") || !strcmp(fam, "pgl")) {
    int p = par; DEG = p+1;
    for (int z = 0; z <= p; z++) gens[0][z] = z == p ? p : (z+1)%p;
    for (int z = 0; z <= p; z++) gens[1][z] = z == p ? 0 : (z == 0 ? p : (p - modinv(z,p))%p);
    ngens = 2;
    if (!strcmp(fam, "pgl")) { int a = 0; for (int c = 2; c < p; c++) { int o = 1, x = c; while (x != 1) { x = x*c%p; o++; } if (o == p-1) { a = c; break; } }
      for (int z = 0; z <= p; z++) gens[2][z] = z == p ? p : a*z%p; ngens = 3; }
  } else if (!strcmp(fam, "sym")) { int n = par; DEG = n; for (int z = 0; z < n; z++) gens[0][z] = (z+1)%n; for (int z = 0; z < n; z++) gens[1][z] = z; gens[1][0] = 1; gens[1][1] = 0; ngens = 2; }
  else if (!strcmp(fam, "alt")) { int n = par; DEG = n; for (int z = 0; z < n; z++) gens[0][z] = z; gens[0][0]=1; gens[0][1]=2; gens[0][2]=0;
    if (n % 2) { for (int z = 0; z < n; z++) gens[1][z] = (z+1)%n; } else { gens[1][0] = 0; for (int z = 1; z < n; z++) gens[1][z] = z == n-1 ? 1 : z+1; } ngens = 2; }
  else if (!strcmp(fam, "agl")) { int p = par; DEG = p; int a = 0; for (int c = 2; c < p; c++) { int o = 1, x = c; while (x != 1) { x = x*c%p; o++; } if (o == p-1) { a = c; break; } }
    for (int z = 0; z < p; z++) gens[0][z] = (z+1)%p; for (int z = 0; z < p; z++) gens[1][z] = a*z%p; ngens = 2; }
  int full = gen_group(gens, ngens, 400000); if (full < 0) { fprintf(stderr, "too big\n"); return 1; }
  fprintf(stderr, "%s %d order %d\n", fam, par, full);
  // collect elements of order d and involutions of the full group
  unsigned char *FULL = malloc((size_t)full*DEG); memcpy(FULL, EL, (size_t)full*DEG);
  int *ordd = malloc(sizeof(int)*full), nk = 0, *invs = malloc(sizeof(int)*full), nt = 0;
  for (int i = 1; i < full; i++) { int o = porder(FULL + (size_t)i*DEG); if (o == d) ordd[nk++] = i; if (o == 2) invs[nt++] = i; }
  fprintf(stderr, "elements of order %d: %d, involutions: %d\n", d, nk, nt);
  if (!nk || !nt) return 0;
  static long long seen[200000][2]; int nseen = 0;
  unsigned char kk[MAXDEG], tt[MAXDEG], tmp[MAXDEG], tmp2[MAXDEG];
  for (int smp = 0; smp < samples; smp++) {
    memcpy(kk, FULL + (size_t)ordd[xr()%nk]*DEG, DEG); memcpy(tt, FULL + (size_t)invs[xr()%nt]*DEG, DEG);
    unsigned char g2[2][MAXDEG]; memcpy(g2[0], kk, DEG); memcpy(g2[1], tt, DEG);
    if (gen_group(g2, 2, maxord) < 0) continue;
    int G = ORD; if (G % d) continue;
    // indices: right mult tables by k and t
    int *Rk = malloc(sizeof(int)*G), *Rt = malloc(sizeof(int)*G);
    for (int x = 0; x < G; x++) { pmul(EL + (size_t)x*DEG, kk, tmp); Rk[x] = lookup(tmp); pmul(EL + (size_t)x*DEG, tt, tmp); Rt[x] = lookup(tmp); }
    // K ∩ tKt = 1 : t k^i t != k^j for i,j != 0 ; equivalently identity's external neighbour's block meets... check via blocks
    int *blk = malloc(sizeof(int)*G); for (int x = 0; x < G; x++) blk[x] = -1; int nb = 0;
    for (int x = 0; x < G; x++) if (blk[x] < 0) { int y = x; do { blk[y] = nb; y = Rk[y]; } while (y != x); nb++; }
    // simple H: block of x and block of x t; require no two ports of a block go to the same block, and no internal t-edge
    int ok = 1;
    { int *stamp = malloc(sizeof(int)*nb), *done = calloc(nb, sizeof(int)); for (int b = 0; b < nb; b++) stamp[b] = -1;
      for (int x = 0; x < G && ok; x++) { if (blk[Rt[x]] == blk[x]) ok = 0; }
      for (int x = 0; x < G && ok; x++) { int bx = blk[x]; if (done[bx]) continue; done[bx] = 1;
        int z = x; do { int bb = blk[Rt[z]]; if (stamp[bb] == bx) { ok = 0; break; } stamp[bb] = bx; z = Rk[z]; } while (z != x); }
      free(stamp); free(done); }
    if (!ok) { free(Rk); free(Rt); free(blk); continue; }
    // girth of H (block graph) from block 0
    int girthH = 1000;
    { int *dd = malloc(sizeof(int)*nb), *par = malloc(sizeof(int)*nb), *q = malloc(sizeof(int)*nb), *rep = malloc(sizeof(int)*nb);
      for (int x = 0; x < G; x++) rep[blk[x]] = x;
      for (int b = 0; b < nb; b++) dd[b] = -1; int h = 0, t = 0; q[t++] = 0; dd[0] = 0; par[0] = -1;
      while (h < t) { int b = q[h++]; int x = rep[b]; int z = x; do { int c = blk[Rt[z]]; if (dd[c] < 0) { dd[c] = dd[b]+1; par[c] = b; q[t++] = c; } else if (c != par[b]) { int cyc = dd[b]+dd[c]+1; if (cyc < girthH) girthH = cyc; } z = Rk[z]; } while (z != x); }
      free(dd); free(par); free(q); free(rep); }
    if (girthH < mingirth) { free(Rk); free(Rt); free(blk); continue; }
    for (int Dm = 0; Dm < (1 << (d/2)); Dm++) {
      int n = G + r*nb;
      EdgeList e; el_init(&e, n);
      for (int x = 0; x < G; x++) {
        if (x < Rt[x]) el_add(&e, x, Rt[x]);
        int y = x; for (int j = 1; j <= d/2; j++) { y = Rk[y]; if (Dm >> (j-1) & 1) el_add(&e, x, y); }
        for (int t = 0; t < r; t++) el_add(&e, x, G + blk[x]*r + t);
      }
      Graph Gr = g_build(&e); el_free(&e);
      int *dist = malloc(sizeof(int)*n), *queue = malloc(sizeof(int)*n);
      int64_t Tp = bfs_sum(&Gr, 0, -1, dist, queue);
      if (Tp < 0) { g_free(&Gr); free(dist); free(queue); continue; }
      int64_t Th = r ? bfs_sum(&Gr, G, -1, dist, queue) : 0;
      int dup = 0; for (int q = 0; q < nseen; q++) if (seen[q][0] == ((long long)n << 20 | Dm) && seen[q][1] == Tp*100000 + Th) { dup = 1; break; }
      if (dup) { g_free(&Gr); free(dist); free(queue); continue; }
      if (nseen < 200000) { seen[nseen][0] = (long long)n << 20 | Dm; seen[nseen][1] = Tp*100000 + Th; nseen++; }
      int64_t W = ((int64_t)G*Tp + (int64_t)r*nb*Th)/2;
      int64_t Wp = wiener(&Gr, 0, dist, queue);
      long long dp = Wp < 0 ? 999999999LL : (long long)(W - Wp);
      printf("%s %d |G|=%d d=%d r=%d D=%d girthH=%d n=%d W=%lld Tp=%lld Th=%lld dport=%lld\n", fam, par, G, d, r, Dm, girthH, n, (long long)W, (long long)Tp, (long long)Th, dp);
      if (dp == 0) { printf("ZERO k="); for (int i = 0; i < DEG; i++) printf("%d,", kk[i]); printf(" t="); for (int i = 0; i < DEG; i++) printf("%d,", tt[i]); printf("\n"); }
      fflush(stdout);
      g_free(&Gr); free(dist); free(queue);
    }
    free(Rk); free(Rt); free(blk);
  }
  return 0;
}
