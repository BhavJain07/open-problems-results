/* Independent checker for the Cayley sweep.
 * Input: group table, killer file (lines "KILLER a b c").
 * Claim checked: for EVERY orientation vector s in {0,1}^m there is a listed killer
 * {e,a,b,c} that is not dominated in T(D_s).  Optionally (argv[3]=="found") verifies
 * a single D given on stdin instead.
 *
 * Formulation used here (different from the sweep): pair index p(g) and sign sg(g):
 * g in D_s  iff  bit p(g) of s equals sg(g)  (sg = 0 for the representative g < g^{-1},
 * 1 for the other one).  Vertex y dominates X = {e,a,b,c} iff y x ... precisely iff
 * y -> x for all x in X iff y^{-1} x in D for all x in X.  That is a conjunction of four
 * literal constraints on s, encoded as (mask, val); y is a dominator iff (s & mask) == val.
 * Constraints with contradictory literals or y in X are discarded (never satisfiable /
 * not allowed; y in X makes y^{-1}y = e not in D anyway).
 * s ranges over 0..2^m-1 in plain counting order, split as [lo, hi) of the top P bits. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 128
int n, m, T[MAXN][MAXN], inv[MAXN], pidx[MAXN], sgn[MAXN];
typedef struct { int cnt; uint64_t mask[MAXN], val[MAXN]; } Kil;
int main(int argc, char **argv) {
  FILE *f = fopen(argv[1], "r"); if (!f) return 1;
  if (fscanf(f, "%d", &n) != 1) return 1;
  for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (fscanf(f, "%d", &T[x][y]) != 1) return 1;
  fclose(f);
  /* independent re-verification of group axioms needed for vertex-transitivity */
  for (int x = 0; x < n; x++) if (T[0][x] != x || T[x][0] != x) { puts("BAD identity"); return 1; }
  for (int a = 0; a < n; a++) for (int b = 0; b < n; b++) for (int c = 0; c < n; c++)
    if (T[T[a][b]][c] != T[a][T[b][c]]) { puts("BAD assoc"); return 1; }
  for (int x = 0; x < n; x++) { inv[x] = -1; for (int y = 0; y < n; y++) if (T[x][y] == 0) inv[x] = y; if (inv[x] < 0) { puts("BAD inv"); return 1; } }
  m = 0;
  for (int g = 1; g < n; g++) { if (inv[g] == g) { puts("BAD involution"); return 1; }
    if (g < inv[g]) { pidx[g] = m; sgn[g] = 0; pidx[inv[g]] = m; sgn[inv[g]] = 1; m++; } }
  int P = atoi(argv[3]); uint64_t lo = strtoull(argv[4], 0, 10), hi = strtoull(argv[5], 0, 10);
  /* read killers */
  FILE *kf = fopen(argv[2], "r"); char line[256]; int cap = 1024, nk = 0;
  Kil *K = malloc(sizeof(Kil) * cap);
  while (fgets(line, sizeof line, kf)) {
    int X[4]; X[0] = 0;
    if (sscanf(line, "KILLER %d %d %d", &X[1], &X[2], &X[3]) != 3) continue;
    if (X[1] <= 0 || X[2] <= 0 || X[3] <= 0 || X[1] >= n || X[2] >= n || X[3] >= n || X[1] == X[2] || X[1] == X[3] || X[2] == X[3]) { puts("BAD killer"); return 1; }
    if (nk == cap) { cap *= 2; K = realloc(K, sizeof(Kil) * cap); }
    Kil *k = &K[nk]; k->cnt = 0;
    for (int y = 0; y < n; y++) {
      if (y == X[0] || y == X[1] || y == X[2] || y == X[3]) continue;
      uint64_t mk = 0, vl = 0; int ok = 1;
      for (int i = 0; i < 4; i++) {
        int g = T[inv[y]][X[i]]; /* need g in D */
        uint64_t b = 1ULL << pidx[g], v = sgn[g] ? b : 0;
        if ((mk & b) && ((vl & b) != v)) { ok = 0; break; }
        mk |= b; vl |= v;
      }
      if (ok) { k->mask[k->cnt] = mk; k->val[k->cnt] = vl; k->cnt++; }
    }
    nk++;
  }
  fclose(kf);
  printf("n=%d m=%d killers=%d prefixes P=%d [%llu,%llu)\n", n, m, nk, P, (unsigned long long)lo, (unsigned long long)hi);
  int *ord = malloc(sizeof(int) * nk); for (int i = 0; i < nk; i++) ord[i] = i;
  int L = m - P; long long checked = 0;
  for (uint64_t pre = lo; pre < hi; pre++) {
    for (uint64_t low = 0; low < (1ULL << L); low++) {
      uint64_t s = (pre << L) | low; int killed = 0;
      for (int j = 0; j < nk && !killed; j++) {
        Kil *k = &K[ord[j]]; int dom = 0;
        for (int t = 0; t < k->cnt; t++) if ((s & k->mask[t]) == k->val[t]) { dom = 1; break; }
        if (!dom) { killed = 1; if (j) { int h = j / 2, u = ord[h]; ord[h] = ord[j]; ord[j] = u; } }
      }
      if (!killed) { printf("NOT KILLED s=%llu\n", (unsigned long long)s); return 2; }
      checked++;
    }
  }
  printf("OK all %lld orientations killed\n", checked);
  return 0;
}
