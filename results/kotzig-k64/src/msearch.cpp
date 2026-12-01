// msearch: search for perfect 1-factorizations of K_{4m} via Wolfe's merge (Pike 2019, Alg. 1)
// of two starters S1, S2 of Z_q (q = 2m-1) into an even starter E of Z_{2q}, over all
// 2^(m-1) high/low designations.  Requires S1 u S2 to be a Hamilton path of Z_q from
// miss(S1) to miss(S2) (otherwise Algorithm 1 is undefined).
//
// usage: msearch q mode seed seconds [starterfile]
//   mode 0: S1, S2 independent random starters
//   mode 1: S1 random, S2 ranges over all affine images c*S1+t (c unit, t in Z_q)
//   mode 2: S1, S2 range over affine images of starters listed in starterfile (one per line:
//           "x,y x,y ..."), all ordered pairs (S1 from list up to translation, S2 any image)
// Output lines: FOUND <E pairs> | missing a b   and periodic LOG lines.
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cassert>
#include <random>
#include <chrono>
#include <algorithm>
#include <string>
using namespace std;

static int q, m, N, V, I1, I2;
static mt19937_64 rng;
typedef vector<pair<int,int>> Starter;

// ---------- random starter of Z_q (missing element random) ----------
static vector<int> pa; static vector<char> usedD;
static long long genNodes;
static bool genDFS(int left) {
    if (left == 0) return true;
    if (++genNodes > 20000) return false;
    // MRV: element with fewest options vs difference with fewest options
    int best = 1 << 30, bx = -1, bd = -1;
    for (int x = 0; x < q; x++) if (pa[x] == -1) {
        int c = 0; for (int d = 1; d < m; d++) if (!usedD[d]) { if (pa[(x + d) % q] == -1) c++; if (pa[(x - d + q) % q] == -1) c++; }
        if (c < best) { best = c; bx = x; }
    }
    for (int d = 1; d < m; d++) if (!usedD[d]) {
        int c = 0; for (int x = 0; x < q; x++) if (pa[x] == -1 && pa[(x + d) % q] == -1) c++;
        if (c < best) { best = c; bd = d; bx = -1; }
    }
    if (best == 0) return false;
    vector<pair<int,int>> cand;
    if (bd >= 0) { for (int x = 0; x < q; x++) if (pa[x] == -1 && pa[(x + bd) % q] == -1) cand.push_back({x, (x + bd) % q}); }
    else { for (int d = 1; d < m; d++) if (!usedD[d]) { int y = (bx + d) % q; if (pa[y] == -1) cand.push_back({bx, y}); y = (bx - d + q) % q; if (pa[y] == -1) cand.push_back({bx, y}); } }
    shuffle(cand.begin(), cand.end(), rng);
    for (auto [x, y] : cand) {
        int dd = (y - x + q) % q; int d = min(dd, q - dd);
        pa[x] = y; pa[y] = x; usedD[d] = 1;
        if (genDFS(left - 1)) return true;
        pa[x] = pa[y] = -1; usedD[d] = 0;
        if (genNodes > 20000) return false;
    }
    return false;
}
static Starter randomStarter() {
    while (true) {
        pa.assign(q, -1); usedD.assign(m, 0); int r = rng() % q; pa[r] = -2; genNodes = 0;
        if (genDFS(m - 1)) { Starter S; for (int x = 0; x < q; x++) if (pa[x] > x) S.push_back({x, pa[x]}); return S; }
    }
}
static int missingOf(const Starter& S) { vector<char> c(q, 0); for (auto [x, y] : S) c[x] = c[y] = 1; for (int x = 0; x < q; x++) if (!c[x]) return x; return -1; }

// ---------- merge machinery ----------
// walk order along Hamilton path m1 -> m2 of S1 u S2
static int wx[64], wy[64], wd[64], ww[64]; static int L;
static bool buildWalk(const Starter& S1, const Starter& S2) {
    static int p1[64], p2[64];
    for (int x = 0; x < q; x++) p1[x] = p2[x] = -1;
    for (auto [x, y] : S1) { p1[x] = y; p1[y] = x; }
    for (auto [x, y] : S2) { p2[x] = y; p2[y] = x; }
    int m1 = missingOf(S1), x = m1; int use = 2; L = 0; // m1 missing in S1, so first edge from S2
    while (true) {
        int y = (use == 2) ? p2[x] : p1[x];
        if (y < 0) break;
        wx[L] = x; wy[L] = y;
        int dd = (y - x + q) % q; int d = min(dd, q - dd); wd[L] = d;
        // wrap bit: a + eps*d computed in Z_{2q} lands on lift of y with sheet flipped iff x+eps*d leaves [0,q)
        int eps = (dd == d) ? +1 : -1; int t = x + eps * d; ww[L] = (t < 0 || t >= q) ? 1 : 0;
        L++; x = y; use = 3 - use;
        if (L > 2 * m) break;
    }
    return L == 2 * m - 2;
}
// Note: Algorithm 1 starts with a = m1 + q (sheet 1) and the pair of S2 containing m1? In Pike's
// Algorithm the pair is "the sole element y with {x,y} in (S1 u S2)\P"; at m1 only S2 has a pair.

