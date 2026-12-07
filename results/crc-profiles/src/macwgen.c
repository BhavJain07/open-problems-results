/*
 * macwgen.c -- dual weight histogram for ANY CRC generator of width r <= 32
 * at codeword length n, by brute force over all 2^r dual codewords:
 *   s_i(u) = <u, x^i mod g>,  u = (u_hi, u_lo)  =>  s(u) = S_lo[u_lo] ^ S_hi[u_hi]
 * with 2 * 2^(r/2) precomputed n-bit rows; cost 2^r * n/64 word ops.
 * Usage: macwgen -r r -p koopman_hex -n n [-T threads]
 * Output: same histogram format as macw (feed to macw.py).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
typedef uint64_t u64;
static int RB, NTH = 1, WDS, HB, LB; static long NL; static u64 *SL, *SH, *HIST;
static volatile long NEXT = 0; static pthread_mutex_t MX = PTHREAD_MUTEX_INITIALIZER;
static void *work(void *arg) {
  (void)arg; u64 *h = calloc(NL + 1, 8);
  long nh = 1L << HB, nl = 1L << LB;
  for (;;) {
    long a = __sync_fetch_and_add(&NEXT, 1); if (a >= nh) break;
    const u64 *sh = SH + a * WDS;
    for (long b = 0; b < nl; b++) {
      const u64 *sl = SL + b * WDS; long w = 0;
      for (int k = 0; k < WDS; k++) w += __builtin_popcountll(sh[k] ^ sl[k]);
      h[w]++;
    }
  }
  pthread_mutex_lock(&MX); for (long i = 0; i <= NL; i++) HIST[i] += h[i]; pthread_mutex_unlock(&MX);
  free(h); return NULL;
}
int main(int argc, char **argv) {
  u64 kp = 0;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-r")) RB = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-p")) kp = strtoull(argv[++i], 0, 16);
    else if (!strcmp(argv[i], "-n")) NL = atol(argv[++i]);
    else if (!strcmp(argv[i], "-T")) NTH = atoi(argv[++i]);
  }
  u64 mask = (1ULL << RB) - 1, G = ((kp << 1) | 1) & mask;
  LB = RB / 2; HB = RB - LB; WDS = (int)((NL + 63) / 64);
  u64 *col = malloc(8 * NL); col[0] = 1;
  for (long i = 1; i < NL; i++) { u64 c = col[i - 1], t = (c >> (RB - 1)) & 1; c = (c << 1) & mask; col[i] = t ? c ^ G : c; }
  SL = calloc((size_t)WDS << LB, 8); SH = calloc((size_t)WDS << HB, 8);
  for (long u = 0; u < (1L << LB); u++) for (long i = 0; i < NL; i++) if (__builtin_popcountll(col[i] & (u64)u) & 1) SL[u * WDS + i / 64] |= 1ULL << (i % 64);
  for (long u = 0; u < (1L << HB); u++) for (long i = 0; i < NL; i++) if (__builtin_popcountll((col[i] >> LB) & (u64)u) & 1) SH[u * WDS + i / 64] |= 1ULL << (i % 64);
  HIST = calloc(NL + 1, 8);
  pthread_t th[64];
  for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, work, 0);
  for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
  u64 tot = 0; for (long i = 0; i <= NL; i++) tot += HIST[i];
  printf("# n=%ld total=%llu (expect 2^%d)\n", NL, (unsigned long long)tot, RB);
  for (long i = 0; i <= NL; i++) if (HIST[i]) printf("%ld %llu\n", i, (unsigned long long)HIST[i]);
  return 0;
}
