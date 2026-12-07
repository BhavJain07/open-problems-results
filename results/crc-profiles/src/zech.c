/*
 * zech.c -- exact low-weight codeword search for 64-bit CRCs whose generator
 * g(x) is PRIMITIVE of degree 64, using discrete logarithms in GF(2^64).
 *
 * In F = GF(2)[x]/g, x generates F*, so every nonzero sum of monomials is a
 * power of x.  Write lam(y) = log_x(y) in Z/E, E = 2^64-1.  Logs are computed
 * by Pohlig-Hellman: E = 3*5*17*257*641*65537*6700417 is smooth.
 *
 * Modes
 *   -m 3 -K K      weight 3.  For every k <= K compute z = lam(1+x^k).
 *                  {0,k,z} and {0,E-z,E-z+k} are codewords.  Every weight-3
 *                  codeword of span D has a gap <= D/2, so the scan is
 *                  exhaustive for span <= 2K.
 *   -m e -w 2h -N N   even weight w = 2h.  Split a codeword into two h-sets
 *                  X, Y each normalised to contain 0:  P_X = x^c P_Y.  Hence
 *                  lam(P_X) - lam(P_Y) = c in [1,N): a NEAR-collision of logs.
 *                  One of {first h points}, {last h points} has span
 *                  <= (D-1)/2, so it suffices to store the logs of all h-sets
 *                  of span <= (N-1)/2 ("small", sorted) and stream all h-sets
 *                  of span < N ("full") against them.  Exhaustive for
 *                  codewords of weight w and span < N.
 *                  Work: C(N,h-1) logs instead of C(N,h) hash lookups.
 *
 * Usage: zech -p normal_hex -m 3 -K K [-T thr]
 *        zech -p normal_hex -m e -w W -N N [-P passes] [-T thr]
 *   normal_hex: g(x) - x^64 (e.g. ad93d23594c93659 for NVMe)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <time.h>
#include <arm_neon.h>

typedef uint64_t u64; typedef unsigned __int128 u128;
static u64 G, MU;  /* g = x^64 + G ; MU = floor(x^128/g) - x^64 */

static inline u128 clmul(u64 a, u64 b) {
  poly128_t r = vmull_p64((poly64_t)a, (poly64_t)b);
  return (u128)r;
}
static inline u64 red(u128 p) {
  u64 lo = (u64)p, hi = (u64)(p >> 64);
  u64 q = hi ^ (u64)(clmul(hi, MU) >> 64);
  return lo ^ (u64)clmul(q, G);
}
static inline u64 mul(u64 a, u64 b) { return red(clmul(a, b)); }
static inline u64 sqr(u64 a) { return red(clmul(a, a)); }
static u64 pw(u64 a, u128 e) { u64 r = 1; while (e) { if (e & 1) r = mul(r, a); a = sqr(a); e >>= 1; } return r; }
static inline u64 mulx(u64 a) { u64 t = a >> 63; a <<= 1; return t ? a ^ G : a; }

/* slow reference: polynomial mult mod g bitwise */
static u64 mul_slow(u64 a, u64 b) { u64 r = 0; for (int i = 0; i < 64; i++) { if (b >> i & 1) r ^= a; a = mulx(a); } return r; }

static void compute_mu(void) {
  /* x^128 / (x^64 + G): long division on 129-bit quotient tracking */
  /* remainder state: we divide x^128; quotient bits q_63..q_0 (plus x^64) */
  u64 q = 0; u128 rem_hi;  /* represent current dividend as 128-bit + x^128 */
  /* x^128 = x^64 * x^64 ; x^64 = G (mod g).  q = floor(x^128/g):
     do classic bitwise division of the 129-bit number 1<<128 */
  u128 r = 0; /* low 128 bits of dividend; top bit x^128 is 1 */
  /* step for bit 128: subtract g * x^64 */
  r ^= ((u128)G) << 64;           /* x^128 ^ (x^64 + G) x^64 -> G x^64 */
  for (int b = 127; b >= 64; b--) {
    if ((r >> b) & 1) { q |= 1ULL << (b - 64); r ^= ((u128)1 << b) ^ (((u128)G) << (b - 64)); }
  }
  (void)rem_hi;
  MU = q;
}

