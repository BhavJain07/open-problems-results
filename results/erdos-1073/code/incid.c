// Erdos #1073: find all incidences (n, q, v) with q prime, n < q, q | n!+1,
// restricted to the range needed to enumerate composite u <= X dividing some n!+1:
//   q <= sqrt(X):  all n < q, and v = v_q(n!+1) capped at k where q^k <= X
//   q >  sqrt(X):  n <= X/q (since u = q*m with m >= n+1), v = 1 (q^2 > X)
// q ranges over primes <= X/2.
// Output lines "n q v" to stdout. Usage: incid X nthreads
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <pthread.h>

typedef uint64_t u64;
static u64 X, SQ, QMAX;
static u64 *base; static size_t nbase;
static int NT;
static const u64 SEG = 1u << 22; // numbers per segment (odd only stored)

typedef struct { int id; char *outbuf; size_t len, cap; } targ;

static void emit(targ *t, u64 n, u64 q, int v) {
    if (t->len + 64 > t->cap) { t->cap = t->cap * 2 + 4096; t->outbuf = realloc(t->outbuf, t->cap); }
    t->len += sprintf(t->outbuf + t->len, "%llu %llu %d\n", (unsigned long long)n, (unsigned long long)q, v);
}

static void process_prime(targ *t, u64 q) {
    if (q <= SQ) {
        u64 M = q; int k = 1;
        while (M <= X / q) { M *= q; k++; }
        u64 f = 1; // n! mod M, n from 1
        for (u64 n = 1; n < q; n++) {
            f = (f * n) % M;           // f < 1e11*... f < M <= X, n < q <= SQ: product < 2^64 for X <= ~1e12
            u64 g = f + 1;             // n!+1 mod M (as value in [1, M])
            if (g % q == 0) {
                int v = 0; u64 h = g;
                if (h == M) v = k; else { while (h % q == 0 && v < k) { h /= q; v++; } }
                emit(t, n, q, v);
            }
        }
    } else {
        u64 L = X / q; if (L >= q) L = q - 1;
        double qi = 1.0 / (double)q;
        u64 f = 1;
        for (u64 n = 1; n <= L; n++) {
            u64 p = f * n;   // < q*SQ < 2^64
            u64 c = (u64)((double)p * qi);
            int64_t r = (int64_t)(p - c * q);
            while (r < 0) r += q;
            while ((u64)r >= q) r -= q;
            f = (u64)r;
            if (f == q - 1) emit(t, n, q, 1);
        }
    }
}

static void *worker(void *a) {
    targ *t = a;
    char *seg = malloc(SEG);
    // segment s covers [lo, lo+SEG)
    for (u64 lo = (u64)t->id * SEG; lo <= QMAX; lo += (u64)NT * SEG) {
        u64 hi = lo + SEG; if (hi > QMAX + 1) hi = QMAX + 1;
        memset(seg, 1, hi - lo);
        for (size_t i = 0; i < nbase; i++) {
            u64 p = base[i]; if (p * p >= hi) break;
            u64 s = p * p; if (s < lo) s = ((lo + p - 1) / p) * p;
            for (u64 m = s; m < hi; m += p) seg[m - lo] = 0;
        }
        for (u64 m = lo; m < hi; m++) {
            if (m < 2 || !seg[m - lo]) continue;
            process_prime(t, m);
        }
    }
    free(seg);
    return NULL;
}

int main(int argc, char **argv) {
    X = strtoull(argv[1], 0, 10); NT = argc > 2 ? atoi(argv[2]) : 1;
    SQ = (u64)sqrtl((long double)X); while (SQ * SQ > X) SQ--; while ((SQ + 1) * (SQ + 1) <= X) SQ++;
    QMAX = X / 2;
    u64 B = (u64)sqrtl((long double)QMAX) + 2;
    char *s = calloc(B + 1, 1); base = malloc(sizeof(u64) * (B + 1)); nbase = 0;
    for (u64 i = 2; i <= B; i++) if (!s[i]) { base[nbase++] = i; for (u64 j = i * i; j <= B; j += i) s[j] = 1; }
    pthread_t th[16]; targ ta[16];
    for (int i = 0; i < NT; i++) { ta[i].id = i; ta[i].outbuf = NULL; ta[i].len = ta[i].cap = 0; pthread_create(&th[i], 0, worker, &ta[i]); }
    for (int i = 0; i < NT; i++) { pthread_join(th[i], 0); fwrite(ta[i].outbuf, 1, ta[i].len, stdout); }
    return 0;
}
