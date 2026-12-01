/*
 * crosscheck.c -- search366_mainrun.c plus two diagnostics: surv (tests with no prime <= P dividing exactly once,
 *   computed by the sieve in sieve items and by plain % trial division in TD items) and mismatch (sieve verdict vs
 *   powerful_td verdict on every sieved x).
 * Original header: search366.c -- exhaustive search for 3-full m <= N with m-1 or m+1 powerful.
 *
 * Every 3-full m >= 1 is written uniquely as m = a^3 b^4 c^5 with b, c squarefree and gcd(b,c)=1
 * (for each prime, e >= 3 is 3i, 3i+4 or 3i+5 according to e mod 3).
 * For every such m and every delta in {-1,+1} we decide exactly whether x = m+delta is powerful
 * (2-full). Any x that is powerful is written to the hits file.
 *
 * Powerful test (rigorous):
 *   Divide out every prime p <= P, where P^5 > x. Reject as soon as some prime p has v_p(x) = 1.
 *   The cofactor r then has every prime factor > P, and r <= x < P^5, so Omega(r) <= 4.
 *   A number with Omega <= 4 is powerful iff it is 1, q^2, q^3, q^4 or q^2 s^2, i.e. iff r = 1 or r is
 *   a perfect square or a perfect cube. Conversely every square and every cube is powerful.
 * Two code paths:
 *   TD    : trial division with dynamic bound p <= floor(r^{1/5}) (used for (b,c) with few a's).
 *   SIEVE : for a fixed K = b^4 c^5 and a block of consecutive a, x = a^3 K + delta is divisible by an
 *           odd prime p not dividing K iff a^3 == -delta K^{-1} (mod p), i.e. a == (-delta) t w^i,
 *           where t^3 == K^{-1} and w is a cube root of unity. We sieve those residues, divide
 *           exactly (multiplying by p^{-1} mod 2^128) and flag a prime that divides exactly once.
 *           The prime 2 is handled directly by counting trailing zeros.
 *           Sieve bound P: the smallest integer with P^5 > R+1, where R is the range's upper end.
 *
 * Usage: search366 N_exp threads outdir [--td-only] [--from L] [--to R]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;
typedef uint32_t u32;

#define PMAX 2200000u
static u32 *primes; static int nprimes;
static u128 *pinv, *plim;           /* p^{-1} mod 2^128 and floor((2^128-1)/p) */
/* cube-root data for p == 1 mod 3 */
static u32 *c_e, *c_h, *c_w; static u64 *c_q, *c_k;
static uint8_t *sqf; static u64 sqf_max;

static int TD_ONLY = 0; static int sieve_min_set = 0;
static u64 SIEVE_MIN = 60000;      /* min number of a's for a (b,c) pair to use the sieve */
static u64 CHUNK = 1ull << 25;     /* a's per sieve work item */
#define SBLK 32768

/* ---------- u128 helpers ---------- */
static void u128_str(u128 x, char *buf) {
    char t[64]; int n = 0;
    if (x == 0) { strcpy(buf, "0"); return; }
    while (x) { t[n++] = '0' + (int)(x % 10); x /= 10; }
    for (int i = 0; i < n; i++) buf[i] = t[n - 1 - i];
    buf[n] = 0;
}
static u128 u128_pow10(int e) { u128 r = 1; while (e--) r *= 10; return r; }
static u128 parse_u128(const char *s) { u128 r = 0; while (*s >= '0' && *s <= '9') r = r * 10 + (*s++ - '0'); return r; }

static u64 iroot_k(u128 n, int k) {          /* floor(n^{1/k}) exactly, k = 2,3,5 */
    if (n == 0) return 0;
    double d = pow((double)n, 1.0 / k);
    u64 r = (u64)d; if (r > 0) r--;          /* go slightly low, then adjust up */
    for (;;) {
        u128 q = 1; int over = 0;
        for (int i = 0; i < k; i++) { q *= (r + 1); if (q > n) { over = 1; break; } }
        if (over) break;
        r++;
    }
    for (;;) {                               /* safety: decrease while r^k > n */
        u128 q = 1; int over = 0;
        for (int i = 0; i < k; i++) { q *= r; if (q > n) { over = 1; break; } }
        if (!over) break;
        r--;
    }
    return r;
}
static int is_square(u128 r) { u64 s = iroot_k(r, 2); return (u128)s * s == r; }
static int is_cube(u128 r) { u64 s = iroot_k(r, 3); return (u128)s * s * s == r; }