/* ---------------- Pohlig-Hellman ---------------- */
static const u64 PR[7] = {3, 5, 17, 257, 641, 65537, 6700417};
static const u64 E = 0xffffffffffffffffULL;
static u64 CRT[7];          /* lam = sum k_i * CRT[i] mod E */
typedef struct { u64 *key; uint32_t *val; u64 mask; } tab_t;
static tab_t TB[7];         /* for small primes: full table of g_i^k */
static u64 GI[7];           /* generator of order p_i: x^(E/p_i) */
/* BSGS for 6700417: baby table of size BS */
#define BS 65536
static tab_t BABY; static u64 GIANT; static int NGIANT;
static inline u64 hh(u64 x) { x ^= x >> 31; x *= 0x9e3779b97f4a7c15ULL; return x ^ (x >> 29); }
static void tab_init(tab_t *t, long n) { u64 s = 1; while (s < (u64)n * 2) s <<= 1; t->key = calloc(s, 8); t->val = calloc(s, 4); t->mask = s - 1; }
static void tab_put(tab_t *t, u64 k, uint32_t v) { u64 i = hh(k) & t->mask; while (t->key[i]) i = (i + 1) & t->mask; t->key[i] = k; t->val[i] = v; }
static inline long tab_get(const tab_t *t, u64 k) { u64 i = hh(k) & t->mask; while (t->key[i]) { if (t->key[i] == k) return t->val[i]; i = (i + 1) & t->mask; } return -1; }
static u64 mulmodE(u64 a, u64 b) { return (u64)(((u128)a * b) % E); }
static u64 addmodE(u64 a, u64 b) { u128 s = (u128)a + b; return (u64)(s % E); }
static u64 invmod(u64 a, u64 m) { long long t = 0, nt = 1; long long r = (long long)m, nr = (long long)(a % m); while (nr) { long long q = r / nr, tmp; tmp = t - q * nt; t = nt; nt = tmp; tmp = r - q * nr; r = nr; nr = tmp; } if (t < 0) t += (long long)m; return (u64)t; }

static void ph_init(void) {
  for (int i = 0; i < 7; i++) {
    u64 c = E / PR[i];
    GI[i] = pw(2, c);    /* element x = 2 (bit 1) */
    u64 inv = invmod(c % PR[i], PR[i]);
    CRT[i] = mulmodE(c, inv);
    if (i < 6) {
      tab_init(&TB[i], (long)PR[i]); u64 y = 1;
      for (u64 k = 0; k < PR[i]; k++) { tab_put(&TB[i], y, (uint32_t)k); y = mul(y, GI[i]); }
    }
  }
  /* BSGS for p = 6700417 */
  tab_init(&BABY, BS); u64 y = 1;
  for (u64 k = 0; k < BS; k++) { tab_put(&BABY, y, (uint32_t)k); y = mul(y, GI[6]); }
  GIANT = pw(GI[6], (u128)(PR[6] - BS));  /* g^-BS */
  NGIANT = (int)(PR[6] / BS) + 2;
}

/* exponents y^(E/p_i) for all i via product tree */
static void powtree(u64 y, int lo, int hi, u64 *out) {
  if (hi - lo == 1) { out[lo] = y; return; }
  int md = (lo + hi) / 2; u128 pl = 1, pr = 1;
  for (int i = lo; i < md; i++) pl *= PR[i];
  for (int i = md; i < hi; i++) pr *= PR[i];
  powtree(pw(y, pr), lo, md, out);
  powtree(pw(y, pl), md, hi, out);
}
static u64 dlog(u64 y) {
  u64 z[7]; powtree(y, 0, 7, z);
  u64 lam = 0;
  for (int i = 0; i < 6; i++) {
    long k = tab_get(&TB[i], z[i]);
    if (k < 0) { fprintf(stderr, "dlog fail %d\n", i); exit(2); }
    lam = addmodE(lam, mulmodE((u64)k, CRT[i]));
  }
  u64 t = z[6]; long k = -1;
  for (int j = 0; j < NGIANT; j++) { long b = tab_get(&BABY, t); if (b >= 0) { k = (long)j * BS + b; break; } t = mul(t, GIANT); }
  if (k < 0) { fprintf(stderr, "dlog fail 6\n"); exit(2); }
  lam = addmodE(lam, mulmodE((u64)(k % (long)PR[6]), CRT[6]));
  return lam;
}

