// osearch: generic randomized DFS (with restarts) for a base 1-factor F0 whose orbit under a
// group H (plus an optional H-invariant factor M) is a PERFECT 1-factorization.
// Instance produced by mkinst.py.  For each condition c the union F0 u g_c F0 (or F0 u M) is
// maintained as a set of vertex-disjoint paths; a pair is rejected as soon as it closes a cycle
// on fewer than V vertices.  Every leaf reached is therefore a perfect 1-factorization.
//
// usage: osearch <instance> <seed> <seconds> <nodes-per-restart> [stopOnFirst=0] [logEverySec=600]
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <climits>
#include <random>
#include <chrono>
#include <algorithm>
using namespace std;

static int V, NC, C, NP;               // vertices, classes, conditions, pairs to place
static vector<pair<int,int>> pre;
static vector<vector<int>> cls;
static vector<vector<pair<int,int>>> classEdges;
static vector<int> ctyp;
static vector<vector<int>> g;            // perm (type 0) or M partner (type 1)
static vector<int> freeV;
static vector<int> oth, ln;              // flattened [c*V + v]
struct Tr { int idx, o, l; };
static vector<Tr> trail;
static vector<int> partner; static vector<char> usedC;
static mt19937_64 rng; static long long nodes, budget; static int found = 0, depthMax = 0;
static vector<long long> hist;

static inline bool addEdge(int c, int a, int b) {
    int base = c * V; int *O = oth.data() + base, *L = ln.data() + base;
    if (O[a] == b) return L[a] == V;
    int A = O[a], B = O[b], l = L[a] + L[b];
    trail.push_back({base + A, O[A], L[A]}); trail.push_back({base + B, O[B], L[B]});
    O[A] = B; O[B] = A; L[A] = l; L[B] = l;
    return true;
}
static inline void undoTo(size_t p) { while (trail.size() > p) { Tr t = trail.back(); trail.pop_back(); oth[t.idx] = t.o; ln[t.idx] = t.l; } }

static bool addPairAll(int x, int y) {
    for (int c = 0; c < C; c++) {
        if (!addEdge(c, x, y)) return false;
        if (ctyp[c] == 0 && !addEdge(c, g[c][x], g[c][y])) return false;
    }
    return true;
}

static void reset() {
    trail.clear();
    oth.assign((size_t)C * V, 0); ln.assign((size_t)C * V, 1);
    for (int c = 0; c < C; c++) for (int v = 0; v < V; v++) oth[c * V + v] = v;
    for (int c = 0; c < C; c++) {
        if (ctyp[c] == 1) for (int v = 0; v < V; v++) if (g[c][v] > v) { bool ok = addEdge(c, v, g[c][v]); assert(ok); }
        for (auto [a, b] : pre) {
            bool ok = addEdge(c, a, b); assert(ok);
            if (ctyp[c] == 0) { ok = addEdge(c, g[c][a], g[c][b]); assert(ok); }
        }
    }
    trail.clear();
    partner.assign(V, -2); for (int v : freeV) partner[v] = -1;
    usedC.assign(NC, 0);
}

static void candidates(vector<pair<int,int>>& out) {
    out.clear(); int best = INT_MAX, bx = -1, bc = -1;
    for (int x : freeV) if (partner[x] == -1) {
        int cnt = 0; const int* row = cls[x].data();
        for (int y : freeV) if (partner[y] == -1 && row[y] >= 0 && !usedC[row[y]]) cnt++;
        if (cnt < best) { best = cnt; bx = x; if (!cnt) return; }
    }
    if (bx < 0) return;
    for (int k = 0; k < NC; k++) if (!usedC[k]) {
        int cnt = 0;
        for (auto [a, b] : classEdges[k]) if (partner[a] == -1 && partner[b] == -1) cnt++;
        if (cnt < best) { best = cnt; bc = k; bx = -1; if (!cnt) return; }
    }
    if (bc >= 0) { for (auto [a, b] : classEdges[bc]) if (partner[a] == -1 && partner[b] == -1) out.push_back({a, b}); }
    else { const int* row = cls[bx].data(); for (int y : freeV) if (partner[y] == -1 && row[y] >= 0 && !usedC[row[y]]) out.push_back({bx, y}); }
}

