/*
 * crcsearch.c -- exact minimum-span search for low-weight CRC codewords.
 *
 * For a CRC generator g of width n (Koopman implicit+1 notation), weight w
 * and bound N, finds every codeword c(x) = 1 + x^a1 + ... + x^a(w-1),
 * 0 < ai < N, divisible by g (plus any lower-weight codeword exposed by
 * cancellation), and reports the one of minimal degree (span).
 *
 * Every codeword can be shifted so that its lowest term is x^0, so
 * "no hit below N" proves: no nonzero multiple of g of weight <= w has
 * degree < N, i.e. HD > w for all codeword lengths <= N
 * (dataword lengths <= N - n).
 *
 * Method: meet in the middle on residues r_i = x^i mod g.
 *   1 + r_A1 + ... + r_As  ==  r_B1 + ... + r_Bt     (s + t = w - 1)
 * The t-tuples (table side) are hashed, the s-tuples are looked up.  To
 * keep memory small and the table cache-resident, both sides are split
 * into 2^k buckets by the low k bits of their residue sum.  Because the
 * residue sum is linear, the tuples in bucket beta are generated directly:
 * enumerate the first (t-1) elements, and draw the last element from the
 * list of positions whose residue has low bits = beta ^ low(prefix).
 * No tuple outside the bucket is ever generated.
 *
 * Usage: crcsearch -n width -p koopman_hex -w weight -N bound
 *                  [-t tableside] [-k bucketbits] [-T threads] [-H maxhits]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <time.h>

typedef uint64_t u64;

static int W, NB, S, T, KB, NTH = 1; static long MAXB = -1;
static long N;
static u64 G, MASK, *R;
static int **L; static int *LN;      /* position lists per low-k value */
static u64 KMASK;
/* pair list: all pairs (b<c) of [1,N) grouped by low-k bits of r_b^r_c, each group sorted by b descending */
static uint32_t *PB_, *PC_; static long *POFF; static int USEPAIRS;

/* ---------- hits ---------- */
typedef struct { int beta; int e[16]; u64 key; long sp; } hit_t;
static hit_t *HITS; static long NHITS, MAXHITS = 200000;
static pthread_mutex_t HM = PTHREAD_MUTEX_INITIALIZER;
static volatile long NEXTB = 0;
static long DONEB = 0; static time_t T0;

/* ---------- hash table (open addressing, keys != 0; key 0 flagged) ---------- */
typedef struct { u64 *k; uint32_t *m; u64 mask; long n; int haszero; uint32_t zm; } ht_t;
static inline u64 hsh(u64 x) { x ^= x >> 29; x *= 0xbf58476d1ce4e5b9ULL; x ^= x >> 32; return x; }
static void ht_init(ht_t *h, long cap) {
  u64 sz = 1; while (sz < (u64)(cap * 2 + 16)) sz <<= 1;
  if (h->k && h->mask + 1 >= sz) { memset(h->k, 0, (h->mask + 1) * 8); }
  else { free(h->k); free(h->m); h->k = calloc(sz, 8); h->m = calloc(sz, 4); h->mask = sz - 1; }
  h->n = 0; h->haszero = 0; h->zm = 0xffffffffu;
}
/* store for each key the smallest max-position of a tuple with that sum */
static inline void ht_ins(ht_t *h, u64 key, uint32_t mx) {
  if (!key) { h->haszero = 1; if (mx < h->zm) h->zm = mx; return; }
  u64 i = hsh(key) & h->mask;
  while (h->k[i]) { if (h->k[i] == key) { if (mx < h->m[i]) h->m[i] = mx; return; } i = (i + 1) & h->mask; }
  h->k[i] = key; h->m[i] = mx; h->n++;
}
/* returns min max-position for key, or 0xffffffff if absent */
static inline uint32_t ht_get(const ht_t *h, u64 key) {
  if (!key) return h->haszero ? h->zm : 0xffffffffu;
  u64 i = hsh(key) & h->mask;
  while (h->k[i]) { if (h->k[i] == key) return h->m[i]; i = (i + 1) & h->mask; }
  return 0xffffffffu;
}
static volatile long BESTSPAN = 0x7fffffffffffL;  /* upper bound on span found so far */