/* ---------- modular helpers (p < 2^22) ---------- */
static inline u64 mulm(u64 a, u64 b, u64 p) { return (a * b) % p; }
static u64 powm(u64 a, u64 e, u64 p) { u64 r = 1 % p; a %= p; while (e) { if (e & 1) r = mulm(r, a, p); a = mulm(a, a, p); e >>= 1; } return r; }

static void init_primes(void) {
    uint8_t *s = calloc(PMAX + 1, 1);
    primes = malloc(sizeof(u32) * 200000);
    for (u64 i = 2; i <= PMAX; i++) if (!s[i]) { primes[nprimes++] = (u32)i; for (u64 j = i * i; j <= PMAX; j += i) s[j] = 1; }
    free(s);
    pinv = malloc(sizeof(u128) * nprimes); plim = malloc(sizeof(u128) * nprimes);
    c_e = calloc(nprimes, 4); c_h = calloc(nprimes, 4); c_w = calloc(nprimes, 4);
    c_q = calloc(nprimes, 8); c_k = calloc(nprimes, 8);
    for (int j = 0; j < nprimes; j++) {
        u64 p = primes[j];
        if (p == 2) { pinv[j] = 0; plim[j] = 0; continue; }
        u128 inv = p;                        /* Newton: inv = inv*(2 - p*inv) */
        for (int i = 0; i < 7; i++) inv *= 2 - (u128)p * inv;
        if ((u128)p * inv != 1) { fprintf(stderr, "inverse fail\n"); exit(1); }
        pinv[j] = inv; plim[j] = ((u128)0 - 1) / p;
        if (p % 3 == 1) {
            u64 q = p - 1; u32 e = 0; while (q % 3 == 0) { q /= 3; e++; }
            u64 z = 2; while (powm(z, (p - 1) / 3, p) == 1) z++;
            u64 h = powm(z, q, p);
            u64 w = h; for (u32 i = 1; i < e; i++) w = powm(w, 3, p);
            if (w == 1 || powm(w, 3, p) != 1) { fprintf(stderr, "omega fail\n"); exit(1); }
            u64 k = (q % 3 == 1) ? (2 * q + 1) / 3 : (q + 1) / 3;
            if ((3 * k) % q != 1 % q) { fprintf(stderr, "k fail\n"); exit(1); }
            c_e[j] = e; c_h[j] = (u32)h; c_w[j] = (u32)w; c_q[j] = q; c_k[j] = k;
        }
    }
}

/* cube root of y mod p (index j). returns number of roots (0,1,3) and fills r[] */
static int cube_roots(u64 y, int j, u32 *r) {
    u64 p = primes[j];
    y %= p;
    if (y == 0) return 0;                    /* not used: K coprime to p */
    if (p == 2 || p == 3) { r[0] = (u32)y; return 1; }
    if (p % 3 == 2) { r[0] = (u32)powm(y, (2 * p - 1) / 3, p); return 1; }
    if (powm(y, (p - 1) / 3, p) != 1) return 0;
    u64 q = c_q[j], k = c_k[j], h = c_h[j], w = c_w[j]; u32 e = c_e[j];
    u64 x0 = powm(y, k, p);
    u64 W = mulm(powm(x0, 3, p), powm(y, p - 2, p), p);   /* W = x0^3 / y, in <h> */
    /* discrete log of W base h, group order 3^e */
    u64 L = 0, pw3 = 1;
    u64 hinv = powm(h, p - 2, p);
    for (u32 i = 0; i < e; i++) {
        u64 cur = mulm(W, powm(hinv, L, p), p);
        u64 ex = 1; for (u32 t = i + 1; t < e; t++) ex *= 3;
        u64 v = powm(cur, ex, p);
        u64 d;
        if (v == 1) d = 0; else if (v == w) d = 1; else if (v == mulm(w, w, p)) d = 2;
        else { fprintf(stderr, "dlog fail p=%llu\n", (unsigned long long)p); exit(1); }
        L += d * pw3; pw3 *= 3;
    }
    if (L % 3) { fprintf(stderr, "L%%3 fail\n"); exit(1); }
    u64 x = mulm(x0, powm(hinv, L / 3, p), p);
    if (powm(x, 3, p) != y) { fprintf(stderr, "cuberoot fail p=%llu\n", (unsigned long long)p); exit(1); }
    (void)q;
    r[0] = (u32)x; r[1] = (u32)mulm(x, w, p); r[2] = (u32)mulm(r[1], w, p);
    return 3;
}

