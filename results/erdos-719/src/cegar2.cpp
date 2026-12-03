// Threshold CEGAR for Erdos #719 (r=3).
// Decide S(n,m,k): "every 3-graph G on [n] with at least m edges contains k edge-disjoint K_4^3".
// Master (CaDiCaL incremental): x_e for triples; sum x >= m (totalizer, upper direction);
//   lex-leader symmetry breaking for all transpositions; for every k-packing P in the cut set
//   the clause  OR_{Q in P} OR_{e subset Q} -x_e   (P is not entirely contained in G).
// Oracle: find a k-packing in the master's G (randomised greedy, then exact SAT).
//   If none exists, G is a witness that S(n,m,k) fails and it is printed.
// UNSAT of the master proves S(n,m,k).  Cuts are appended to cutfile (checkpoint / certificate data).
// Usage: cegar2 n m k cutfile [seeds] [extend(0/1)] [k4max(-1=off)] [tn tprev1 tprev2]
#include "cadical.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <numeric>
#include <random>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

int n, M, K, N, NQ;
vector<array<int, 3>> tri;
vector<array<int, 4>> quad, qtri;
int tid[20][20][20];
mt19937_64 rng(987654321);
CaDiCaL::Solver *S;
int nv = 0;
vector<int> X;

void build() {
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) { tid[a][b][c] = N++; tri.push_back({a, b, c}); }
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) for (int c = b + 1; c < n; c++) for (int d = c + 1; d < n; d++) {
    quad.push_back({a, b, c, d});
    qtri.push_back({tid[a][b][c], tid[a][b][d], tid[a][c][d], tid[b][c][d]});
  }
  NQ = quad.size();
}
void cl(initializer_list<int> l) { for (int v : l) S->add(v); S->add(0); }

// totalizer, upper direction: returns R with R[j] -> (count >= j+1)
vector<int> tot(const vector<int> &lits) {
  if (lits.size() == 1) return lits;
  size_t h = lits.size() / 2;
  vector<int> A = tot(vector<int>(lits.begin(), lits.begin() + h));
  vector<int> B = tot(vector<int>(lits.begin() + h, lits.end()));
  vector<int> R(A.size() + B.size());
  for (auto &r : R) r = ++nv;
  for (size_t i = 0; i <= A.size(); i++)
    for (size_t j = 0; j <= B.size(); j++) {
      if (i + j < R.size()) {  // upper direction
        S->add(-R[i + j]);
        if (i < A.size()) S->add(A[i]);
        if (j < B.size()) S->add(B[j]);
        S->add(0);
      }
      if (i + j >= 1) {  // lower direction: count(A)>=i and count(B)>=j -> R >= i+j
        S->add(R[i + j - 1]);
        if (i > 0) S->add(-A[i - 1]);
        if (j > 0) S->add(-B[j - 1]);
        S->add(0);
      }
    }
  return R;
}

int TRUEV2;
vector<int> Yv;  // lazily created y_Q <-> AND x
int yvar(int q) {
  if (Yv[q]) return Yv[q];
  int y = ++nv; Yv[q] = y;
  for (int t = 0; t < 4; t++) { S->add(-y); S->add(X[qtri[q][t]]); S->add(0); }
  S->add(y); for (int t = 0; t < 4; t++) S->add(-X[qtri[q][t]]); S->add(0);
  return y;
}
// cut: at most K-1 blocks of the packing P are contained in G
void add_cut(const vector<int> &P) {
  if ((int)P.size() == K) {
    for (int q : P) for (int t = 0; t < 4; t++) S->add(-X[qtri[q][t]]);
    S->add(0);
    return;
  }
  // sequential counter, lower direction: c[j] forced true if >= j of the first i y's are true
  int p = P.size();
  vector<int> prev(K + 1, -TRUEV2); prev[0] = TRUEV2;
  for (int i = 1; i <= p; i++) {
    int y = yvar(P[i - 1]);
    vector<int> cur(K + 1, -TRUEV2); cur[0] = TRUEV2;
    for (int j = 1; j <= min(i, K); j++) {
      int v = ++nv; cur[j] = v;
      if (prev[j] != -TRUEV2) { S->add(-prev[j]); S->add(v); S->add(0); }
      if (j == 1) { S->add(-y); S->add(v); S->add(0); }
      else if (prev[j - 1] != -TRUEV2) { S->add(-y); S->add(-prev[j - 1]); S->add(v); S->add(0); }
    }
    prev = cur;
  }
  S->add(-prev[K]); S->add(0);
}
bool EXTEND = false;

