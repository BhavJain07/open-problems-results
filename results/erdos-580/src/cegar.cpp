// CEGAR search for a reduced host avoiding a tree T (Erdos #580, vertex form).
//
//   cegar M base.cnf "a-b c-d ..." out.avoid [K] [seed] [cubes.txt]
//
// Loads the base CNF (degree / symmetry-breaking constraints, see gen.py),
// repeatedly solves, extracts the host graph from the model and searches for
// a copy of T.  For each copy found, adds the clause "not all of these edges",
// where edges to leaves whose parent is mapped into L are dropped (the
// leaf-reattachment lemma: an L-vertex has degree m >= |T|, so leaves can be
// re-attached greedily).  Every added clause is written to out.avoid with the
// witnessing map so that an independent checker can verify it.
// Terminates with UNSAT (all avoidance clauses found) or prints a T-free host.
#include "cadical.hpp"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <set>
#include <string>
#include <random>
#include <algorithm>
#include <chrono>
using namespace std;

int m, N, K = 20;
vector<vector<int>> EV;       // edge var for host pair, 0 if impossible
int k;                        // tree size
vector<vector<int>> tadj;
vector<int> isleaf, leafparent;
mt19937 rng(1);

vector<vector<char>> H;       // host adjacency
// search state
vector<int> order, par;       // tree vertices in search order, parent in order
vector<int> mp;               // tree vertex -> host vertex
vector<char> used;
vector<char> needL;           // tree vertex must map to a big vertex (L, or S with deg >= m-1)
vector<int> bigvar;           // S vertex -> var <-> deg(s) >= m-1 (0 if unavailable)
vector<char> bigNow;          // per host vertex: degree >= m-1 in current model
int limit_found;
set<vector<int>> found;
vector<pair<vector<int>, vector<int>>> found_list; // (edge vars, map)
bool core_mode;
bool noleaf = false;  // NOLEAF=1: never drop leaves (for validation when lemma does not apply)
long long nodes, node_limit;

void record() {
  vector<int> vars;
  for (size_t i = 1; i < order.size(); i++) {
    int t = order[i], p = par[i];
    if (!core_mode && !noleaf && isleaf[t] && bigNow[mp[p]]) continue;  // reattachable leaf
    vars.push_back(EV[mp[t]][mp[p]]);
  }
  // S-parents of dropped leaves: clause needs literal -big(s)
  for (int t = 0; t < k; t++) {
    if (!leafparent[t] || mp[t] < m) continue;
    bool dropped = false;
    if (core_mode) dropped = true;
    else if (!noleaf) for (int w : tadj[t]) if (isleaf[w] && bigNow[mp[t]]) dropped = true;
    if (dropped) vars.push_back(bigvar[mp[t]]);
  }
  sort(vars.begin(), vars.end());
  if (found.insert(vars).second) found_list.push_back({vars, mp});
}

void dfs(size_t i) {
  if ((int)found_list.size() >= limit_found || nodes > node_limit) return;
  nodes++;
  if (i == order.size()) { record(); return; }
  int t = order[i];
  // v2: a leaf whose parent is mapped into L is never embedded (Lemma 3 re-attaches it)
  if (!core_mode && !noleaf && i > 0 && isleaf[t] && mp[par[i]] >= 0 && mp[par[i]] < m) {
    mp[t] = -1; dfs(i + 1); return;
  }
  vector<int> cand;
  if (i == 0) { for (int h = 0; h < N; h++) cand.push_back(h); }
  else { int ph = mp[par[i]]; for (int h = 0; h < N; h++) if (H[ph][h]) cand.push_back(h); }
  shuffle(cand.begin(), cand.end(), rng);
  for (int h : cand) {
    if (used[h]) continue;
    if (needL[t] && !bigNow[h]) continue;
    used[h] = 1; mp[t] = h;
    dfs(i + 1);
    used[h] = 0; mp[t] = -1;
    if ((int)found_list.size() >= limit_found || nodes > node_limit) return;
  }
}

void build_order(const vector<char>& inset) {
  // BFS over tree vertices in inset starting from max-degree vertex
  order.clear(); par.clear();
  int root = -1;
  for (int v = 0; v < k; v++) if (inset[v] && (root < 0 || tadj[v].size() > tadj[root].size())) root = v;
  vector<int> pidx(k, -1); vector<char> seen(k, 0);
  order.push_back(root); par.push_back(-1); seen[root] = 1;
  for (size_t q = 0; q < order.size(); q++) {
    int v = order[q];
    for (int w : tadj[v]) if (inset[w] && !seen[w]) { seen[w] = 1; order.push_back(w); par.push_back(v); }
  }
}

int search(int lim) {
  found.clear(); found_list.clear();
  mp.assign(k, -1); used.assign(N, 0);
  // phase 1: core, leaf parents in L
  vector<char> inset(k, 1);
  bool hascore = false;
  for (int v = 0; v < k; v++) if (isleaf[v]) inset[v] = 0; else hascore = true;
  if (k <= 2) { inset.assign(k, 1); hascore = false; }
  if (hascore && !noleaf) {
    build_order(inset);
    needL.assign(k, 0);
    for (int v = 0; v < k; v++) if (leafparent[v]) needL[v] = 1;
    core_mode = true; limit_found = lim; nodes = 0; node_limit = 2000000;
    dfs(0);
    if (!found_list.empty()) return 1;
  }
  // phase 2: full tree, keep only non-reattachable edges
  inset.assign(k, 1);
  build_order(inset);
  needL.assign(k, 0);
  core_mode = false; limit_found = 4000; nodes = 0; node_limit = 50000000;
  dfs(0);
  if (found_list.empty()) return 0;
  sort(found_list.begin(), found_list.end(), [](auto& a, auto& b) { return a.first.size() < b.first.size(); });
  if ((int)found_list.size() > lim) found_list.resize(lim);
  return 2;
}