static void report() {
    printf("FOUND");
    for (int x : freeV) if (partner[x] > x) printf(" %d,%d", x, partner[x]);
    printf("\n"); fflush(stdout);
}

static bool dfs(int depth) {
    nodes++; hist[depth]++; if (depth > depthMax) depthMax = depth;
    if (depth == NP) { found++; report(); return true; }
    if (nodes > budget) return false;
    vector<pair<int,int>> cand; candidates(cand);
    shuffle(cand.begin(), cand.end(), rng);
    for (auto [x, y] : cand) {
        size_t p = trail.size();
        if (!addPairAll(x, y)) { undoTo(p); continue; }
        int k = cls[x][y]; partner[x] = y; partner[y] = x; usedC[k] = 1;
        if (dfs(depth + 1)) return true;
        undoTo(p); partner[x] = partner[y] = -1; usedC[k] = 0;
        if (nodes > budget) return false;
    }
    return false;
}

int main(int argc, char** argv) {
    if (argc < 5) { fprintf(stderr, "usage: osearch inst seed secs per [stop] [logsec]\n"); return 1; }
    FILE* f = fopen(argv[1], "r"); if (!f) { perror("inst"); return 1; }
    int P; if (fscanf(f, "%d %d", &V, &P) != 2) return 1;
    pre.resize(P); for (auto& e : pre) if (fscanf(f, "%d %d", &e.first, &e.second) != 2) return 1;
    if (fscanf(f, "%d", &NC) != 1) return 1;
    cls.assign(V, vector<int>(V)); classEdges.assign(NC, {});
    for (int i = 0; i < V; i++) for (int j = 0; j < V; j++) { if (fscanf(f, "%d", &cls[i][j]) != 1) return 1; }
    for (int i = 0; i < V; i++) for (int j = i + 1; j < V; j++) if (cls[i][j] >= 0) { assert(cls[j][i] == cls[i][j]); classEdges[cls[i][j]].push_back({i, j}); }
    if (fscanf(f, "%d", &C) != 1) return 1;
    ctyp.resize(C); g.assign(C, vector<int>(V));
    for (int c = 0; c < C; c++) { if (fscanf(f, "%d", &ctyp[c]) != 1) return 1; for (int v = 0; v < V; v++) if (fscanf(f, "%d", &g[c][v]) != 1) return 1; }
    fclose(f);
    vector<char> inPre(V, 0); for (auto [a, b] : pre) inPre[a] = inPre[b] = 1;
    for (int v = 0; v < V; v++) if (!inPre[v]) freeV.push_back(v);
    NP = freeV.size() / 2; assert(NP == NC);
    rng.seed(strtoull(argv[2], 0, 10));
    double secs = atof(argv[3]); long long per = atoll(argv[4]);
    int stop = argc > 5 ? atoi(argv[5]) : 0; double logsec = argc > 6 ? atof(argv[6]) : 600;
    hist.assign(NP + 1, 0);
    auto t0 = chrono::steady_clock::now();
    auto el = [&]() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
    long long restarts = 0, total = 0; double lastp = 0;
    auto line = [&](const char* tag) {
        printf("%s t=%.0f restarts=%lld nodes=%lld rate=%.3g/s found=%d depthMax=%d hist:", tag, el(), restarts, total, total / max(el(), 1e-9), found, depthMax);
        for (int i = 0; i <= NP; i++) printf(" %lld", hist[i]); printf("\n"); fflush(stdout);
    };
    printf("START V=%d pairs=%d conditions=%d seed=%s per=%lld\n", V, NP, C, argv[2], per); fflush(stdout);
    while (el() < secs) {
        reset(); nodes = 0; budget = per; restarts++;
        dfs(0); total += nodes;
        if (el() - lastp > logsec) { lastp = el(); line("LOG"); }
        if (found && stop) break;
    }
    line("END");
    return 0;
}