static int mate[128], mate2[128];
static long long masksTested = 0, hits = 0;
static int order_[64], nCond;   // condition order (adaptive): 0..q-1 => F0 u F_{d} with d=idx+1 (d<=q? we use d=1..q), q => M
static inline bool hamCond(int c) {
    // c in [0, q): d = c+1 ; c == q: M condition
    int v = I1, len = 0;
    if (c == q) {
        do { v = mate[v]; len++; v = (v == I1) ? I2 : (v == I2) ? I1 : (v < q ? v + q : v - q); len++; } while (v != I1 && len <= V);
        return len == V;
    }
    int d = c + 1;
    do {
        v = mate[v]; len++;
        // F_d: mate_d(v) = mate(v - d) + d on Z_N, infinities fixed
        int u = (v >= N) ? v : (v - d + N) % N;
        int w = mate[u];
        v = (w >= N) ? w : (w + d) % N;
        len++;
    } while (v != I1 && len <= V);
    return len == V;
}
static void printE(int miss2) {
    printf("FOUND q=%d E=", q);
    for (int v = 0; v < N; v++) if (mate[v] > v && mate[v] < N) printf(" %d,%d", v, mate[v]);
    int a = -1, b = -1; for (int v = 0; v < N; v++) { if (mate[v] == I1) a = v; if (mate[v] == I2) b = v; }
    printf(" | missing %d %d\n", a, b); fflush(stdout);
}
static void testAllMasks(const Starter& S1) {
    int m1 = missingOf(S1);
    int nm = 1 << (m - 1);
    for (int mask = 0; mask < nm; mask++) {
        masksTested++;
        // high bit h for the pair at walk position k: S1 pairs (odd positions k=1,3,..) high iff bit d set,
        // S2 pairs (even positions) high iff bit d clear (opposite designation rule).
        int s = 1;                 // a = m1 + q  (sheet 1)
        for (int k = 0; k < L; k++) {
            int bit = (mask >> (wd[k] - 1)) & 1;
            int fromS2 = (k % 2 == 0);
            int h = fromS2 ? (bit ^ 1) : bit;
            int a = wx[k] + q * s;
            int sb = s ^ ww[k] ^ h;
            int b = wy[k] + q * sb;
            mate[a] = b; mate[b] = a;
            s = sb ^ 1;
        }
        int A = m1, B = wy[L - 1] + q * s;   // unused lifts
        mate[A] = I1; mate[I1] = A; mate[B] = I2; mate[I2] = B;
        bool ok = true;
        for (int i = 0; i < nCond; i++) {
            int c = order_[i];
            if (!hamCond(c)) { ok = false; if (i > 0) { swap(order_[i], order_[i - 1]); } break; }
        }
        if (ok) { hits++; printE(B); }
    }
}

static Starter affine(const Starter& S, int c, int t) { Starter R; for (auto [x, y] : S) R.push_back({(c * x + t) % q, (c * y + t) % q}); return R; }
static int gcd_(int a, int b) { return b ? gcd_(b, a % b) : a; }

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage: msearch q mode seed secs [file]\n"); return 1; }
    q = atoi(argv[1]); int mode = atoi(argv[2]); rng.seed(strtoull(argv[3], 0, 10)); double secs = atof(argv[4]);
    m = (q + 1) / 2; N = 2 * q; V = N + 2; I1 = N; I2 = N + 1;
    // conditions: F0 u F_d for d = 1..q (d and N-d equivalent; d = q is self-paired), plus M.
    nCond = 0; for (int c = 0; c < q; c++) order_[nCond++] = c; order_[nCond++] = q;
    auto t0 = chrono::steady_clock::now();
    auto el = [&]() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
    long long pairsTried = 0, pathsOK = 0; double lastlog = 0;
    vector<Starter> list;
    if (mode == 2) {
        FILE* f = fopen(argv[5], "r"); char buf[4096];
        while (fgets(buf, sizeof buf, f)) { Starter S; char* p = buf; int x, y, k;
            while (sscanf(p, "%d,%d%n", &x, &y, &k) == 2) { S.push_back({x, y}); p += k; }
            if ((int)S.size() == m - 1) list.push_back(S); }
        fclose(f);
        printf("loaded %zu starters\n", list.size());
    }
    printf("START q=%d m=%d mode=%d masks/pair=%d\n", q, m, mode, 1 << (m - 1)); fflush(stdout);
    auto logline = [&](const char* tag) {
        printf("%s t=%.0f pairs=%lld hamPaths=%lld masks=%lld rate=%.3g/s hits=%lld\n", tag, el(), pairsTried, pathsOK, masksTested, masksTested / max(el(), 1e-9), hits); fflush(stdout); };
    if (mode == 0 || mode == 1) {
        while (el() < secs) {
            Starter S1 = randomStarter();
            if (mode == 0) {
                Starter S2 = randomStarter(); pairsTried++;
                if (missingOf(S2) == missingOf(S1) || !buildWalk(S1, S2)) continue;
                pathsOK++; testAllMasks(S1);
            } else {
                for (int c = 1; c < q && el() < secs; c++) if (gcd_(c, q) == 1) for (int t = 0; t < q; t++) {
                    Starter S2 = affine(S1, c, t); pairsTried++;
                    if (missingOf(S2) == missingOf(S1) || !buildWalk(S1, S2)) continue;
                    pathsOK++; testAllMasks(S1);
                }
            }
            if (el() - lastlog > 300) { lastlog = el(); logline("LOG"); }
        }
    } else {
        for (size_t i = 0; i < list.size(); i++) for (size_t j = 0; j < list.size(); j++)
            for (int c = 1; c < q; c++) if (gcd_(c, q) == 1) for (int t = 0; t < q; t++) {
                if (el() > secs) goto done;
                Starter S1 = list[i], S2 = affine(list[j], c, t); pairsTried++;
                if (missingOf(S2) == missingOf(S1) || !buildWalk(S1, S2)) continue;
                pathsOK++; testAllMasks(S1);
                if (el() - lastlog > 300) { lastlog = el(); logline("LOG"); }
            }
    }
done:
    logline("END");
    return 0;
}