struct TimeTerm : CaDiCaL::Terminator {
  chrono::steady_clock::time_point t0; double lim;
  bool terminate() override { return chrono::duration<double>(chrono::steady_clock::now() - t0).count() > lim; }
};
int main(int argc, char** argv) {
  if (argc < 5) { fprintf(stderr, "usage\n"); return 1; }
  m = atoi(argv[1]); N = 2 * m;
  if (getenv("NOLEAF")) noleaf = true;
  if (argc > 5) K = atoi(argv[5]);
  if (argc > 6) rng.seed(atoi(argv[6]));
  // edge vars
  EV.assign(N, vector<int>(N, 0));
  int v = 0;
  for (int a = 0; a < m; a++) for (int b = a + 1; b < m; b++) { ++v; EV[a][b] = EV[b][a] = v; }
  for (int a = 0; a < m; a++) for (int s = m; s < N; s++) { ++v; EV[a][s] = EV[s][a] = v; }
  int nedge = v;
  // tree
  vector<pair<int,int>> te;
  { string s = argv[3]; size_t p = 0; while (p < s.size()) { int a, b, c;
      if (sscanf(s.c_str() + p, "%d-%d%n", &a, &b, &c) != 2) break; te.push_back({a, b}); p += c; while (p < s.size() && s[p] == ' ') p++; } }
  k = te.size() + 1;
  tadj.assign(k, {});
  for (auto& e : te) if (e.first < 0 || e.second < 0 || e.first >= k || e.second >= k) { fprintf(stderr, "bad tree\n"); return 2; }
  for (auto& e : te) { tadj[e.first].push_back(e.second); tadj[e.second].push_back(e.first); }
  { vector<char> sn(k, 0); vector<int> st = {0}; sn[0] = 1; int cnt = 1;
    while (!st.empty()) { int x = st.back(); st.pop_back(); for (int y : tadj[x]) if (!sn[y]) { sn[y] = 1; cnt++; st.push_back(y); } }
    if (cnt != k || (k > m && !noleaf)) { fprintf(stderr, "not a tree on <= m vertices\n"); return 2; } }
  isleaf.assign(k, 0); leafparent.assign(k, 0);
  for (int t = 0; t < k; t++) if (tadj[t].size() == 1) isleaf[t] = 1;
  for (int t = 0; t < k; t++) if (isleaf[t]) leafparent[tadj[t][0]] = 1;
  if (k == 2) { /* single edge */ }
  // solver
  CaDiCaL::Solver* S = new CaDiCaL::Solver;
  FILE* f = fopen(argv[2], "r");
  { char line[1 << 16]; while (fgets(line, sizeof line, f)) {
      if (line[0] == 'c' || line[0] == 'p') continue;
      char* q = line; int lit; int n;
      while (sscanf(q, "%d%n", &lit, &n) == 1) { S->add(lit); q += n; } } }
  fclose(f);
  bigvar.assign(N, 0);
  { FILE* g = fopen(argv[2], "r"); char line[1 << 16];
    while (fgets(line, sizeof line, g)) { int s, b; if (sscanf(line, "c big %d %d", &s, &b) == 2) bigvar[s] = b; if (line[0] == 'p') break; }
    fclose(g); }
  bigNow.assign(N, 0);
  FILE* out = fopen(argv[4], "w");
  long long it = 0, ncl = 0; auto t0 = chrono::steady_clock::now();
  H.assign(N, vector<char>(N, 0));
  double tlim = getenv("TLIM") ? atof(getenv("TLIM")) : 1e18;
  TimeTerm term; term.t0 = t0; term.lim = tlim; S->connect_terminator(&term);
  while (true) {
    double el0 = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    if (el0 > tlim) { printf("TIMEOUT iters=%lld clauses=%lld time=%.1f\n", it, ncl, el0); fclose(out); return 0; }
    int r = S->solve();
    if (r == 0) { double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
      printf("TIMEOUT iters=%lld clauses=%lld time=%.1f\n", it, ncl, el); fclose(out); return 0; }
    if (r == 20) {
      double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
      printf("UNSAT iters=%lld clauses=%lld time=%.1f\n", it, ncl, el);
      fprintf(out, "c UNSAT iters=%lld clauses=%lld\n", it, ncl);
      break;
    }
    it++;
    for (int a = 0; a < N; a++) for (int b = 0; b < N; b++) H[a][b] = (EV[a][b] && S->val(EV[a][b]) > 0);
    for (int h = 0; h < N; h++) bigNow[h] = (h < m) || (bigvar[h] && S->val(bigvar[h]) > 0);
    int res = search(K);
    if (res == 0) {
      printf("T-FREE HOST FOUND\n");
      fprintf(out, "c TFREE");
      for (int e = 1; e <= nedge; e++) fprintf(out, " %d", S->val(e) > 0 ? e : -e);
      fprintf(out, "\n");
      fclose(out);
      return 10;
    }
    for (auto& fl : found_list) {
      for (int x : fl.first) { S->add(-x); fprintf(out, "%d ", -x); }
      S->add(0);
      fprintf(out, "0 m");
      for (int t = 0; t < k; t++) fprintf(out, " %d", fl.second[t]);
      fprintf(out, "\n");
      ncl++;
    }
    if (it % 2000 == 0) {
      double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
      fprintf(stderr, "it=%lld clauses=%lld t=%.1f phase=%d\n", it, ncl, el, res);
      fflush(out);
    }
  }
  fclose(out);
  return 20;
}
