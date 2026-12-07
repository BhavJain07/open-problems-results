/*
 * macw.c -- exact weight distribution of the dual of a CRC code of length n,
 * for generators g = (x+1)^e * f with f irreducible of degree d <= 63,
 * e in {0,1,2}.  Output: histogram B_j (j = 0..n) of dual-codeword weights.
 * The CRC code's weight distribution A_w then follows exactly from the
 * MacWilliams identity (macw.py, big integers).
 *
 * Dual code = all sequences (s_0..s_{n-1}) satisfying the linear recurrence
 * with characteristic polynomial g, i.e. s = a + b with a an f-sequence and
 * b a (x+1)^e-sequence (b in {0}, {0,1...1}, or the 4 period-2 sequences).
 * f-sequences: a_i = L(theta * x^i) in GF(2)[x]/f.  Shifts multiply theta by
 * x, so the nonzero f-sequences split into (2^d-1)/P orbits of period
 * P = ord(x); representatives theta = gamma^j, gamma primitive.  For each
 * orbit all P window weights come from prefix sums: O(P+n) per orbit,
 * O(2^d) total, instead of O(2^d * n).
 *
 * Usage: macw -d deg -f normal_hex_of_f -e e -n n [-T threads]
 *   normal_hex_of_f: f(x) - x^d
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>

typedef uint64_t u64;
static int D, EE, NTH = 1; static long NL; static u64 F, MASK, P, NORB, GAM;
static u64 mulx(u64 a) { u64 t = (a >> (D - 1)) & 1; a = (a << 1) & MASK; return t ? a ^ F : a; }
static u64 mulf(u64 a, u64 b) { u64 r = 0; for (int i = 0; i < D; i++) { if (b >> i & 1) r ^= a; a = mulx(a); } return r; }
static u64 powf_(u64 a, u64 e) { u64 r = 1; while (e) { if (e & 1) r = mulf(r, a); a = mulf(a, a); e >>= 1; } return r; }
static u64 primes[64]; static int np;
static void factor(u64 m) { np = 0; for (u64 p = 2; p * p <= m; p++) if (m % p == 0) { primes[np++] = p; while (m % p == 0) m /= p; } if (m > 1) primes[np++] = m; }

static u64 *HIST; /* per-thread histograms merged */
static volatile u64 NEXT = 0;
static pthread_mutex_t MX = PTHREAD_MUTEX_INITIALIZER;
static void *work(void *arg) {
  (void)arg;
  long len = (long)P + NL;
  uint8_t *a = malloc(len);
  uint32_t *pre = malloc(sizeof(uint32_t) * (len + 1)), *pe = malloc(sizeof(uint32_t) * (len + 1));
  u64 *h = calloc(NL + 1, 8);
  long nodd = NL / 2;   /* number of odd i in [0,n) */
  for (;;) {
    u64 j0 = __sync_fetch_and_add(&NEXT, 64);
    if (j0 >= NORB) break;
    u64 j1 = j0 + 64 < NORB ? j0 + 64 : NORB;
    u64 th = powf_(GAM, j0);
    for (u64 j = j0; j < j1; j++) {
      u64 t = th;
      for (long i = 0; i < len; i++) { a[i] = (uint8_t)((t >> (D - 1)) & 1); t = mulx(t); }
      pre[0] = 0; pe[0] = 0;
      for (long i = 0; i < len; i++) { pre[i + 1] = pre[i] + a[i]; pe[i + 1] = pe[i] + ((i & 1) ? 0 : a[i]); }
      for (long s = 0; s < (long)P; s++) {
        long w = pre[s + NL] - pre[s];
        h[w]++;                                   /* b = 0 */
        if (EE >= 1) h[NL - w]++;                 /* b = 111... */
        if (EE >= 2) {
          long ev = pe[s + NL] - pe[s];           /* sum a_m over even absolute m */
          long Et = (s & 1) ? (w - ev) : ev;      /* sum a_{s+i} over even i */
          long Ot = w - Et;
          long w01 = Et + (nodd - Ot);            /* b_i = i&1 */
          h[w01]++; h[NL - w01]++;                /* and complement 1010.. */
        }
      }
      th = mulf(th, GAM);
    }
  }
  pthread_mutex_lock(&MX);
  for (long i = 0; i <= NL; i++) HIST[i] += h[i];
  pthread_mutex_unlock(&MX);
  free(a); free(pre); free(pe); free(h);
  return NULL;
}

int main(int argc, char **argv) {
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-d")) D = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-f")) F = strtoull(argv[++i], 0, 16);
    else if (!strcmp(argv[i], "-e")) EE = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-n")) NL = atol(argv[++i]);
    else if (!strcmp(argv[i], "-T")) NTH = atoi(argv[++i]);
  }
  MASK = (D == 64) ? ~0ULL : ((1ULL << D) - 1);
  u64 ord = MASK;  /* 2^d - 1 */
  factor(ord);
  /* order of x */
  P = ord;
  for (int i = 0; i < np; i++) while (P % primes[i] == 0 && powf_(2, P / primes[i]) == 1) P /= primes[i];
  if (powf_(2, P) != 1) { fprintf(stderr, "f not irreducible?\n"); return 1; }
  /* irreducibility check: x^(2^d) == x and gcd conditions skipped; check order divides 2^d-1 above and
     that no x^(2^(d/q)) == x for prime q | d */
  { u64 t = 2; for (int i = 0; i < D; i++) t = mulf(t, t); if (t != 2) { fprintf(stderr, "f not irreducible\n"); return 1; }
    for (int q = 2; q <= D; q++) if (D % q == 0) { int pr = 1; for (int r = 2; r * r <= q; r++) if (q % r == 0) pr = 0; if (!pr) continue;
      u64 u = 2; for (int i = 0; i < D / q; i++) u = mulf(u, u); if (u == 2) { fprintf(stderr, "f reducible\n"); return 1; } } }
  NORB = ord / P;
  /* primitive element */
  for (GAM = 2; ; GAM++) { int ok = 1; for (int i = 0; i < np; i++) if (powf_(GAM, ord / primes[i]) == 1) { ok = 0; break; } if (ok) break; }
  fprintf(stderr, "macw d=%d f=0x%llx e=%d n=%ld  ord(x)=%llu orbits=%llu gamma=0x%llx\n", D, (unsigned long long)F, EE, NL,
          (unsigned long long)P, (unsigned long long)NORB, (unsigned long long)GAM);
  HIST = calloc(NL + 1, 8);
  pthread_t th[64];
  for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, work, 0);
  for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
  /* zero f-sequence */
  HIST[0]++;
  if (EE >= 1) HIST[NL]++;
  if (EE >= 2) { HIST[NL / 2]++; HIST[(NL + 1) / 2]++; }
  u64 tot = 0; for (long i = 0; i <= NL; i++) tot += HIST[i];
  printf("# n=%ld total=%llu (expect 2^%d)\n", NL, (unsigned long long)tot, D + EE);
  for (long i = 0; i <= NL; i++) if (HIST[i]) printf("%ld %llu\n", i, (unsigned long long)HIST[i]);
  return 0;
}