/* ---------- trial-division powerful test ---------- */
static int powerful_td(u128 x) {
    if (x == 0) return 0;
    if ((x & 1) == 0) {
        int v = 0; while ((x & 1) == 0) { x >>= 1; v++; }
        if (v == 1) return 0;
    }
    if (x == 1) return 1;
    u64 f = iroot_k(x, 5);
    int j = 1;
    for (;;) {
        /* process primes in blocks of 4 while primes[j+3] <= f */
        while (j + 3 < nprimes && primes[j + 3] <= f) {
            int d0 = x * pinv[j] <= plim[j];
            int d1 = x * pinv[j + 1] <= plim[j + 1];
            int d2 = x * pinv[j + 2] <= plim[j + 2];
            int d3 = x * pinv[j + 3] <= plim[j + 3];
            if (d0 | d1 | d2 | d3) break;
            j += 4;
        }
        if (j >= nprimes) { fprintf(stderr, "prime table too small\n"); exit(1); }
        if (primes[j] > f) break;
        if (x * pinv[j] <= plim[j]) {
            x *= pinv[j];
            if (!(x * pinv[j] <= plim[j])) return 0;   /* exponent exactly 1 */
            do { x *= pinv[j]; } while (x * pinv[j] <= plim[j]);
            if (x == 1) return 1;
            f = iroot_k(x, 5);
        }
        j++;
    }
    return x == 1 || is_square(x) || is_cube(x);
}

/* ---------- global state ---------- */
static u128 gL, gR;                        /* current range (L, R] */
static u64 gP; static int gPidx;           /* sieve primes: primes[1..gPidx-1] <= gP */
static pthread_mutex_t gen_mx = PTHREAD_MUTEX_INITIALIZER, out_mx = PTHREAD_MUTEX_INITIALIZER;
static FILE *hitsf;
static u64 g_c, g_b, g_anext;              /* generator state */
static u64 TDCOST = 1u << 20;

typedef struct { int kind; u64 c, b, b2, a1, a2; } item_t;  /* kind 1 = sieve(b,c,a1..a2), 2 = td(c,b..b2) */

static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static int K_of(u64 b, u64 c, u128 lim, u128 *K) {   /* K = b^4 c^5 if <= lim */
    u128 k = 1;
    for (int i = 0; i < 5; i++) { k *= c; if (k > lim) return 0; }
    for (int i = 0; i < 4; i++) { k *= b; if (k > lim) return 0; }
    *K = k; return 1;
}
static void arange(u128 K, u64 *alo, u64 *ahi) { *alo = iroot_k(gL / K, 3) + 1; *ahi = iroot_k(gR / K, 3); }

static int next_item(item_t *it) {
    pthread_mutex_lock(&gen_mx);
    for (;;) {
        u128 K;
        u128 c5 = (u128)g_c * g_c * g_c * g_c * g_c;
        if (c5 > gR) { pthread_mutex_unlock(&gen_mx); return 0; }
        if (!sqf[g_c]) { g_c++; g_b = 1; g_anext = 0; continue; }
        if (!K_of(g_b, g_c, gR, &K)) { g_c++; g_b = 1; g_anext = 0; continue; }
        if (!sqf[g_b] || gcd64(g_b, g_c) != 1) { g_b++; continue; }
        u64 alo, ahi; arange(K, &alo, &ahi);
        u64 A = ahi >= alo ? ahi - alo + 1 : 0;
        if (!TD_ONLY && A >= SIEVE_MIN) {
            u64 s = g_anext ? g_anext : alo;
            u64 e = s + CHUNK - 1; if (e > ahi) e = ahi;
            it->kind = 1; it->b = g_b; it->c = g_c; it->a1 = s; it->a2 = e;
            if (e == ahi) { g_b++; g_anext = 0; } else g_anext = e + 1;
            pthread_mutex_unlock(&gen_mx); return 1;
        }
        /* td group */
        u64 cost = 0, b = g_b;
        it->kind = 2; it->c = g_c; it->b = g_b;
        for (;;) {
            if (!K_of(b, g_c, gR, &K)) break;
            if (sqf[b] && gcd64(b, g_c) == 1) {
                u64 lo, hi; arange(K, &lo, &hi);
                cost += 8 + (hi >= lo ? hi - lo + 1 : 0);
            } else cost += 1;
            b++;
            if (cost >= TDCOST) break;
        }
        it->b2 = b - 1; g_b = b; g_anext = 0;
        pthread_mutex_unlock(&gen_mx); return 1;
    }
}

