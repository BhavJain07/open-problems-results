/* Exhaustive sweep of Cayley tournaments on a group G of odd order n <= 128
 * for Schutte's property S_4 (every 4-set dominated by a vertex outside it).
 *
 * Tournament T(D): x -> y iff x^{-1} y in D, where D contains exactly one element of
 * each pair {g, g^{-1}}, g != e.  In-neighbourhood of x is x D^{-1}.  T(D) is vertex
 * transitive (left multiplication), so S_4 holds iff every 4-set {e,a,b,c} has a
 * dominator, i.e. D^{-1} & In[a] & In[b] & In[c] != 0 (a dominator is never in the set).
 *
 * Enumeration: all 2^m orientations (m = (n-1)/2) in Gray-code order, optionally
 * restricted to prefixes of the top bits for splitting.  Each orientation is tested
 * against a cache of "killer" triples (a,b,c); on cache miss a full check over all
 * triples is performed, and a new killer is appended (and printed: KILLER a b c).
 * Any orientation surviving the full check is printed as FOUND.
 *
 * usage: cayley_sweep table.tbl [P lo hi]   (top P bits take prefix values in [lo,hi))
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
#define MAXN 128
static int n, m, T[MAXN][MAXN], inv[MAXN], rep[MAXN];
static u128 In[MAXN], flip[MAXN][MAXN]; /* flip[i][x]: bits toggled in In[x] when pair i flips */
static int (*K)[3]; static long nK = 0, capK = 0;
static long long fullchecks = 0;
#define BIT(i) (((u128)1) << (i))

static void addK(int a, int b, int c) {
  if (nK == capK) { capK = capK ? 2 * capK : 1024; K = realloc(K, sizeof(*K) * capK); }
  K[nK][0] = a; K[nK][1] = b; K[nK][2] = c; nK++;
  printf("KILLER %d %d %d\n", a, b, c);
}
/* build In[] from scratch for orientation bits s (bit i set: inv[rep[i]] in D, else rep[i]) */
static void build(uint64_t s) {
  for (int x = 0; x < n; x++) In[x] = 0;
  for (int i = 0; i < m; i++) {
    int d = ((s >> i) & 1) ? inv[rep[i]] : rep[i]; /* d in D, so d^{-1} in D^{-1} */
    int di = inv[d];
    for (int x = 0; x < n; x++) In[x] |= BIT(T[x][di]);
  }
}
static int full_check(void) { /* returns 1 if S_4 holds, else adds killer, returns 0 */
  fullchecks++;
  u128 D0 = In[0];
  for (int a = 1; a < n; a++) {
    u128 A = D0 & In[a];
    for (int b = a + 1; b < n; b++) {
      u128 B = A & In[b];
      if (!B) { /* pair-level failure: any c works */ int c = (b + 1 < n) ? b + 1 : (a + 1 < b ? a + 1 : 1); 
        if (c == a || c == b) { for (c = 1; c < n; c++) if (c != a && c != b) break; }
        int t[3] = {a, b, c}; /* sort */
        for (int i = 0; i < 3; i++) for (int j = i + 1; j < 3; j++) if (t[j] < t[i]) { int u = t[i]; t[i] = t[j]; t[j] = u; }
        addK(t[0], t[1], t[2]); return 0; }
      for (int c = b + 1; c < n; c++) if (!(B & In[c])) { addK(a, b, c); return 0; }
    }
  }
  return 1;
}
static inline int cache_kill(void) {
  u128 D0 = In[0];
  for (long j = 0; j < nK; j++) {
    if (!(D0 & In[K[j][0]] & In[K[j][1]] & In[K[j][2]])) {
      if (j > 0) { long h = j / 2; int t[3]; memcpy(t, K[h], sizeof t); memcpy(K[h], K[j], sizeof t); memcpy(K[j], t, sizeof t); }
      return 1;
    }
  }
  return 0;
}
int main(int argc, char **argv) {
  FILE *f = fopen(argv[1], "r"); if (!f) { perror("table"); return 1; }
  if (fscanf(f, "%d", &n) != 1 || n > MAXN || n % 2 == 0) return 1;
  for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (fscanf(f, "%d", &T[x][y]) != 1) return 1;
  fclose(f);
  for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) if (T[x][y] == 0) inv[x] = y;
  m = 0;
  for (int g = 1; g < n; g++) if (g < inv[g]) rep[m++] = g;
  if (m != (n - 1) / 2 || m > 63) { fprintf(stderr, "bad m\n"); return 1; }
  for (int i = 0; i < m; i++) for (int x = 0; x < n; x++)
    flip[i][x] = BIT(T[x][rep[i]]) ^ BIT(T[x][inv[rep[i]]]);
  int P = 0; uint64_t lo = 0, hi = 1;
  if (argc >= 5) { P = atoi(argv[2]); lo = strtoull(argv[3], 0, 10); hi = strtoull(argv[4], 0, 10); }
  int L = m - P; /* low bits enumerated by Gray code */
  printf("GROUP %s n=%d m=%d P=%d prefixes [%llu,%llu)\n", argv[1], n, m, P,
         (unsigned long long)lo, (unsigned long long)hi);
  fflush(stdout);
  long long tested = 0, found = 0;
  for (uint64_t pre = lo; pre < hi; pre++) {
    uint64_t s = pre << L; build(s);
    uint64_t N = 1ULL << L;
    for (uint64_t k = 0;; ) {
      tested++;
      if (!cache_kill()) {
        if (full_check()) {
          found++;
          printf("FOUND s=%llu D=", (unsigned long long)s);
          for (int i = 0; i < m; i++) printf("%d ", ((s >> i) & 1) ? inv[rep[i]] : rep[i]);
          printf("\n"); fflush(stdout);
        }
      }
      k++; if (k == N) break;
      int i = __builtin_ctzll(k); /* Gray code: flip bit i */
      s ^= 1ULL << i;
      for (int x = 0; x < n; x++) In[x] ^= flip[i][x];
    }
    fprintf(stderr, "prefix %llu done, tested=%lld killers=%ld full=%lld found=%lld\n",
            (unsigned long long)pre, tested, nK, fullchecks, found);
  }
  printf("DONE tested=%lld killers=%ld fullchecks=%lld found=%lld\n", tested, nK, fullchecks, found);
  return 0;
}
