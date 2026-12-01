// sa: simulated annealing for a perfect base factor F0 (same instance format as osearch).
// State: any perfect matching of the free vertices using only allowed edges (cls >= 0).
// Energy: A * (#edge classes not used) + sum_c (#cycles(F0 u g_c F0) - 1),
// where for repeated classes the second factor may share edges with F0 (2-cycles count).
// Energy 0  <=>  F0's orbit is a perfect 1-factorization.
// Move: pick two pairs {a,b},{c,d} -> {a,c},{b,d} or {a,d},{b,c}; Metropolis acceptance.
//
// usage: sa <instance> <seed> <seconds> <A> <T0> <T1> <sweepMoves>
//   temperature decays geometrically from T0 to T1 over sweepMoves moves, then restarts (reheat).
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <cmath>
#include <random>
#include <chrono>
#include <algorithm>
using namespace std;

static int V, NC, C, NP;
static vector<pair<int,int>> pre;
static vector<vector<int>> cls;
static vector<int> ctyp; static vector<vector<int>> g, ginv;
static vector<int> freeV;

static int mate[256];
static vector<int> clsCnt;
static vector<int> cyc;      // per-condition cycle count
static int missing;

static int cyclesOf(int c) {
    // union of F0 (mate) and second factor
    static int seen[256]; static int stamp = 0; stamp++;
    const int* G = g[c].data(); const int* Gi = ginv[c].data();
    int cnt = 0;
    for (int s = 0; s < V; s++) if (seen[s] != stamp) {
        cnt++; int v = s; int use = 0;
        do {
            seen[v] = stamp;
            if (use == 0) v = mate[v];
            else v = (ctyp[c] == 0) ? G[mate[Gi[v]]] : G[v];
            use ^= 1;
        } while (!(v == s && use == 0));
    }
    return cnt;
}