/* ---------------- common ---------------- */
static int NTH = 3; static time_t T0;
static pthread_mutex_t MX = PTHREAD_MUTEX_INITIALIZER;

/* ---------------- weight 3 ---------------- */
static u64 K3; static volatile u64 NEXT3 = 1; static u64 BEST3 = ~0ULL, BK3, BA3, BB3; static u64 CHUNK3 = 1 << 20;
static void *w3(void *arg) {
  (void)arg;
  for (;;) {
    u64 s = __sync_fetch_and_add(&NEXT3, CHUNK3);
    if (s > K3) break;
    u64 e = s + CHUNK3; if (e > K3 + 1) e = K3 + 1;
    u64 xk = pw(2, s), lb = ~0ULL, la = 0, lbb = 0, lk = 0;
    for (u64 k = s; k < e; k++) {
      u64 z = dlog(1 ^ xk);
      u64 sp1 = z > k ? z : k;                  /* {0,k,z} */
      if (sp1 < lb) { lb = sp1; lk = k; la = k; lbb = z; }
      u64 a = E - z;                            /* {0,a,a+k} */
      if (a < E - k) { u64 sp2 = a + k; if (sp2 < lb) { lb = sp2; lk = k; la = a; lbb = a + k; } }
      xk = mulx(xk);
    }
    pthread_mutex_lock(&MX);
    if (lb < BEST3) { BEST3 = lb; BK3 = lk; BA3 = la; BB3 = lbb; }
    if ((s / CHUNK3) % 64 == 0) fprintf(stderr, "  k=%llu best=%llu  %lds\n", (unsigned long long)s, (unsigned long long)BEST3, (long)(time(NULL) - T0));
    pthread_mutex_unlock(&MX);
  }
  return NULL;
}

/* ---------------- even weight ---------------- */
static int H; static long NN; static u64 *R;
typedef struct { u64 lam; u64 pk; } ent_t;
static int PB; /* bits per packed position = 64/(H-1) */
static inline int unpk(u64 pk, int i) { return (int)((pk >> (PB * i)) & ((PB == 64) ? ~0ULL : ((1ULL << PB) - 1))); }
static ent_t *SM; static long NSM, CAPSM;
static u64 SLO, SHI;  /* current pass slice of lam: [SLO, SHI) */
static volatile long NEXTA;
/* best */
static long BESTSP = 0x7fffffff; static int BESTCW[16], BESTW; static long NFOUND;
static int cmpent(const void *a, const void *b) { u64 x = ((const ent_t *)a)->lam, y = ((const ent_t *)b)->lam; return (x > y) - (x < y); }
static int cmpi(const void *a, const void *b) { return (*(const int *)a > *(const int *)b) - (*(const int *)a < *(const int *)b); }

