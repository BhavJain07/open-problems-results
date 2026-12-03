// Exhaustive reachability for the symmetric-centre condition SC_D on a bounded window.
// State = set B of placed integers (order inside B is irrelevant for future legality:
// x is legal after B iff every reflection 2x-y (y in B, x centre at level v2(x-y)) lies in B).
// Question: is some superset of the target set T reachable from a start set (with all
// placed values inside [-M, M])?  DFS over sets with memo; candidates = targets plus the
// iterated requirement closure of the pending targets (inside the window).
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <set>
#include <unordered_set>
#include <algorithm>
#include <bitset>
using namespace std;
typedef long long ll;
static const int MAXW = 1024;
typedef bitset<MAXW> BS;
static int M;
static string pat;
static inline int idx(ll x) { return (int)(x + M); }
static inline int v2(ll n) { return __builtin_ctzll((unsigned long long)(n < 0 ? -n : n)); }
static inline int bitk(ll x, int k) { return k >= 62 ? (x < 0) : (int)((x >> k) & 1); }
static inline bool centre(ll x, int k) { return bitk(x, k) == pat[k % pat.size()] - '0'; }

struct H { size_t operator()(const BS& b) const { return hash<BS>()(b); } };
static unordered_set<BS, H> seen;
static vector<ll> T;
static long long nodes, nodelimit;
static vector<ll> bestW; static int bestCov = -1;

// requirements of x w.r.t. B; returns false if some requirement is outside window
static bool reqs(const BS& B, ll x, vector<ll>& out) {
    out.clear();
    for (ll y = -M; y <= M; y++) if (B[idx(y)]) {
        int k = v2(x - y);
        if (centre(x, k)) {
            ll z = 2 * x - y;
            if (z < -M || z > M) return false;
            if (!B[idx(z)]) out.push_back(z);
        }
    }
    return true;
}

static vector<ll> W;
static bool FULL=false;
static bool dfs(BS& B) {
    if (++nodes > nodelimit) return false;
    if (!seen.insert(B).second) return false;
    int cov = 0; for (ll t : T) if (B[idx(t)]) cov++;
    if (cov > bestCov) { bestCov = cov; bestW = W; }
    if (cov == (int)T.size()) return true;
    // candidate set: closure of requirements of pending targets
    set<ll> cand; vector<ll> stack, r;
    for (ll t : T) if (!B[idx(t)]) stack.push_back(t);
    set<ll> vis;
    while (!stack.empty()) {
        ll x = stack.back(); stack.pop_back();
        if (vis.count(x)) continue; vis.insert(x);
        if (!reqs(B, x, r)) continue;      // x needs something outside the window
        if (r.empty()) cand.insert(x);
        for (ll z : r) stack.push_back(z);
    }
    if (FULL) { cand.clear(); for (ll x=-M;x<=M;x++) if(!B[idx(x)]){ if(reqs(B,x,r)&&r.empty()) cand.insert(x);} }
    for (ll x : cand) {
        B[idx(x)] = 1; W.push_back(x);
        if (dfs(B)) return true;
        B[idx(x)] = 0; W.pop_back();
    }
    return false;
}

int main(int argc, char** argv) {
    if (getenv("FULL")) FULL=true;
    pat = argv[1]; M = atoi(argv[2]); nodelimit = atoll(argv[3]);
    // targets: argv[4] = n meaning [-n,n]; optional start word argv[5..]
    int n = atoi(argv[4]);
    for (int i = -n; i <= n; i++) T.push_back(i);
    BS B;
    for (int i = 5; i < argc; i++) { ll x = atoll(argv[i]); vector<ll> r; if(!reqs(B,x,r)||!r.empty()){printf("start word illegal at %lld\n",x);return 1;} B[idx(x)] = 1; W.push_back(x); }
    bool ok = dfs(B);
    printf("pattern %s M=%d target [-%d,%d]: %s  nodes=%lld states=%zu bestcov=%d/%zu\n", pat.c_str(), M, n, n,
           ok ? "REACHED" : (nodes > nodelimit ? "LIMIT" : "UNREACHABLE(in window)"), nodes, seen.size(), bestCov, T.size());
    const vector<ll>& out = ok ? W : bestW;
    printf("word:"); for (ll x : out) printf(" %lld", x); printf("\n");
}
