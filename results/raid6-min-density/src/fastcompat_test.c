// Tests the combinatorial invertibility criterion for (P_u + e_u) + (P_v + e_v) against GF(2) rank.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int W;
static int rank_full(uint32_t *m) {
  for (int col = 0; col < W; col++) { uint32_t bit = 1u << col; int p = -1;
    for (int i = col; i < W; i++) if (m[i] & bit) { p = i; break; }
    if (p < 0) return 0; uint32_t t = m[p]; m[p] = m[col]; m[col] = t;
    for (int i = col + 1; i < W; i++) if (m[i] & bit) m[i] ^= t; }
  return 1;
}
// criterion
static int crit(const int *tu, const int *tv, int ru, int cu, int rv, int cv) {
  if (ru == rv || cu == cv) return 0;
  int tvinv[32], tuinv[32], cyc[32], pos[32], ncyc = 0;
  for (int a = 0; a < W; a++) { tvinv[tv[a]] = a; tuinv[tu[a]] = a; cyc[a] = -1; }
  for (int a = 0; a < W; a++) if (cyc[a] < 0) {
    int x = a, i = 0; do { cyc[x] = ncyc; pos[x] = i++; x = tvinv[tu[x]]; } while (x != a);
    if (++ncyc > 2) return 0;
  }
  if (ncyc == 2) {
    return cyc[ru] != cyc[rv] && cyc[tuinv[cu]] != cyc[tuinv[cv]];
  }
  int p = pos[ru], q = pos[rv];
  int len = (q - p + W) % W;
  int su = pos[tuinv[cu]], sv = pos[tuinv[cv]];
  int inu = (su - p + W) % W < len, inv = (sv - p + W) % W < len;
  return inu != inv;
}
static void randperm(int *p) { for (int i = 0; i < W; i++) p[i] = i; for (int i = W - 1; i > 0; i--) { int j = rand() % (i + 1); int t = p[i]; p[i] = p[j]; p[j] = t; } }
int main() {
  srand(1); long long bad = 0, tot = 0, inv = 0;
  for (W = 3; W <= 16; W++) for (int it = 0; it < 300000; it++) {
    int tu[32], tv[32]; randperm(tu); randperm(tv);
    if (rand() % 2) { for (int i=0;i<W;i++) tv[i]=tu[i]; int a=rand()%W,b=rand()%W; int t=tv[a]; tv[a]=tv[b]; tv[b]=t; }
    int ru = rand() % W, cu = rand() % W, rv = rand() % W, cv = rand() % W;
    if (tu[ru] == cu || tv[rv] == cv) continue;
    uint32_t m[32]; for (int a = 0; a < W; a++) m[a] = (1u << tu[a]) ^ (1u << tv[a]);
    m[ru] ^= 1u << cu; m[rv] ^= 1u << cv;
    int r = rank_full(m), c = crit(tu, tv, ru, cu, rv, cv);
    tot++; inv += r; if (r != c) bad++;
  }
  printf("tested %lld, invertible %lld, mismatches %lld\n", tot, inv, bad);
}
