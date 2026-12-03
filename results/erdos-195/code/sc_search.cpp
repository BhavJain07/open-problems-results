// Search for omega-listings of Z satisfying the symmetric-centre condition SC_D.
//
// Designation: x is a CENTRE at level k iff bit_k(x) == c[k mod period] (pattern string).
// SC_D for a word: whenever y precedes x, k = v2(x-y) and x is a centre at level k,
//   the reflection 2x-y precedes x.
// SC_D implies the word (and any omega-listing all of whose prefixes satisfy it) has no
// monotone 4-term AP.
//
// Strategy: targets 0,1,-1,2,-2,...; place(t) recursively places the missing reflections
// first (DFS over the choice order with a node budget).  Reports coverage reached.
#include <cstdio>
#include <cstdlib>
#include <climits>
#include <string>
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <utility>
using namespace std;
typedef long long ll;
typedef __int128 LL;

static string pat;
static inline int v2(ll n) { return __builtin_ctzll((unsigned long long)(n < 0 ? -n : n)); }
static inline int bitk(ll x, int k) { return k >= 63 ? (x < 0) : (int)((x >> k) & 1); }
static inline bool centre(ll x, int k) { return bitk(x, k) == pat[k % pat.size()] - '0'; }

struct State {
    vector<ll> W;
    unordered_set<ll> S;
};

static const ll LIM = (ll)1 << 60;
static long long budget;

// missing reflections required by x w.r.t. current set
static void needs(const State& st, ll x, vector<ll>& out) {
    out.clear();
    for (ll y : st.W) {
        int k = v2(x - y);
        if (centre(x, k)) {
            LL z = (LL)2 * x - y;
            if (z > LIM || z < -LIM) { out.push_back(LLONG_MAX); return; }
            if (!st.S.count((ll)z)) out.push_back((ll)z);
        }
    }
}

static int mode;  // ordering heuristic for which need to satisfy first

static bool place(State& st, ll x, unordered_set<ll>& inprog, int depth) {
    if (--budget < 0) return false;
    if (depth > 4000) return false;
    inprog.insert(x);
    vector<ll> nd;
    while (true) {
        needs(st, x, nd);
        if (nd.empty()) break;
        for (ll z : nd) if (z == LLONG_MAX) { inprog.erase(x); return false; }
        ll best = nd[0];
        auto key = [&](ll z) {
            if (mode == 0) return make_pair((LL)llabs(z - x), (LL)llabs(z));
            if (mode == 1) return make_pair((LL)llabs(z), (LL)llabs(z - x));
            return make_pair(-(LL)llabs(z), (LL)0);
        };
        for (ll z : nd) if (key(z) < key(best)) best = z;
        if (inprog.count(best)) { inprog.erase(x); return false; }
        if (!place(st, best, inprog, depth + 1)) { inprog.erase(x); return false; }
    }
    st.W.push_back(x);
    st.S.insert(x);
    inprog.erase(x);
    return true;
}

int main(int argc, char** argv) {
    pat = argv[1];
    int N = atoi(argv[2]);
    mode = argc > 3 ? atoi(argv[3]) : 0;
    long long bud = argc > 4 ? atoll(argv[4]) : 2000000;
    State st;
    vector<ll> order = {0};
    for (int i = 1; i <= N; i++) { order.push_back(i); order.push_back(-i); }
    int covered = -1;
    for (ll t : order) {
        if (st.S.count(t)) continue;
        State backup = st;
        budget = bud;
        unordered_set<ll> ip;
        if (!place(st, t, ip, 0)) {
            printf("pattern %s mode %d: FAILED at target %lld (len %zu)\n", pat.c_str(), mode, t, backup.W.size());
            st = backup;
            break;
        }
    }
    ll mx = 0;
    for (ll x : st.W) mx = max(mx, llabs(x));
    int L = 0;
    while (st.S.count(L + 1) && st.S.count(-L - 1)) L++;
    printf("pattern %s mode %d: len %zu, covers [-%d,%d], max|x| %lld\n", pat.c_str(), mode, st.W.size(), L, L, mx);
    if (argc > 5) {
        for (size_t i = 0; i < st.W.size() && i < 80; i++) printf("%lld ", st.W[i]);
        printf("\n");
    }
}