bool sat_packing(const vector<int> &pres, int k, vector<int> &out) {
  int m = pres.size();
  if (k > m) return false;
  CaDiCaL::Solver s;
  int v = m;
  vector<vector<int>> by(N);
  for (int i = 0; i < m; i++) for (int t = 0; t < 4; t++) by[qtri[pres[i]][t]].push_back(i + 1);
  for (int e = 0; e < N; e++) for (size_t a = 0; a < by[e].size(); a++) for (size_t b = a + 1; b < by[e].size(); b++) { s.add(-by[e][a]); s.add(-by[e][b]); s.add(0); }
  int TV = ++v; s.add(TV); s.add(0);
  vector<int> prev(k + 1, -TV); prev[0] = TV;
  for (int i = 1; i <= m; i++) {
    vector<int> cur(k + 1, -TV); cur[0] = TV;
    for (int j = 1; j <= min(i, k); j++) {
      int w = ++v; cur[j] = w;
      s.add(-w); s.add(prev[j]); s.add(i); s.add(0);
      s.add(-w); s.add(prev[j]); s.add(prev[j - 1]); s.add(0);
    }
    prev = cur;
  }
  s.add(prev[k]); s.add(0);
  if (s.solve() != 10) return false;
  out.clear();
  for (int i = 0; i < m; i++) if (s.val(i + 1) > 0) out.push_back(pres[i]);
  return true;
}