/* ---------- tuple generation in a bucket ---------- */
/* Generate all sorted m-tuples (p0<p1<..<p(m-1)) of positions in [lo,N)
 * with low(acc0 ^ sum r) == beta; call cb for each. */
typedef void (*cb_t)(void *ctx, u64 sum, int *tup, int m);
static void gen(int m, int depth, int start, u64 acc, int beta, int *tup,
                cb_t cb, void *ctx) {
  if (m == 0) { if ((acc & KMASK) == (u64)beta) cb(ctx, acc, tup, 0); return; }
  if (USEPAIRS && m >= 3 && depth == m - 2) {
    int v = (int)((acc & KMASK) ^ (u64)beta);
    for (long j = POFF[v]; j < POFF[v + 1]; j++) {
      int b = (int)PB_[j]; if (b < start) break;   /* sorted by b descending */
      int c = (int)PC_[j];
      tup[depth] = b; tup[depth + 1] = c;
      cb(ctx, acc ^ R[b] ^ R[c], tup, m);
    }
    return;
  }
  if (depth == m - 1) {
    int v = (int)((acc & KMASK) ^ (u64)beta);
    int *l = L[v], n = LN[v];
    int lo = 0, hi = n;
    while (lo < hi) { int md = (lo + hi) >> 1; if (l[md] < start) lo = md + 1; else hi = md; }
    for (int j = lo; j < n; j++) { tup[depth] = l[j]; cb(ctx, acc ^ R[l[j]], tup, m); }
    return;
  }
  for (int a = start; a < N; a++) {
    tup[depth] = a;
    gen(m, depth + 1, a + 1, acc ^ R[a], beta, tup, cb, ctx);
  }
}

typedef struct { ht_t h; int beta; long lookups; } tctx_t;
static void cb_ins(void *c, u64 sum, int *tup, int m) { ht_ins(&((tctx_t *)c)->h, sum, m ? (uint32_t)tup[m - 1] : 0); }
static void cb_look(void *c, u64 sum, int *tup, int m) {
  tctx_t *x = (tctx_t *)c;
  x->lookups++;
  uint32_t tm = ht_get(&x->h, sum);
  if (tm != 0xffffffffu) {
    long sp = m ? tup[m - 1] : 0; if ((long)tm > sp) sp = tm;
    if (sp > BESTSPAN) return;             /* cannot beat best (span only shrinks by cancellation at the top, which is resolved later) */
    pthread_mutex_lock(&HM);
    if (sp < BESTSPAN) BESTSPAN = sp;
    if (NHITS < MAXHITS) {
      hit_t *h = &HITS[NHITS++]; h->beta = x->beta; h->key = sum; h->sp = sp;
      for (int i = 0; i < 16; i++) h->e[i] = i < m ? tup[i] : -1;
    }
    pthread_mutex_unlock(&HM);
  }
}

static long choose(long n, int k) { double r = 1; for (int i = 0; i < k; i++) r = r * (n - i) / (i + 1); return (long)r; }

static void *worker(void *arg) {
  (void)arg;
  tctx_t c; memset(&c, 0, sizeof c);
  long expect = choose(N - 1, T) / NB + 1;
  expect = expect + expect / 4 + 1024;
  int tup[16];
  for (;;) {
    long b = __sync_fetch_and_add(&NEXTB, 1);
    if (b >= NB || (MAXB >= 0 && b >= MAXB)) break;
    c.beta = (int)b;
    ht_init(&c.h, expect);
    gen(T, 0, 1, 0, (int)b, tup, cb_ins, &c);
    gen(S, 0, 1, 1, (int)b, tup, cb_look, &c);   /* left side includes r_0 = 1 */
    long d = __sync_add_and_fetch(&DONEB, 1);
    if (d % (NB / 16 > 0 ? NB / 16 : 1) == 0) {
      fprintf(stderr, "  buckets %ld/%d  hits %ld  %lds\n", d, NB, NHITS, (long)(time(NULL) - T0));
    }
  }
  free(c.h.k); free(c.h.m);
  return NULL;
}