static void report_hit(u128 m, int delta, u64 a, u64 b, u64 c) {
    char s[64]; u128_str(m, s);
    pthread_mutex_lock(&out_mx);
    fprintf(hitsf, "%s %+d a=%llu b=%llu c=%llu\n", s, delta, (unsigned long long)a, (unsigned long long)b, (unsigned long long)c);
    fflush(hitsf);
    pthread_mutex_unlock(&out_mx);
}

typedef struct { u64 nm, ntests, nhits, nsieve_a, nsurv, nmis; } stats_t;

static int survives_P(u128 x) {   /* no prime p <= gP divides x exactly once */
    if ((x & 1) == 0) { int v = 0; while ((x & 1) == 0) { x >>= 1; v++; } if (v == 1) return 0; }
    for (int j = 1; j < gPidx; j++) {
        u64 p = primes[j];
        if ((u128)x % p == 0) { x /= p; if (x % p != 0) return 0; while (x % p == 0) x /= p; }
    }
    return 1;
}
static void do_td(item_t *it, stats_t *st) {
    for (u64 b = it->b; b <= it->b2; b++) {
        if (!sqf[b] || gcd64(b, it->c) != 1) continue;
        u128 K; if (!K_of(b, it->c, gR, &K)) break;
        u64 alo, ahi; arange(K, &alo, &ahi);
        for (u64 a = alo; a <= ahi; a++) {
            u128 m = (u128)a * a * a * K;
            st->nm++;
            for (int d = -1; d <= 1; d += 2) {
                if (m == 1 && d == -1) continue;
                st->ntests++;
                if (powerful_td(m + d)) { st->nhits++; report_hit(m, d, a, b, it->c); }
                st->nsurv += survives_P(m + d);
            }
        }
    }
}

typedef struct { u32 r[3]; int nr; } roots_t;