int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage: cegar2 n m k cutfile [seeds]\n"); return 1; }
  n = atoi(argv[1]); M = atoi(argv[2]); K = atoi(argv[3]);
  string cutfile = argv[4];
  int seeds = argc > 5 ? atoi(argv[5]) : 0;
  build();
  S = new CaDiCaL::Solver;
  X.resize(N);
  for (int e = 0; e < N; e++) X[e] = ++nv;
  int TRUEV = ++nv; cl({TRUEV});
  TRUEV2 = TRUEV; Yv.assign(NQ, 0);
  EXTEND = argc > 6 && atoi(argv[6]) > 0;
  if (M > N) { printf("UNSAT trivially (m > C(n,3))\n"); return 0; }
  if (M > 0) {
    auto R = tot(X);
    cl({R[M - 1]});
    // WLOG exactly m edges: deleting edges cannot increase nu, so a counterexample with more
    // than m edges yields one with exactly m edges.
    if (M < N) cl({-R[M]});
  }
  for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) {
    int eq = TRUEV;
    for (int e = 0; e < N; e++) {
      array<int, 3> t;
      for (int i = 0; i < 3; i++) { int v = tri[e][i]; t[i] = v == a ? b : v == b ? a : v; }
      sort(t.begin(), t.end());
      int f = tid[t[0]][t[1]][t[2]];
      if (f == e) continue;
      int xe = X[e], zf = X[f];
      cl({-eq, -xe, zf});
      int ne = ++nv;
      cl({-eq, xe, zf, ne});
      cl({-eq, -xe, -zf, ne});
      eq = ne;
    }
  }
  // optional: at most K4MAX copies of K_4^3 in G.  Justified by the averaging lemma: if a packing D
  // of K_n has |D| blocks and k4(G) > (K-1) C(n,4)/|D|, then nu(G) >= K (random relabelling of D).
  int K4MAX = argc > 7 ? atoi(argv[7]) : -1;
  if (K4MAX >= 0) {
    vector<int> ys(NQ);
    for (int q = 0; q < NQ; q++) ys[q] = yvar(q);
    auto R = tot(ys);
    if (K4MAX < NQ) cl({-R[K4MAX]});
  }
  // optional vertex/pair-deletion constraints for witnesses that are ES-counterexamples:
  // f(G) <= e_S(G) + f(G - S) <= e_S(G) + TPREV_|S|, and a witness has f(G) >= TN + 1,
  // so every set S of size 1 (resp. 2) meets at least TN+1-TP1 (resp. TN+1-TP2) edges.
  int TN = argc > 8 ? atoi(argv[8]) : -1, TP1 = argc > 9 ? atoi(argv[9]) : -1, TP2 = argc > 10 ? atoi(argv[10]) : -1;
  if (TN >= 0) {
    for (int a = 0; a < n; a++) for (int b = a; b < n; b++) {
      int need = (a == b) ? TN + 1 - TP1 : TN + 1 - TP2;
      if ((a == b ? TP1 : TP2) < 0 || need <= 0) continue;
      vector<int> lits;
      for (int e = 0; e < N; e++) { auto &t = tri[e]; bool hit = false; for (int i = 0; i < 3; i++) if (t[i] == a || t[i] == b) hit = true; if (hit) lits.push_back(X[e]); }
      if (need > (int)lits.size()) { S->add(0); continue; }
      auto R = tot(lits); cl({R[need - 1]});
    }
  }
  long long ncuts = 0;
  {
    ifstream in(cutfile); string line;
    while (getline(in, line)) {
      istringstream ss(line); string tok; vector<int> P;
      while (ss >> tok) {
        int a, b, c, d;
        if (sscanf(tok.c_str(), "%d.%d.%d.%d", &a, &b, &c, &d) != 4) continue;
        for (int q = 0; q < NQ; q++) if (quad[q] == array<int, 4>{a, b, c, d}) { P.push_back(q); break; }
      }
      if (!P.empty()) { add_cut(P); ncuts++; }
    }
  }
  FILE *cf = fopen(cutfile.c_str(), "a");
  auto write_cut = [&](const vector<int> &P) {
    for (int q : P) fprintf(cf, "%d.%d.%d.%d ", quad[q][0], quad[q][1], quad[q][2], quad[q][3]);
    fprintf(cf, "\n"); fflush(cf);
  };
  vector<int> allq(NQ); iota(allq.begin(), allq.end(), 0);
  for (int s = 0; s < seeds; s++) {  // random k-packings of K_n
    shuffle(allq.begin(), allq.end(), rng);
    vector<char> used(N, 0); vector<int> P;
    for (int q : allq) {
      auto &e = qtri[q];
      if (used[e[0]] || used[e[1]] || used[e[2]] || used[e[3]]) continue;
      used[e[0]] = used[e[1]] = used[e[2]] = used[e[3]] = 1; P.push_back(q);
      if (!EXTEND && (int)P.size() == K) break;
    }
    if ((int)P.size() >= K) { add_cut(P); write_cut(P); ncuts++; }
  }
  auto t0 = chrono::steady_clock::now();
  for (long long it = 0;; it++) {
    int r = S->solve();
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    if (r == 20) { printf("UNSAT n=%d m=%d k=%d: every G with >= m edges has nu >= k. iters=%lld cuts=%lld time=%.1fs\n", n, M, K, it, ncuts, el); return 0; }
    vector<char> G(N); int m = 0;
    for (int e = 0; e < N; e++) { G[e] = S->val(X[e]) > 0; m += G[e]; }
    vector<int> pres;
    for (int q = 0; q < NQ; q++) if (G[qtri[q][0]] && G[qtri[q][1]] && G[qtri[q][2]] && G[qtri[q][3]]) pres.push_back(q);
    int added = 0;
    for (int tr = 0; tr < 200 && added < 8; tr++) {
      shuffle(pres.begin(), pres.end(), rng);
      vector<char> used(N, 0); vector<int> P;
      for (int q : pres) {
        auto &e = qtri[q];
        if (used[e[0]] || used[e[1]] || used[e[2]] || used[e[3]]) continue;
        used[e[0]] = used[e[1]] = used[e[2]] = used[e[3]] = 1; P.push_back(q);
        if ((int)P.size() == K) break;
      }
      if ((int)P.size() == K) {
        if (EXTEND) {  // first extend inside G, then inside K_n, to a maximal packing
          for (int q : pres) { auto &e = qtri[q]; if (used[e[0]] || used[e[1]] || used[e[2]] || used[e[3]]) continue; used[e[0]] = used[e[1]] = used[e[2]] = used[e[3]] = 1; P.push_back(q); }
          shuffle(allq.begin(), allq.end(), rng);
          for (int q : allq) { auto &e = qtri[q]; if (used[e[0]] || used[e[1]] || used[e[2]] || used[e[3]]) continue; used[e[0]] = used[e[1]] = used[e[2]] = used[e[3]] = 1; P.push_back(q); }
        }
        add_cut(P); write_cut(P); ncuts++; added++;
      }
    }
    if (!added) {
      vector<int> P;
      if (sat_packing(pres, K, P)) { add_cut(P); write_cut(P); ncuts++; }
      else {
        printf("WITNESS n=%d m=%d nu<%d\nEDGES", n, m, K);
        for (int e = 0; e < N; e++) if (G[e]) printf(" %d.%d.%d", tri[e][0], tri[e][1], tri[e][2]);
        printf("\n"); return 2;
      }
    }
    if (it % 50 == 0) { fprintf(stderr, "it %lld m=%d pres=%zu cuts=%lld t=%.1fs\n", it, m, pres.size(), ncuts, el); }
  }
}