/* enumerate h-sets {0,a1<...<a_{h-1}} with a1 == fixed first, a_{h-1} < lim */
typedef void (*ecb)(void *, int *, u64);
static void enum_rest(int depth, int *pos, u64 acc, long lim, ecb cb, void *ctx) {
  if (depth == H) { cb(ctx, pos, acc); return; }
  for (long a = pos[depth - 1] + 1; a < lim; a++) { pos[depth] = (int)a; enum_rest(depth + 1, pos, acc ^ R[a], lim, cb, ctx); }
}
typedef struct { ent_t *buf; long n, cap; } lbuf_t;
static void cb_small(void *c, int *pos, u64 acc) {
  if (!acc) return;
  u64 l = dlog(acc);
  if (l < SLO || l >= SHI) return;
  lbuf_t *b = (lbuf_t *)c;
  if (b->n == b->cap) { b->cap = b->cap ? b->cap * 2 : 4096; b->buf = realloc(b->buf, b->cap * sizeof(ent_t)); }
  ent_t *e = &b->buf[b->n++]; e->lam = l; e->pk = 0; for (int i = 0; i + 1 < H; i++) e->pk |= (u64)pos[i + 1] << (PB * i);
}
static void report(int *set1, int *set2, long c) {
  /* codeword = set1 xor (set2 + c) */
  int all[16], n = 0;
  for (int i = 0; i < H; i++) all[n++] = set1[i];
  for (int i = 0; i < H; i++) all[n++] = set2[i] + (int)c;
  qsort(all, n, sizeof(int), cmpi);
  int cw[16], m = 0;
  for (int i = 0; i < n;) { int j = i; while (j < n && all[j] == all[i]) j++; if ((j - i) & 1) cw[m++] = all[i]; i = j; }
  if (m == 0) return;
  int base = cw[0]; for (int i = 0; i < m; i++) cw[i] -= base;
  long sp = cw[m - 1];
  pthread_mutex_lock(&MX);
  NFOUND++;
  if (m == 2 * H && (sp < BESTSP || (sp == BESTSP && memcmp(cw, BESTCW, sizeof(int) * m) < 0))) { BESTSP = sp; BESTW = m; memcpy(BESTCW, cw, sizeof(int) * m); }
  if (m != 2 * H) fprintf(stderr, "  note: lower-weight codeword w=%d span %ld\n", m, sp);
  pthread_mutex_unlock(&MX);
}
/* scan SM for lamX in [lo,hi] (no wrap); signed difference d = l - lamX + off */
static void scan(u64 lo, u64 hi, u64 l, __int128 off, int *pos) {
  long s = 0, t = NSM;
  while (s < t) { long m = (s + t) >> 1; if (SM[m].lam < lo) s = m + 1; else t = m; }
  for (long j = s; j < NSM && SM[j].lam <= hi; j++) {
    long d = (long)((__int128)l - (__int128)SM[j].lam + off);
    int sy[8] = {0}, sx[8] = {0};
    for (int i = 1; i < H; i++) { sy[i] = pos[i]; sx[i] = unpk(SM[j].pk, i - 1); }
    if (d >= 1 && d < NN) report(sy, sx, d);          /* P_Y = x^d P_X */
    else if (-d >= 1 && -d < NN) report(sx, sy, -d);  /* P_X = x^-d P_Y */
    else if (d == 0) report(sx, sy, 0);
  }
}
static void cb_full(void *c, int *pos, u64 acc) {
  (void)c;
  if (!acc) return;
  u64 l = dlog(acc), W = (u64)NN;
  u64 lo = l >= W ? l - W : 0, hi = l <= E - 1 - W ? l + W : E - 1;
  scan(lo, hi, l, 0, pos);
  if (l < W) scan(E - (W - l), E - 1, l, (__int128)E, pos);          /* lamX near top: l - (lamX - E) */
  if (l > E - 1 - W) scan(0, l + W - E, l, -(__int128)E, pos);       /* lamX near 0: l - (lamX + E) */
}
static void *ework(void *arg) {
  int mode = (int)(long)arg;  /* 0 = build small, 1 = stream full */
  lbuf_t b = {0};
  long lim = mode == 0 ? (NN - 1) / 2 + 1 : NN;  /* small: a_{h-1} <= (N-1)/2 */
  int pos[16]; pos[0] = 0;
  for (;;) {
    long a = __sync_fetch_and_add(&NEXTA, 1);
    if (a >= lim) break;
    pos[1] = (int)a;
    if (H == 1) break;
    enum_rest(2, pos, 1 ^ R[a], lim, mode == 0 ? cb_small : cb_full, &b);
    if (mode == 1 && a % 64 == 0) { fprintf(stderr, "    full a1=%ld/%ld  found=%ld best=%ld  %lds\n", a, lim, NFOUND, BESTSP, (long)(time(NULL) - T0)); }
  }
  if (mode == 0) {
    pthread_mutex_lock(&MX);
    if (NSM + b.n > CAPSM) { CAPSM = (NSM + b.n) * 5 / 4 + 1024; SM = realloc(SM, CAPSM * sizeof(ent_t)); }
    memcpy(SM + NSM, b.buf, b.n * sizeof(ent_t)); NSM += b.n;
    pthread_mutex_unlock(&MX);
    free(b.buf);
  }
  return NULL;
}

