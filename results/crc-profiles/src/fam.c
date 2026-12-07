/*
 * fam.c -- filter a list of 32-bit CRC generators (Koopman hex, one per line on stdin)
 * for "no codeword of weight 2, 4 or 6 with degree < NLEN" (i.e. HD >= 7 at codeword
 * length NLEN; with an (x+1) factor odd weights are automatically detected, so HD >= 8).
 * Exhaustive per candidate:
 *   weight 2: x^i == 1 for some 0 < i < NLEN
 *   weight 4: 1 + r_a + r_b == r_c       (pairs looked up in a hash of singles)
 *   weight 6: 1 + r_a + r_b == r_c + r_d + r_e  (pair-sum hash, triples looked up)
 * Prints the survivors.   Usage: fam NLEN < list
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint32_t u32; typedef uint64_t u64;
static int NL; static u32 R[1 << 16];
static u32 *HK; static u64 HM;
static inline u64 hh(u32 x) { u64 y = x * 0x9e3779b97f4a7c15ULL; return y >> 20; }
static void hclear(u64 n) { u64 s = 1; while (s < 2 * n) s <<= 1; if (!HK || HM + 1 < s) { free(HK); HK = malloc(s * 4); HM = s - 1; } memset(HK, 0xff, (HM + 1) * 4); }
/* store key+1 so that 0xffffffff means empty (key 0xfffffffe..: negligible; handled by zero check) */
static int zero_in;
static void hput(u32 k) { if (k == 0xffffffffu) { zero_in = 1; return; } u64 i = hh(k) & HM; while (HK[i] != 0xffffffffu) { if (HK[i] == k) return; i = (i + 1) & HM; } HK[i] = k; }
static int hhas(u32 k) { if (k == 0xffffffffu) return zero_in; u64 i = hh(k) & HM; while (HK[i] != 0xffffffffu) { if (HK[i] == k) return 1; i = (i + 1) & HM; } return 0; }
int main(int argc, char **argv) {
  NL = atoi(argv[1]);
  char line[256]; long ncand = 0, nsurv = 0;
  while (fgets(line, sizeof line, stdin)) {
    u32 kp = (u32)strtoul(line, 0, 16); if (!kp) continue; ncand++;
    u32 G = (kp << 1) | 1;
    R[0] = 1; int bad = 0;
    for (int i = 1; i < NL; i++) { u32 r = R[i - 1]; R[i] = (r & 0x80000000u) ? (r << 1) ^ G : (r << 1); if (R[i] == 1) bad = 2; }
    if (!bad) {  /* weight 4 */
      zero_in = 0; hclear(NL);
      for (int c = 1; c < NL; c++) hput(R[c]);
      for (int a = 1; a < NL && !bad; a++) for (int b = a + 1; b < NL; b++) { u32 k = 1 ^ R[a] ^ R[b]; if (hhas(k)) { /* exclude c in {a,b}: would mean weight-2 */ bad = 4; break; } }
    }
    if (!bad) {  /* weight 6: table of pairs {d<e}, look up 1^ra^rb^rc for a<b<c */
      zero_in = 0; hclear((u64)NL * NL / 2);
      for (int d = 1; d < NL; d++) for (int e = d + 1; e < NL; e++) hput(R[d] ^ R[e]);
      for (int a = 1; a < NL && !bad; a++) for (int b = a + 1; b < NL && !bad; b++) { u32 v = 1 ^ R[a] ^ R[b]; for (int c = b + 1; c < NL; c++) if (hhas(v ^ R[c])) { bad = 6; break; } }
    }
    if (!bad) { printf("0x%08x\n", kp); fflush(stdout); nsurv++; }
  }
  fprintf(stderr, "fam: %ld candidates, %ld survivors (no weight 2/4/6 codeword of degree < %d)\n", ncand, nsurv, NL);
  return 0;
}
