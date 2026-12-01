// pstart: randomized DFS (with restarts) for perfect starters in a group G of odd order n.
// A starter S is a perfect matching of G\{e} whose "differences" {x^-1 y, y^-1 x} partition G\{e}.
// Factors F_g = gS u {{g,inf}}; the 1-factorization of K_{n+1} is perfect iff
// F_e u F_d is a Hamilton cycle for one d from each pair {d, d^-1}.
// Pruning: for every such d we maintain the path structure of the partial union
// F_e u F_d and reject a pair as soon as it closes a cycle shorter than n+1.
//
// usage: pstart <table-file> <seed> <seconds> <nodes-per-restart> [mode]
//   mode 0 (default): DFS with restarts, prints every perfect starter found.
//   mode 1: Knuth tree-size estimator (random probes), prints estimates.
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <climits>
#include <random>
#include <chrono>
#include <algorithm>
using namespace std;

static int n, V, INF, m;
static vector<vector<int>> T;   // mul table
static vector<int> inv_;
static vector<int> D;            // condition representatives
static vector<vector<int>> L;    // L[c][x] = D[c]*x  (left translate), with L[c][INF]=INF
// path structure per condition
static vector<vector<int>> oth, len_;
struct Tr { int c, v, o, l; };
static vector<Tr> trail;
static vector<int> partner;      // -1 if uncovered
static vector<char> usedDiff;
static mt19937_64 rng;
static long long nodes = 0;

static inline bool addEdge(int c, int a, int b) {
    int *O = oth[c].data(), *Ln = len_[c].data();
    if (O[a] == b) {                       // closes a cycle
        return Ln[a] == V;
    }
    int A = O[a], B = O[b], l = Ln[a] + Ln[b];
    trail.push_back({c, A, O[A], Ln[A]});
    trail.push_back({c, B, O[B], Ln[B]});
    O[A] = B; O[B] = A; Ln[A] = l; Ln[B] = l;
    return true;
}
static inline void undoTo(size_t pos) {
    while (trail.size() > pos) {
        Tr t = trail.back(); trail.pop_back();
        oth[t.c][t.v] = t.o; len_[t.c][t.v] = t.l;
    }
}
static inline int diff(int x, int y) { return T[inv_[x]][y]; }

static bool place(int x, int y) {
    size_t pos = trail.size();
    for (int c = 0; c < m; c++) {
        if (!addEdge(c, x, y) || !addEdge(c, L[c][x], L[c][y])) { undoTo(pos); return false; }
    }
    partner[x] = y; partner[y] = x;
    int d1 = diff(x, y), d2 = diff(y, x);
    usedDiff[d1] = usedDiff[d2] = 1;
    return true;
}
static void unplace(int x, int y, size_t pos) {
    undoTo(pos);
    partner[x] = partner[y] = -1;
    usedDiff[diff(x, y)] = usedDiff[diff(y, x)] = 0;
}

static void init(const char* fn) {
    FILE* f = fopen(fn, "r");
    if (!f) { perror("table"); exit(1); }
    if (fscanf(f, "%d", &n) != 1) exit(1);
    T.assign(n, vector<int>(n));
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (fscanf(f, "%d", &T[i][j]) != 1) exit(1);
    fclose(f);
    V = n + 1; INF = n; m = (n - 1) / 2;
    inv_.assign(n, -1);
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (T[i][j] == 0) inv_[i] = j;
    vector<char> seen(n, 0);
    for (int d = 1; d < n; d++) if (!seen[d]) { D.push_back(d); seen[d] = seen[inv_[d]] = 1; }
    assert((int)D.size() == m);
    L.assign(m, vector<int>(V));
    for (int c = 0; c < m; c++) { for (int x = 0; x < n; x++) L[c][x] = T[D[c]][x]; L[c][INF] = INF; }
}

static void reset() {
    trail.clear();
    oth.assign(m, vector<int>(V)); len_.assign(m, vector<int>(V, 1));
    for (int c = 0; c < m; c++) for (int v = 0; v < V; v++) oth[c][v] = v;
    for (int c = 0; c < m; c++) { addEdge(c, 0, INF); addEdge(c, D[c], INF); }
    trail.clear();
    partner.assign(n, -1); partner[0] = 0;
    usedDiff.assign(n, 0); usedDiff[0] = 1;
}