int main(int argc, char **argv) {
  char mode = 0; int W = 0; int P = 1;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-p")) G = strtoull(argv[++i], 0, 16);
    else if (!strcmp(argv[i], "-m")) mode = argv[++i][0];
    else if (!strcmp(argv[i], "-K")) K3 = strtoull(argv[++i], 0, 10);
    else if (!strcmp(argv[i], "-w")) W = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-N")) NN = atol(argv[++i]);
    else if (!strcmp(argv[i], "-P")) P = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-T")) NTH = atoi(argv[++i]);
  }
  compute_mu();
  /* self-test multiplication and primitivity */
  { u64 a = 0x0123456789abcdefULL, b = 0xfedcba9876543210ULL;
    for (int i = 0; i < 1000; i++) { if (mul(a, b) != mul_slow(a, b)) { fprintf(stderr, "mul mismatch\n"); return 1; } a = mul_slow(a, 0x1234567ULL) ^ i; b = mulx(b) ^ a; } }
  for (int i = 0; i < 7; i++) if (pw(2, E / PR[i]) == 1) { fprintf(stderr, "g not primitive\n"); return 1; }
  ph_init();
  { u64 y = 0x9abcdef012345677ULL; for (int i = 0; i < 200; i++) { u64 l = dlog(y); if (pw(2, l) != y) { fprintf(stderr, "dlog selftest fail\n"); return 1; } y = mul(y, 0x123456789ULL) ^ i; } }
  fprintf(stderr, "zech: g = x^64 + 0x%016llx primitive; dlog self-test ok\n", (unsigned long long)G);
  T0 = time(NULL);
  pthread_t th[64];
  if (mode == '3') {
    for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, w3, 0);
    for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
    printf("RESULT w=3 g=0x%016llx scanned k<=%llu (exhaustive for span<=%llu): min span %llu  WITNESS positions 0 %llu %llu  (from k=%llu)  time %lds\n",
           (unsigned long long)G, (unsigned long long)K3, (unsigned long long)(2 * K3), (unsigned long long)BEST3,
           (unsigned long long)BA3, (unsigned long long)BB3, (unsigned long long)BK3, (long)(time(NULL) - T0));
    return 0;
  }
  if (mode == 'l') {   /* third term of the weight-3 codeword {0, a, K}: a = log(1 + x^K) */
    u64 a = dlog(1 ^ pw(2, K3));
    printf("RESULT log(1+x^%llu) = %llu  => codeword positions 0 %llu %llu\n", (unsigned long long)K3, (unsigned long long)a, (unsigned long long)a, (unsigned long long)K3);
    return 0;
  }
  if (mode == 'e') {
    H = W / 2; PB = 64 / (H - 1); if (W % 2 || H < 2 || H > 5 || (PB < 32 && NN >= (1L << PB))) { fprintf(stderr, "bad w/N\n"); return 1; }
    R = malloc(8 * NN); R[0] = 1; for (long i = 1; i < NN; i++) R[i] = mulx(R[i - 1]);
    for (int pass = 0; pass < P; pass++) {
      SLO = (u64)((u128)E * pass / P); SHI = pass == P - 1 ? E : (u64)((u128)E * (pass + 1) / P);
      NSM = 0; NEXTA = 1;
      for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, ework, (void *)0L);
      for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
      qsort(SM, NSM, sizeof(ent_t), cmpent);
      fprintf(stderr, "  pass %d/%d: small set %ld entries sorted  %lds\n", pass + 1, P, NSM, (long)(time(NULL) - T0));
      NEXTA = 1;
      for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, ework, (void *)1L);
      for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
    }
    if (BESTSP == 0x7fffffff)
      printf("RESULT w=%d g=0x%016llx NONE span<%ld (exhaustive)  time %lds\n", W, (unsigned long long)G, NN, (long)(time(NULL) - T0));
    else {
      printf("RESULT w=%d g=0x%016llx MINSPAN %ld (exhaustive below N=%ld)  WITNESS positions", W, (unsigned long long)G, BESTSP, NN);
      for (int i = 0; i < BESTW; i++) printf(" %d", BESTCW[i]);
      printf("  time %lds\n", (long)(time(NULL) - T0));
    }
    return 0;
  }
  fprintf(stderr, "mode?\n"); return 1;
}
