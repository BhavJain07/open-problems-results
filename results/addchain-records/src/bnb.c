// bnb: exact shortest addition chain for a single n (< 2^62) by iterative deepening DFS.
// Pruning (all sound): strictly ascending chains; a_i * 2^(L-i) >= n; at the last step
// the value must equal n. Sums are generated largest-first and deduplicated.
// usage: bnb <n> [Lmin] [Lmax]   prints "L <len> FOUND|NONE" per length and the chain if found.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static uint64_t n, a[128];
static int L;
static long long nodes;

static int dfs(int i) {   // a[0..i] fixed, choose a[i+1]
    if (a[i] == n) return 1;
    if (i == L) return 0;
    int rem = L - i;
    // candidates a[j] + a[k], j >= k, > a[i]
    uint64_t lo = n >> rem; // need a[i+1] * 2^(rem-1) >= n  -> a[i+1] >= ceil(n / 2^(rem-1))
    uint64_t need = (n + (1ULL << (rem - 1)) - 1) >> (rem - 1);
    (void)lo;
    nodes++;
    if (rem == 1) {
        // need a[j] + a[k] == n
        for (int j = i; j >= 0; j--) {
            if (2 * a[j] < n) break;
            uint64_t t = n - a[j];
            int lo2 = 0, hi = j;
            while (lo2 <= hi) { int m = (lo2 + hi) >> 1; if (a[m] == t) { a[i + 1] = n; return 1; } if (a[m] < t) lo2 = m + 1; else hi = m - 1; }
        }
        return 0;
    }
    uint64_t last = UINT64_MAX;
    // enumerate sums in decreasing order approximately: j from i down, k from j down
    // collect, sort, dedupe
    static uint64_t buf[64][8192];
    uint64_t *c = buf[i]; int nc = 0;
    for (int j = i; j >= 0; j--) {
        if (2 * a[j] < need) break;
        for (int k = j; k >= 0; k--) {
            uint64_t s = a[j] + a[k];
            if (s <= a[i]) break;
            if (s < need) break;
            if (s > n) continue;
            c[nc++] = s;
        }
    }
    // sort descending
    for (int x = 1; x < nc; x++) { uint64_t v = c[x]; int y = x; while (y > 0 && c[y - 1] < v) { c[y] = c[y - 1]; y--; } c[y] = v; }
    for (int x = 0; x < nc; x++) {
        if (c[x] == last) continue;
        last = c[x];
        a[i + 1] = c[x];
        if (dfs(i + 1)) return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    n = strtoull(argv[1], 0, 0);
    int lmin = argc > 2 ? atoi(argv[2]) : 1, lmax = argc > 3 ? atoi(argv[3]) : 100;
    a[0] = 1;
    for (L = lmin; L <= lmax; L++) {
        nodes = 0;
        int r = (n == 1) ? 1 : dfs(0);
        printf("L %d %s nodes %lld\n", L, r ? "FOUND" : "NONE", nodes);
        fflush(stdout);
        if (r) {
            for (int i = 0; i <= L && (i == 0 || a[i - 1] != n); i++) printf("%llu ", (unsigned long long)a[i]);
            printf("\n");
            return 0;
        }
    }
    return 0;
}