// choose branching variable; returns list of candidate pairs (x,y)
static void candidates(vector<pair<int,int>>& out) {
    out.clear();
    int best = INT_MAX, bx = -1, bd = -1;
    for (int x = 1; x < n; x++) if (partner[x] < 0) {
        int cnt = 0;
        for (int y = 1; y < n; y++) if (y != x && partner[y] < 0 && !usedDiff[diff(x, y)]) cnt++;
        if (cnt < best) { best = cnt; bx = x; bd = -1; if (cnt == 0) return; }
    }
    if (bx < 0) return;
    for (int c = 0; c < m; c++) {
        int d = D[c];
        if (usedDiff[d]) continue;
        int cnt = 0;
        for (int x = 1; x < n; x++) if (partner[x] < 0) { int y = T[x][d]; if (y != 0 && partner[y] < 0) cnt++; }
        if (cnt < best) { best = cnt; bd = d; bx = -1; if (cnt == 0) return; }
    }
    if (bd >= 0) {
        for (int x = 1; x < n; x++) if (partner[x] < 0) { int y = T[x][bd]; if (y != 0 && partner[y] < 0) out.push_back({x, y}); }
    } else {
        for (int y = 1; y < n; y++) if (y != bx && partner[y] < 0 && !usedDiff[diff(bx, y)]) out.push_back({bx, y});
    }
}

static long long budget; static int found = 0; static int depthMax = 0;
static vector<long long> depthHist;
static vector<pair<int,int>> cur;

static void report() {
    printf("FOUND");
    for (int x = 1; x < n; x++) if (partner[x] > x) printf(" %d,%d", x, partner[x]);
    printf("\n"); fflush(stdout);
}

static bool dfs(int depth) {
    nodes++; if (depth > depthMax) depthMax = depth;
    depthHist[depth]++;
    if (depth == m) { found++; report(); return true; }
    if (nodes > budget) return false;
    vector<pair<int,int>> cand; candidates(cand);
    shuffle(cand.begin(), cand.end(), rng);
    for (auto [x, y] : cand) {
        size_t pos = trail.size();
        if (!place(x, y)) continue;
        if (dfs(depth + 1)) return true;
        unplace(x, y, pos);
        if (nodes > budget) return false;
    }
    return false;
}

// Knuth estimator: one random probe; returns contributions to node count and leaf (solution) count
static void probe(double& estNodes, double& estSol, int& reach) {
    reset();
    double w = 1; estNodes = 1; estSol = 0; reach = 0;
    for (int depth = 0; depth < m; depth++) {
        vector<pair<int,int>> cand, ok; candidates(cand);
        // filter by place feasibility
        for (auto [x, y] : cand) { size_t pos = trail.size(); if (place(x, y)) { ok.push_back({x, y}); unplace(x, y, pos); } }
        if (ok.empty()) return;
        w *= ok.size(); estNodes += w;
        auto [x, y] = ok[rng() % ok.size()];
        place(x, y); reach = depth + 1;
    }
    estSol = w;
}

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
    init(argv[1]);
    rng.seed(strtoull(argv[2], 0, 10));
    double secs = atof(argv[3]);
    long long per = atoll(argv[4]);
    int mode = argc > 5 ? atoi(argv[5]) : 0;
    depthHist.assign(m + 1, 0);
    auto t0 = chrono::steady_clock::now();
    auto el = [&]() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
    if (mode == 1) {
        long long probes = 0; double sN = 0, sS = 0; vector<long long> reachH(m + 1, 0);
        double lastp = 0;
        while (el() < secs) {
            double a, b; int r; probe(a, b, r); probes++; sN += a; sS += b; reachH[r]++;
            if (el() - lastp > 60) { lastp = el();
                printf("probes %lld estNodes %.3e estSolutions %.3e\n", probes, sN / probes, sS / probes); fflush(stdout); }
        }
        printf("FINAL probes %lld estNodes %.3e estSolutions %.3e\nreach:", probes, sN / probes, sS / probes);
        for (int i = 0; i <= m; i++) printf(" %lld", reachH[i]); printf("\n");
        return 0;
    }
    long long restarts = 0, totalNodes = 0; double lastp = 0;
    while (el() < secs) {
        reset(); nodes = 0; budget = per; restarts++;
        dfs(0); totalNodes += nodes;
        if (el() - lastp > 300) { lastp = el();
            printf("t=%.0f restarts=%lld nodes=%lld rate=%.2e/s found=%d depthMax=%d hist:", el(), restarts, totalNodes, totalNodes / el(), found, depthMax);
            for (int i = 0; i <= m; i++) printf(" %lld", depthHist[i]); printf("\n"); fflush(stdout); }
        if (found && mode == 0 && argc > 6) break;
    }
    printf("END t=%.1f restarts=%lld nodes=%lld found=%d depthMax=%d hist:", el(), restarts, totalNodes, found, depthMax);
    for (int i = 0; i <= m; i++) printf(" %lld", depthHist[i]); printf("\n");
    return 0;
}