static void do_sieve(item_t *it, stats_t *st, roots_t *R, u128 *rem, uint8_t *bad) {
    u64 b = it->b, c = it->c;
    u128 K; if (!K_of(b, c, gR, &K)) { fprintf(stderr, "K fail\n"); exit(1); }
    /* setup: t_j^3 == K^{-1} mod p_j */
    for (int j = 1; j < gPidx; j++) {
        u64 p = primes[j];
        u64 bm = b % p, cm = c % p;
        if (bm == 0 || cm == 0) { R[j].nr = 0; continue; }
        u64 Km = mulm(powm(bm, 4, p), powm(cm, 5, p), p);
        if (p % 3 == 2) {                    /* t = Km^{(p-2)/3} satisfies t^3 = Km^{p-2} = Km^{-1} */
            u64 t = powm(Km, (p - 2) / 3, p);
            if (mulm(powm(t, 3, p), Km, p) != 1) { fprintf(stderr, "p=2mod3 root fail\n"); exit(1); }
            R[j].r[0] = (u32)t; R[j].nr = 1;
        } else {
            u64 Ki = powm(Km, p - 2, p);
            R[j].nr = cube_roots(Ki, j, R[j].r);
        }
    }
    for (u64 A0 = it->a1; A0 <= it->a2; A0 += SBLK) {
        u64 S = it->a2 - A0 + 1; if (S > SBLK) S = SBLK;
        st->nm += S; st->nsieve_a += S;
        for (int d = -1; d <= 1; d += 2) {
            for (u64 i = 0; i < S; i++) {
                u64 a = A0 + i;
                u128 x = (u128)a * a * a * K + d;
                bad[i] = 0;
                if (x == 0) { bad[i] = 2; rem[i] = 0; continue; }
                if ((x & 1) == 0) { int v = 0; while ((x & 1) == 0) { x >>= 1; v++; } if (v == 1) bad[i] = 1; }
                rem[i] = x;
            }
            for (int j = 1; j < gPidx; j++) {
                int nr = R[j].nr; if (!nr) continue;
                u64 p = primes[j];
                u64 a0m = A0 % p;
                u128 inv = pinv[j], lim = plim[j];
                for (int k = 0; k < nr; k++) {
                    u64 rho = R[j].r[k];
                    if (d == 1) rho = (p - rho) % p;         /* a == -t w^i for delta = +1 */
                    u64 st0 = (rho + p - a0m) % p;
                    for (u64 i = st0; i < S; i += p) {
                        if (bad[i]) continue;
                        u128 y = rem[i] * inv;               /* exact: p | x guaranteed */
                        if (y * p != rem[i]) { fprintf(stderr, "sieve root error\n"); exit(1); }
                        if (!(y * inv <= lim)) { bad[i] = 1; continue; }
                        do { y *= inv; } while (y * inv <= lim);
                        rem[i] = y;
                    }
                }
            }
            for (u64 i = 0; i < S; i++) {
                if (bad[i] == 2) continue;
                st->ntests++;
                u64 aa = A0 + i; u128 xx = (u128)aa * aa * aa * K + d;
                int pw_sieve = !bad[i] && (rem[i] == 1 || is_square(rem[i]) || is_cube(rem[i]));
                if (pw_sieve != powerful_td(xx)) st->nmis++;
                if (bad[i]) continue;
                st->nsurv++;
                u128 r = rem[i];
                if (r == 1 || is_square(r) || is_cube(r)) {
                    u64 a = A0 + i; u128 m = (u128)a * a * a * K;
                    st->nhits++; report_hit(m, d, a, b, c);
                }
            }
        }
    }
}