int main(int argc, char** argv) {
    if (argc < 8) { fprintf(stderr, "usage: sa inst seed secs A T0 T1 sweep\n"); return 1; }
    FILE* f = fopen(argv[1], "r"); if (!f) return 1;
    int P; if (fscanf(f, "%d %d", &V, &P) != 2) return 1;
    pre.resize(P); for (auto& e : pre) if (fscanf(f, "%d %d", &e.first, &e.second) != 2) return 1;
    if (fscanf(f, "%d", &NC) != 1) return 1;
    cls.assign(V, vector<int>(V));
    for (int i = 0; i < V; i++) for (int j = 0; j < V; j++) if (fscanf(f, "%d", &cls[i][j]) != 1) return 1;
    if (fscanf(f, "%d", &C) != 1) return 1;
    ctyp.resize(C); g.assign(C, vector<int>(V)); ginv.assign(C, vector<int>(V));
    for (int c = 0; c < C; c++) { if (fscanf(f, "%d", &ctyp[c]) != 1) return 1; for (int v = 0; v < V; v++) if (fscanf(f, "%d", &g[c][v]) != 1) return 1;
        for (int v = 0; v < V; v++) ginv[c][g[c][v]] = v; }
    fclose(f);
    vector<char> inPre(V, 0); for (auto [a, b] : pre) { inPre[a] = inPre[b] = 1; mate[a] = b; mate[b] = a; }
    for (int v = 0; v < V; v++) if (!inPre[v]) freeV.push_back(v);
    NP = freeV.size() / 2;
    mt19937_64 rng(strtoull(argv[2], 0, 10));
    double secs = atof(argv[3]); double A = atof(argv[4]); double T0 = atof(argv[5]), T1 = atof(argv[6]); long long sweep = atoll(argv[7]);
    auto t0 = chrono::steady_clock::now();
    auto el = [&]() { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
    uniform_real_distribution<double> U(0, 1);
    long long moves = 0; int found = 0; int bestEver = 1 << 30; long long rounds = 0;
    vector<int> pairsA(NP), pairsB(NP); // pair list: pairsA[i]-pairsB[i]
    vector<int> newc(C);
    double lastlog = 0;
    printf("START V=%d pairs=%d conditions=%d\n", V, NP, C); fflush(stdout);
    while (el() < secs) {
        rounds++;
        // random initial matching with allowed edges
        bool ok;
        do {
            vector<int> fv = freeV; shuffle(fv.begin(), fv.end(), rng); ok = true;
            for (int i = 0; i < NP; i++) { pairsA[i] = fv[2 * i]; pairsB[i] = fv[2 * i + 1]; if (cls[fv[2*i]][fv[2*i+1]] < 0) ok = false; }
        } while (!ok);
        for (int i = 0; i < NP; i++) { mate[pairsA[i]] = pairsB[i]; mate[pairsB[i]] = pairsA[i]; }
        clsCnt.assign(NC, 0); for (int i = 0; i < NP; i++) clsCnt[cls[pairsA[i]][pairsB[i]]]++;
        missing = 0; for (int k = 0; k < NC; k++) if (!clsCnt[k]) missing++;
        cyc.assign(C, 0); int csum = 0; for (int c = 0; c < C; c++) { cyc[c] = cyclesOf(c); csum += cyc[c] - 1; }
        double E = A * missing + csum; int bestRound = 1 << 30;
        double T = T0, decay = pow(T1 / T0, 1.0 / sweep);
        for (long long it = 0; it < sweep; it++, T *= decay) {
            moves++;
            int i = rng() % NP, j = rng() % NP; if (i == j) continue;
            int a = pairsA[i], b = pairsB[i], c2 = pairsA[j], d = pairsB[j];
            if (rng() & 1) swap(c2, d);           // new pairs {a,c2},{b,d}
            int k1 = cls[a][c2], k2 = cls[b][d]; if (k1 < 0 || k2 < 0) continue;
            int o1 = cls[a][b], o2 = cls[c2][d];
            // class delta
            int dm = 0;
            clsCnt[o1]--; if (!clsCnt[o1]) dm++;
            clsCnt[o2]--; if (!clsCnt[o2]) dm++;
            if (!clsCnt[k1]) dm--; clsCnt[k1]++;
            if (!clsCnt[k2]) dm--; clsCnt[k2]++;
            mate[a] = c2; mate[c2] = a; mate[b] = d; mate[d] = b;
            int ns = 0; for (int c = 0; c < C; c++) { newc[c] = cyclesOf(c); ns += newc[c] - 1; }
            double En = A * (missing + dm) + ns;
            if (En <= E || U(rng) < exp((E - En) / T)) {
                E = En; missing += dm; csum = ns; for (int c = 0; c < C; c++) cyc[c] = newc[c];
                pairsA[i] = a; pairsB[i] = c2; pairsA[j] = b; pairsB[j] = d;
                int ie = (int)lround(E);
                if (ie < bestRound) bestRound = ie;
                if (ie < bestEver) bestEver = ie;
                if (missing == 0 && csum == 0) {
                    found++; printf("FOUND"); for (int x : freeV) if (mate[x] > x) printf(" %d,%d", x, mate[x]); printf("\n"); fflush(stdout);
                    break;
                }
            } else {
                // revert
                clsCnt[k1]--; clsCnt[k2]--; clsCnt[o1]++; clsCnt[o2]++;
                mate[a] = b; mate[b] = a; mate[c2] = d; mate[d] = c2;
            }
        }
        if (el() - lastlog > 120) { lastlog = el();
            printf("LOG t=%.0f rounds=%lld moves=%lld rate=%.3g/s lastRoundBest=%d bestEver=%d found=%d\n", el(), rounds, moves, moves / el(), bestRound, bestEver, found); fflush(stdout); }
    }
    printf("END t=%.0f rounds=%lld moves=%lld bestEver=%d found=%d\n", el(), rounds, moves, bestEver, found);
    return 0;
}