/* ---------- resolution ---------- */
static u64 RKEY; static int RFOUND[64][16]; static int RNF;
static void cb_res(void *c, u64 sum, int *tup, int m) {
  (void)c;
  if (sum == RKEY && RNF < 64) { for (int i = 0; i < 16; i++) RFOUND[RNF][i] = i < m ? tup[i] : -1; RNF++; }
}
static int cmpint(const void *a, const void *b) { return (*(int *)a > *(int *)b) - (*(int *)a < *(int *)b); }

int main(int argc, char **argv) {
  int n = 0; u64 kp = 0; int tset = -1; KB = -1;
  for (int i = 1; i < argc; i++) {
    if (!strcmp(argv[i], "-n")) n = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-p")) kp = strtoull(argv[++i], 0, 16);
    else if (!strcmp(argv[i], "-w")) W = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-N")) N = atol(argv[++i]);
    else if (!strcmp(argv[i], "-t")) tset = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-k")) KB = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-T")) NTH = atoi(argv[++i]);
    else if (!strcmp(argv[i], "-H")) MAXHITS = atol(argv[++i]);
    else if (!strcmp(argv[i], "-B")) MAXB = atol(argv[++i]);   /* partial run: witness search only, NOT exhaustive */
  }
  if (n < 2 || n > 64 || W < 2 || W > 16 || N < 2) { fprintf(stderr, "bad args\n"); return 1; }
  MASK = n == 64 ? ~0ULL : ((1ULL << n) - 1);
  G = ((kp << 1) | 1) & MASK;                   /* g(x) without the x^n term */
  T = tset >= 0 ? tset : (W - 1 + 1) / 2;        /* table side: larger half? choose smaller memory */
  if (tset < 0) T = (W - 1) / 2;                 /* table = floor, enumerate = ceil */
  S = W - 1 - T;
  USEPAIRS = (S >= 3 || T >= 3) && (double)(N - 1) * (N - 2) / 2 <= 6e7;  /* pair list capped at ~480 MB */
  if (KB < 0) {
    /* table entries per bucket <= 2^17, but keep tuple-generation overhead <= ~10% of each side */
    double tot = (double)choose(N - 1, T); KB = 0;
    while (KB < 26 && tot / (double)(1L << KB) > 131072.0) KB++;
    for (;;) {
      if (KB == 0) break;
      double nb = (double)(1L << KB), bad = 0;
      int sides[2] = {S, T};
      for (int q = 0; q < 2; q++) {
        int m = sides[q]; if (m == 0) continue;
        double over = (USEPAIRS && m >= 3) ? nb * (double)choose(N - 1, m - 2) : (m >= 2 ? nb * (double)choose(N - 1, m - 1) : nb);
        if (over > 0.1 * (double)choose(N - 1, m) + 1e6) bad = 1;
      }
      if (!bad) break;
      KB--;
    }
    if (KB > n) KB = n;
  }
  NB = 1 << KB; KMASK = (u64)NB - 1;
  R = malloc(sizeof(u64) * N);
  R[0] = 1;
  for (long i = 1; i < N; i++) { u64 r = R[i - 1]; u64 top = (r >> (n - 1)) & 1; r = (r << 1) & MASK; if (top) r ^= G; R[i] = r; }
  LN = calloc(NB, sizeof(int)); L = malloc(sizeof(int *) * NB);
  for (long i = 1; i < N; i++) LN[R[i] & KMASK]++;
  for (int v = 0; v < NB; v++) { L[v] = malloc(sizeof(int) * (LN[v] + 1)); LN[v] = 0; }
  for (long i = 1; i < N; i++) { int v = (int)(R[i] & KMASK); L[v][LN[v]++] = (int)i; }
  if (USEPAIRS) {
    long np = (N - 1) * (N - 2) / 2;
    POFF = calloc(NB + 1, sizeof(long)); PB_ = malloc(4 * np); PC_ = malloc(4 * np);
    for (long b = 1; b < N; b++) for (long c = b + 1; c < N; c++) POFF[((R[b] ^ R[c]) & KMASK) + 1]++;
    for (int v = 0; v < NB; v++) POFF[v + 1] += POFF[v];
    long *fill = malloc(sizeof(long) * NB); memcpy(fill, POFF, sizeof(long) * NB);
    for (long b = N - 1; b >= 1; b--) for (long c = b + 1; c < N; c++) { int v = (int)((R[b] ^ R[c]) & KMASK); PB_[fill[v]] = (uint32_t)b; PC_[fill[v]] = (uint32_t)c; fill[v]++; }
    free(fill);
  }
  HITS = malloc(sizeof(hit_t) * MAXHITS);
  fprintf(stderr, "crcsearch n=%d p=0x%llx w=%d N=%ld split 1+%d|%d k=%d threads=%d  (table %.3g, lookups %.3g)\n",
          n, (unsigned long long)kp, W, N, S, T, KB, NTH, (double)choose(N - 1, T), (double)choose(N - 1, S));
  T0 = time(NULL);
  pthread_t th[64];
  for (int i = 0; i < NTH; i++) pthread_create(&th[i], 0, worker, 0);
  for (int i = 0; i < NTH; i++) pthread_join(th[i], 0);
  fprintf(stderr, "search done in %lds, %ld raw hits%s\n", (long)(time(NULL) - T0), NHITS, NHITS >= MAXHITS ? " (TRUNCATED)" : "");

  /* resolve hits into codewords; keep the minimum span ones */
  long best = -1; int nbest = 0;
  static int outs[4096][17]; int nout = 0;
  for (long h = 0; h < NHITS; h++) {
    int tup[16];
    if (HITS[h].sp > BESTSPAN) continue;
    RKEY = HITS[h].key; RNF = 0;
    gen(T, 0, 1, 0, HITS[h].beta, tup, cb_res, 0);
    for (int f = 0; f < RNF; f++) {
      /* codeword = {0} xor E xor Tt (symmetric difference) */
      int pos[40], np = 0; pos[np++] = 0;
      for (int i = 0; i < S; i++) pos[np++] = HITS[h].e[i];
      for (int i = 0; i < T; i++) pos[np++] = RFOUND[f][i];
      qsort(pos, np, sizeof(int), cmpint);
      int cw[40], nc = 0;
      for (int i = 0; i < np;) { int j = i; while (j < np && pos[j] == pos[i]) j++; if ((j - i) & 1) cw[nc++] = pos[i]; i = j; }
      if (nc == 0) continue;
      /* normalise: shift so lowest is 0 */
      int base = cw[0]; for (int i = 0; i < nc; i++) cw[i] -= base;
      long span = cw[nc - 1];
      if (best < 0 || span < best) { best = span; nout = 0; }
      if (span == best && nout < 4096) {
        int dup = 0;
        for (int o = 0; o < nout; o++) { if (outs[o][0] != nc) continue; int same = 1; for (int i = 0; i < nc; i++) if (outs[o][1 + i] != cw[i]) { same = 0; break; } if (same) { dup = 1; break; } }
        if (!dup) { outs[nout][0] = nc; for (int i = 0; i < nc; i++) outs[nout][1 + i] = cw[i]; nout++; }
      }
    }
  }
  (void)nbest;
  if (MAXB >= 0 && MAXB < NB) printf("PARTIAL RUN (%ld of %d buckets): any witness is valid, absence proves nothing\n", MAXB, NB);
  if (best < 0) {
    printf("RESULT n=%d p=0x%llx w=%d NONE span<%ld  => HD>%d for codeword length<=%ld (dataword<=%ld)\n",
           n, (unsigned long long)kp, W, N, W, N, N - n);
  } else {
    printf("RESULT n=%d p=0x%llx w=%d MINSPAN %ld  => first undetected weight<=%d error at codeword length %ld (dataword %ld); max dataword with HD>%d: %ld\n",
           n, (unsigned long long)kp, W, best, W, best + 1, best + 1 - n, W, best - n);
    for (int o = 0; o < nout; o++) {
      printf("WITNESS w=%d positions", outs[o][0]);
      for (int i = 0; i < outs[o][0]; i++) printf(" %d", outs[o][1 + i]);
      printf("\n");
    }
  }
  return 0;
}