static void *worker(void *arg) {
    stats_t *st = arg;
    roots_t *R = malloc(sizeof(roots_t) * nprimes);
    u128 *rem = malloc(sizeof(u128) * SBLK); uint8_t *bad = malloc(SBLK);
    item_t it;
    while (next_item(&it)) {
        if (it.kind == 1) do_sieve(&it, st, R, rem, bad); else do_td(&it, st);
    }
    free(R); free(rem); free(bad);
    return NULL;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s N_exp threads outdir [--td-only] [--from Lexp] [--ranges file]\n", argv[0]); return 1; }
    int Nexp = atoi(argv[1]); int T = atoi(argv[2]); const char *out = argv[3];
    int from = 0; int fine_from = 23; u128 Lcustom = 0, Rcustom = 0; int custom = 0;
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "--td-only")) TD_ONLY = 1;
        else if (!strcmp(argv[i], "--from")) from = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--fine")) fine_from = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--sieve-min")) { SIEVE_MIN = strtoull(argv[++i], 0, 10); sieve_min_set = 1; }
        else if (!strcmp(argv[i], "--chunk")) CHUNK = strtoull(argv[++i], 0, 10);
        else if (!strcmp(argv[i], "--range")) { Lcustom = parse_u128(argv[++i]); Rcustom = parse_u128(argv[++i]); custom = 1; }
    }
    init_primes();
    if (!strcmp(out, "--selftest")) {          /* count powerful <= 10^Nexp, then classify stdin numbers */
        u64 lim = (u64)u128_pow10(Nexp), cnt = 0;
        for (u64 x = 1; x <= lim; x++) cnt += powerful_td(x);
        printf("powerful<=10^%d: %llu\n", Nexp, (unsigned long long)cnt);
        char line[128];
        while (fgets(line, sizeof line, stdin)) { u128 x = parse_u128(line); printf("%d\n", powerful_td(x)); }
        return 0;
    }
    u128 N = u128_pow10(Nexp);
    if (custom && Rcustom > N) N = Rcustom;
    sqf_max = iroot_k(N, 4) + 2;
    sqf = malloc(sqf_max + 1); memset(sqf, 1, sqf_max + 1); sqf[0] = 0;
    for (u64 p = 2; p * p <= sqf_max; p++) for (u64 j = p * p; j <= sqf_max; j += p * p) sqf[j] = 0;

    char fn[512];
    snprintf(fn, sizeof fn, "%s/hits.txt", out); hitsf = fopen(fn, "a");
    snprintf(fn, sizeof fn, "%s/progress.log", out);
    /* read completed ranges */
    char done[4096][80]; int ndone = 0;
    FILE *pf = fopen(fn, "r");
    if (pf) { char line[512]; while (fgets(line, sizeof line, pf) && ndone < 4096) { char Ls[64], Rs[64]; if (sscanf(line, "RANGE %63s %63s", Ls, Rs) == 2) snprintf(done[ndone++], 80, "%s %s", Ls, Rs); } fclose(pf); }
    pf = fopen(fn, "a");

    /* build range list */
    u128 Ls[4096], Rs[4096]; int nr = 0;
    if (custom) { Ls[nr] = Lcustom; Rs[nr] = Rcustom; nr++; }
    else {
        for (int k = 0; k < Nexp; k++) {
            if (k < from) continue;
            u128 p10 = u128_pow10(k);
            u128 lo = (k == 0) ? 0 : p10;
            if (k < fine_from) { Ls[nr] = lo; Rs[nr] = p10 * 10; nr++; }
            else for (int j = 1; j <= 9; j++) { Ls[nr] = (j == 1 ? lo : p10 * j); Rs[nr] = p10 * (j + 1); nr++; }
        }
    }
    fprintf(pf, "# start N=10^%d threads=%d td_only=%d sieve_min=%llu chunk=%llu nprimes=%d\n", Nexp, T, TD_ONLY,
            (unsigned long long)SIEVE_MIN, (unsigned long long)CHUNK, nprimes); fflush(pf);
    for (int ri = 0; ri < nr; ri++) {
        char a[64], b[64], key[160]; u128_str(Ls[ri], a); u128_str(Rs[ri], b); snprintf(key, sizeof key, "%s %s", a, b);
        int skip = 0; for (int i = 0; i < ndone; i++) if (!strcmp(done[i], key)) skip = 1;
        if (skip) continue;
        gL = Ls[ri]; gR = Rs[ri];
        gP = iroot_k(gR + 1, 5) + 1;        /* smallest P with P^5 > R+1 */
        gPidx = 1; while (gPidx < nprimes && primes[gPidx] <= gP) gPidx++;
        if (gPidx >= nprimes) { fprintf(stderr, "prime table too small for sieve\n"); return 1; }
        g_c = 1; g_b = 1; g_anext = 0;
        if (!sieve_min_set) SIEVE_MIN = gPidx / 15 > 200 ? gPidx / 15 : 200;
        struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
        pthread_t th[16]; stats_t st[16]; memset(st, 0, sizeof st);
        for (int t = 0; t < T; t++) pthread_create(&th[t], 0, worker, &st[t]);
        stats_t tot = {0};
        for (int t = 0; t < T; t++) { pthread_join(th[t], 0); tot.nm += st[t].nm; tot.ntests += st[t].ntests; tot.nhits += st[t].nhits; tot.nsieve_a += st[t].nsieve_a; tot.nsurv += st[t].nsurv; tot.nmis += st[t].nmis; }
        clock_gettime(CLOCK_MONOTONIC, &t1);
        double el = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
        fprintf(pf, "RANGE %s %s smin=%llu count3full=%llu tests=%llu hits=%llu sieved=%llu surv=%llu mismatch=%llu P=%llu secs=%.1f\n", a, b, (unsigned long long)SIEVE_MIN,
                (unsigned long long)tot.nm, (unsigned long long)tot.ntests, (unsigned long long)tot.nhits,
                (unsigned long long)tot.nsieve_a, (unsigned long long)tot.nsurv, (unsigned long long)tot.nmis, (unsigned long long)gP, el);
        fflush(pf);
    }
    fprintf(pf, "# done\n"); fclose(pf); fclose(hitsf);
    return 0;
}
