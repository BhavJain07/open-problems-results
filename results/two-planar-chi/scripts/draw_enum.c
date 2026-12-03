/* draw_enum.c -- faithful C port of scripts/draw_enum.py, function
 *   drawings_of(n, E, k=2, first_only=True)
 * (exhaustive enumeration of simple k-planar drawings by vertex insertion on
 * planarizations / rotation systems; independent re-implementation of the
 * Angelini-Bekos-Kaufmann-Schneck scheme).
 *
 * Input : graph6 lines on stdin (last whitespace-separated token of each line is used,
 *         exactly as classify_sub.py does).
 * Output: one JSON line per graph:
 *   {"g6":..., "n":..., "m":..., "tool":"drawenum_c", "two_planar":true|false, "time_s":...}
 * Options: -k K (default 2), -v (per-level counts of labelled drawings on stderr, in the
 *          same form as draw_enum.py's verbose output), -a (enumerate the last level fully,
 *          i.e. first_only=False, and report its size on stderr).
 * Build : cc -O2 -o draw_enum_c draw_enum.c
 *
 * Correspondence with draw_enum.py (same search, same pruning):
 *  - vertex order: triangle = first lexicographic triple, then greedy_order (max of
 *    (#back-neighbours, degree), ties -> smallest vertex, as Python's max()); if the graph
 *    is triangle-free the start is edges[0] in networkx order = (smallest vertex with a
 *    neighbour, its smallest neighbour).
 *  - insert_vertex: first edge v-nbrs[0] starts with v isolated in every face of D; later
 *    edges start in every corner of v.  route_new_edge's rec(): from the current corner,
 *    inside the current face, either finish at any corner of u (every dart (x,u) of the
 *    face), or (if fewer than k crossings so far) cross any dart (a,b) of the face whose edge
 *    g is not the new edge, not already crossed by it, has < k crossings and is not
 *    incident to u or v.  Nothing else is pruned.
 *  - levels are deduplicated by the labelled canonical code (minimum over all darts and both
 *    orientations, colours = label for real vertices, -1 for crossings), compared in full
 *    (exact byte comparison, no hash-only comparison).  Default canon is the *exact* Python
 *    code.  With -DCANON_ROOTED the minimisation is only over darts at the real vertex of
 *    smallest label; this induces the same equivalence relation (any label-preserving
 *    homeomorphism fixes that vertex) and is used only if validated to give identical
 *    level counts.
 *  - first_only: at the last vertex the first extension found is returned (after check()).
 *  - Drawing.check(k) is ported as hard assertions (abort on failure) on every stored
 *    drawing, plus extra consistency assertions (segment ids symmetric, crossing counters
 *    equal to those derived from the crossing nodes).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXV 100  /* node slots: real vertices 0..n-1, crossings n..nn-1 */
#define MAXD 20   /* max rotation length */
#define MAXE 64   /* edges (bitmasks are uint64) */
#define MAXDART 1024

#define DIE(...) do { fprintf(stderr, "FATAL: " __VA_ARGS__); fprintf(stderr, "\n"); exit(2); } while (0)
#define ASSERT(c) do { if (!(c)) DIE("assertion failed: %s (line %d)", #c, __LINE__); } while (0)

typedef struct {
    int nn;                    /* number of node slots in use */
    int ne;                    /* number of edges */
    uint8_t deg[MAXV];
    uint8_t rot[MAXV][MAXD];   /* clockwise rotation */
    uint8_t sg[MAXV][MAXD];    /* edge id of segment (x, rot[x][i]) == Python seg[frozenset] */
    uint8_t dg[MAXV], dh[MAXV];/* crossing node kind ('d', g, eid) */
    uint8_t ncross[MAXE];
    uint64_t crossed[MAXE];
    uint8_t eu[MAXE], ew[MAXE];/* edges[eid] = [eu, ew] */
} Drawing;

static int N, K = 2;
static int adjm[MAXV][MAXV];
static int cur_v;              /* vertex being inserted */
static int nbrs[MAXV], nnb;    /* its back-neighbours in order */
static int stop_flag;
static int cur_t, last_t, first_only = 1;

/* ---------------- drawing stack (copies, as Python's D.copy()) ---------------- */
#define STACK 512
static Drawing *pool;
static int sp;
static Drawing *push_copy(const Drawing *D) {
    ASSERT(sp < STACK);
    Drawing *E = &pool[sp++];
    memcpy(E, D, sizeof(Drawing));
    return E;
}
static void pop(void) { sp--; }

static inline int idx(const Drawing *D, int x, int y) {
    for (int i = 0; i < D->deg[x]; i++) if (D->rot[x][i] == y) return i;
    DIE("idx: %d not a neighbour of %d", y, x);
    return -1;
}

/* insert node after r in rot[c] (r<0: rot[c] = [node]) -- Python attach / list.insert */
static void insert_after(Drawing *D, int c, int r, int node, int segid) {
    if (r < 0) {
        ASSERT(D->deg[c] == 0);
        D->rot[c][0] = node; D->sg[c][0] = segid; D->deg[c] = 1; return;
    }
    int j = idx(D, c, r), L = D->deg[c];
    ASSERT(L < MAXD);
    for (int t = L; t > j + 1; t--) { D->rot[c][t] = D->rot[c][t-1]; D->sg[c][t] = D->sg[c][t-1]; }
    D->rot[c][j+1] = node; D->sg[c][j+1] = segid; D->deg[c] = L + 1;
}

/* ---------------- faces ---------------- */
/* face to the left of dart (x -> rot[x][ix]); darts stored as node,index pairs */
static int face_from(const Drawing *D, int x0, int i0, uint8_t *fx, uint8_t *fi) {
    int n = 0, x = x0, ix = i0;
    do {
        ASSERT(n < MAXDART);
        fx[n] = x; fi[n] = ix; n++;
        int y = D->rot[x][ix];
        int j = idx(D, y, x);
        x = y; ix = (j + 1) % D->deg[y];
    } while (!(x == x0 && ix == i0));
    return n;
}

static int count_faces(const Drawing *D) {
    static uint8_t vis[MAXV][MAXD];
    memset(vis, 0, sizeof vis);
    int F = 0;
    for (int a = 0; a < D->nn; a++)
        for (int i = 0; i < D->deg[a]; i++) {
            if (vis[a][i]) continue;
            F++;
            int x = a, ix = i;
            while (!vis[x][ix]) {
                vis[x][ix] = 1;
                int y = D->rot[x][ix]; int j = idx(D, y, x);
                x = y; ix = (j + 1) % D->deg[y];
            }
        }
    return F;
}

/* ---------------- check (Drawing.check + extra consistency) ---------------- */
static void check(const Drawing *D) {
    int V = 0, Es = 0;
    for (int x = 0; x < D->nn; x++) { if (D->deg[x] > 0) V++; Es += D->deg[x]; }
    ASSERT(Es % 2 == 0);
    int E = Es / 2, F = count_faces(D);
    if (V - E + F != 2) DIE("Euler: V=%d E=%d F=%d", V, E, F);
    uint8_t nc[MAXE]; uint64_t cr[MAXE];
    memset(nc, 0, sizeof nc); memset(cr, 0, sizeof cr);
    for (int x = 0; x < D->nn; x++) {
        int L = D->deg[x];
        for (int i = 0; i < L; i++) {
            int y = D->rot[x][i];
            ASSERT(y < D->nn && y != x);
            for (int j = i + 1; j < L; j++) ASSERT(D->rot[x][j] != y);
            int iy = idx(D, y, x);                       /* x in rot[y] */
            ASSERT(D->sg[y][iy] == D->sg[x][i]);         /* seg is per unordered pair */
            ASSERT(D->sg[x][i] < D->ne);
        }
        if (x >= N) {
            if (L == 0) continue;  /* unused slot (never happens) */
            ASSERT(L == 4);
            int s0 = D->sg[x][0], s1 = D->sg[x][1], s2 = D->sg[x][2], s3 = D->sg[x][3];
            ASSERT(s0 == s2 && s1 == s3 && s0 != s1);
            ASSERT((s0 == D->dg[x] && s1 == D->dh[x]) || (s0 == D->dh[x] && s1 == D->dg[x]));
            nc[D->dg[x]]++; nc[D->dh[x]]++;
            cr[D->dg[x]] |= 1ULL << D->dh[x]; cr[D->dh[x]] |= 1ULL << D->dg[x];
        }
    }
    for (int e = 0; e < D->ne; e++) {
        ASSERT(D->ncross[e] <= K && D->ncross[e] == __builtin_popcountll(D->crossed[e]));
        ASSERT(nc[e] == D->ncross[e] && cr[e] == D->crossed[e]);
        ASSERT(!(D->crossed[e] >> e & 1));
    }
}

/* ---------------- canonical form ---------------- */
static int canon(const Drawing *D, uint8_t *best) {
    uint8_t code[4 * MAXV + 4 * MAXDART];
    int num[MAXV], ref[MAXV], order[MAXV];
    int blen = -1;
    int a_lo = 0, a_hi = D->nn;
#ifdef CANON_ROOTED
    for (a_lo = 0; a_lo < N && D->deg[a_lo] == 0; a_lo++) ;
    ASSERT(a_lo < N);
    a_hi = a_lo + 1;
#endif
    for (int a = a_lo; a < a_hi; a++)
        for (int ib = 0; ib < D->deg[a]; ib++)
            for (int dr = 1; dr >= -1; dr -= 2) {
                for (int x = 0; x < D->nn; x++) num[x] = -1;
                int cnt = 1, len = 0, aborted = 0;
                num[a] = 0; ref[a] = D->rot[a][ib]; order[0] = a;
                for (int qi = 0; qi < cnt; qi++) {
                    int x = order[qi], L = D->deg[x];
                    int j = idx(D, x, ref[x]);
                    code[len++] = (x >= N) ? 0 : (uint8_t)(x + 1);   /* colour: -1 / label */
                    code[len++] = (uint8_t)L;
                    for (int t = 0; t < L; t++) {
                        int y = D->rot[x][((j + dr * t) % L + L) % L];
                        if (num[y] < 0) { num[y] = cnt; order[cnt++] = y; ref[y] = x; }
                        code[len++] = (uint8_t)num[y];
                    }
                    if (blen >= 0 && memcmp(code, best, len) > 0) { aborted = 1; break; }
                }
                if (!aborted) {
                    if (blen >= 0) ASSERT(len == blen);
                    if (blen < 0 || memcmp(code, best, len) < 0) { memcpy(best, code, len); blen = len; }
                }
            }
    return blen;
}

/* ---------------- level storage + exact dedupe set ---------------- */
typedef struct { uint8_t *buf; size_t len, cap; } Buf;
static void buf_put(Buf *b, const void *p, size_t n) {
    if (b->len + n > b->cap) {
        size_t nc = b->cap ? b->cap * 2 : (1 << 20);
        while (nc < b->len + n) nc *= 2;
        b->buf = realloc(b->buf, nc); if (!b->buf) DIE("out of memory");
        b->cap = nc;
    }
    memcpy(b->buf + b->len, p, n); b->len += n;
}

static Buf lvl_next, codes;
static size_t *lvl_off; static size_t lvl_cnt, lvl_capn;
static size_t *ht; static size_t ht_cap, ht_cnt;  /* offsets+1 into codes (0 = empty) */

static uint64_t hash_bytes(const uint8_t *p, int n) {
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < n; i++) { h ^= p[i]; h *= 1099511628211ULL; }
    return h ^ (h >> 29);
}
/* returns 1 if inserted (new), 0 if present.  codes are stored as [len16][bytes] */
static int set_insert(const uint8_t *c, int n);
static void ht_grow(void) {
    size_t oc = ht_cap; size_t *old = ht;
    ht_cap = oc ? oc * 2 : (1 << 16);
    ht = calloc(ht_cap, sizeof(size_t)); if (!ht) DIE("out of memory");
    for (size_t i = 0; i < oc; i++) if (old[i]) {
        uint8_t *p = codes.buf + old[i] - 1; int n = p[0] | (p[1] << 8);
        size_t h = hash_bytes(p + 2, n) & (ht_cap - 1);
        while (ht[h]) h = (h + 1) & (ht_cap - 1);
        ht[h] = old[i];
    }
    free(old);
}
static int set_insert(const uint8_t *c, int n) {
    if (2 * (ht_cnt + 1) > ht_cap) ht_grow();
    size_t h = hash_bytes(c, n) & (ht_cap - 1);
    while (ht[h]) {
        uint8_t *p = codes.buf + ht[h] - 1; int m = p[0] | (p[1] << 8);
        if (m == n && memcmp(p + 2, c, n) == 0) return 0;  /* full comparison */
        h = (h + 1) & (ht_cap - 1);
    }
    uint8_t hd[2] = { (uint8_t)(n & 255), (uint8_t)(n >> 8) };
    ht[h] = codes.len + 1;
    buf_put(&codes, hd, 2); buf_put(&codes, c, n);
    ht_cnt++;
    return 1;
}
static void set_clear(void) {
    free(ht); ht = NULL; ht_cap = ht_cnt = 0;
    free(codes.buf); codes.buf = NULL; codes.len = codes.cap = 0;
}

/* compact serialisation; ncross/crossed are re-derived from the crossing nodes
 * (check() asserts they agree with the incrementally tracked values before storing) */
static void serialize(const Drawing *D, Buf *b) {
    uint8_t h[2] = { (uint8_t)D->nn, (uint8_t)D->ne };
    buf_put(b, h, 2);
    buf_put(b, D->deg, D->nn);
    for (int x = 0; x < D->nn; x++) { buf_put(b, D->rot[x], D->deg[x]); buf_put(b, D->sg[x], D->deg[x]); }
    for (int x = N; x < D->nn; x++) { buf_put(b, &D->dg[x], 1); buf_put(b, &D->dh[x], 1); }
    buf_put(b, D->eu, D->ne); buf_put(b, D->ew, D->ne);
}
static void deserialize(const uint8_t *p, Drawing *D) {
    memset(D, 0, sizeof *D);
    D->nn = *p++; D->ne = *p++;
    memcpy(D->deg, p, D->nn); p += D->nn;
    for (int x = 0; x < D->nn; x++) {
        memcpy(D->rot[x], p, D->deg[x]); p += D->deg[x];
        memcpy(D->sg[x], p, D->deg[x]); p += D->deg[x];
    }
    for (int x = N; x < D->nn; x++) {
        D->dg[x] = *p++; D->dh[x] = *p++;
        D->ncross[D->dg[x]]++; D->ncross[D->dh[x]]++;
        D->crossed[D->dg[x]] |= 1ULL << D->dh[x]; D->crossed[D->dh[x]] |= 1ULL << D->dg[x];
    }
    memcpy(D->eu, p, D->ne); p += D->ne;
    memcpy(D->ew, p, D->ne); p += D->ne;
}

static long long last_level_count;
static void emit(const Drawing *D) {
    if (cur_t == last_t && first_only) { check(D); stop_flag = 1; return; }
    uint8_t code[4 * MAXV + 4 * MAXDART];
    int n = canon(D, code);
    ASSERT(n > 0 && n < 65536);
    if (set_insert(code, n)) {
        check(D);
        if (lvl_cnt == lvl_capn) {
            lvl_capn = lvl_capn ? 2 * lvl_capn : 1024;
            lvl_off = realloc(lvl_off, lvl_capn * sizeof(size_t)); if (!lvl_off) DIE("oom");
        }
        lvl_off[lvl_cnt++] = lvl_next.len;
        serialize(D, &lvl_next);
    }
}

/* ---------------- route_new_edge / insert_vertex ---------------- */
static void ins_rec(const Drawing *D, int i);

/* Python route_new_edge.rec(D, cur=(c,r), ncr, used, iso): edge eid = v-u, u = nbrs[i].
 * face darts given (iso mode) or computed as the face containing dart (r,c). */
static void route_rec(const Drawing *D, int i, int eid, int c, int r, int ncr, uint64_t used,
                      const uint8_t *isofx, const uint8_t *isofi, int isolen) {
    if (stop_flag) return;
    const int u = nbrs[i], v = cur_v;
    uint8_t fxb[MAXDART], fib[MAXDART];
    const uint8_t *fx, *fi; int flen;
    if (isofx) { fx = isofx; fi = isofi; flen = isolen; }
    else { flen = face_from(D, r, idx(D, r, c), fxb, fib); fx = fxb; fi = fib; }
    /* finish at a corner of u */
    for (int t = 0; t < flen; t++) {
        int x = fx[t], y = D->rot[x][fi[t]];
        if (y != u) continue;
        Drawing *E = push_copy(D);
        insert_after(E, c, r, u, eid);
        insert_after(E, u, x, c, eid);
        ins_rec(E, i + 1);
        pop();
        if (stop_flag) return;
    }
    if (ncr == K) return;
    for (int t = 0; t < flen; t++) {
        int a = fx[t], b = D->rot[a][fi[t]];
        int g = D->sg[a][fi[t]];
        if (g == eid || (used >> g & 1) || D->ncross[g] >= K ||
            D->eu[g] == u || D->ew[g] == u || D->eu[g] == v || D->ew[g] == v) continue;
        Drawing *E = push_copy(D);
        ASSERT(E->nn < MAXV);
        int d = E->nn++;
        E->dg[d] = g; E->dh[d] = eid;
        int ia = idx(E, a, b); E->rot[a][ia] = d;   /* seg (a,d) = g */
        int ib = idx(E, b, a); E->rot[b][ib] = d;   /* seg (d,b) = g */
        ASSERT(E->sg[a][ia] == g && E->sg[b][ib] == g);
        E->ncross[g]++; E->ncross[eid]++;
        E->crossed[g] |= 1ULL << eid; E->crossed[eid] |= 1ULL << g;
        E->deg[d] = 3;
        E->rot[d][0] = c; E->sg[d][0] = eid;
        E->rot[d][1] = b; E->sg[d][1] = g;
        E->rot[d][2] = a; E->sg[d][2] = g;
        insert_after(E, c, r, d, eid);             /* attach(E, cur, d); seg (c,d) = eid */
        route_rec(E, i, eid, d, b, ncr + 1, used | (1ULL << g), NULL, NULL, 0);
        pop();
        if (stop_flag) return;
    }
}

/* route edge v - nbrs[i] in all ways, continuing with ins_rec(., i+1) */
static void route_edge(const Drawing *D, int i) {
    const int v = cur_v, u = nbrs[i];
    Drawing *E0 = push_copy(D);
    ASSERT(E0->ne < MAXE);
    int eid = E0->ne++;
    E0->eu[eid] = v; E0->ew[eid] = u; E0->ncross[eid] = 0; E0->crossed[eid] = 0;
    if (i == 0) {
        ASSERT(E0->deg[v] == 0);
        /* faces of D (identical to faces of D0: v isolated, no darts) */
        uint8_t seen[MAXV][MAXD]; memset(seen, 0, sizeof seen);
        uint8_t fx[MAXDART], fi[MAXDART];
        for (int a = 0; a < D->nn; a++)
            for (int ia = 0; ia < D->deg[a]; ia++) {
                if (seen[a][ia]) continue;
                int flen = face_from(D, a, ia, fx, fi);
                for (int t = 0; t < flen; t++) { ASSERT(!seen[fx[t]][fi[t]]); seen[fx[t]][fi[t]] = 1; }
                route_rec(E0, i, eid, v, -1, 0, 0, fx, fi, flen);
                if (stop_flag) { pop(); return; }
            }
    } else {
        int L = E0->deg[v]; uint8_t rl[MAXD];
        ASSERT(L > 0);
        memcpy(rl, E0->rot[v], L);                 /* list(D0.rot[v]) */
        for (int j = 0; j < L; j++) {
            route_rec(E0, i, eid, v, rl[j], 0, 0, NULL, NULL, 0);
            if (stop_flag) break;
        }
    }
    pop();
}

static void ins_rec(const Drawing *D, int i) {
    if (stop_flag) return;
    if (i == nnb) { emit(D); return; }
    route_edge(D, i);
}

/* ---------------- drawings_of ---------------- */
static int deg_of(int x) { int d = 0; for (int y = 0; y < N; y++) d += adjm[x][y]; return d; }

static int drawings_of(int verbose) {
    int order[MAXV], inord[MAXV], no = 0;
    memset(inord, 0, sizeof inord);
    int ta = -1, tb = -1, tc = -1;
    for (int a = 0; a < N && ta < 0; a++)
        for (int b = a + 1; b < N && ta < 0; b++)
            for (int c = b + 1; c < N && ta < 0; c++)
                if (adjm[a][b] && adjm[a][c] && adjm[b][c]) { ta = a; tb = b; tc = c; }
    if (ta >= 0) { order[no++] = ta; order[no++] = tb; order[no++] = tc; }
    else {  /* tuple(edges[0]) in networkx order */
        int found = 0;
        for (int a = 0; a < N && !found; a++)
            for (int b = 0; b < N && !found; b++)
                if (adjm[a][b]) { order[no++] = a; order[no++] = b; found = 1; }
        ASSERT(found);
    }
    for (int t = 0; t < no; t++) inord[order[t]] = 1;
    while (no < N) {  /* greedy_order */
        int bv = -1, bk1 = -1, bk2 = -1;
        for (int x = 0; x < N; x++) {
            if (inord[x]) continue;
            int k1 = 0; for (int t = 0; t < no; t++) k1 += adjm[x][order[t]];
            int k2 = deg_of(x);
            if (k1 > bk1 || (k1 == bk1 && k2 > bk2)) { bv = x; bk1 = k1; bk2 = k2; }
        }
        order[no++] = bv; inord[bv] = 1;
    }
    if (verbose) { fprintf(stderr, "  order:"); for (int t = 0; t < N; t++) fprintf(stderr, " %d", order[t]); fprintf(stderr, "\n"); }

    Drawing *D = calloc(1, sizeof(Drawing));
    int t0;
    D->nn = N;
    int a = order[0], b = order[1];
    if (N >= 3 && adjm[a][b] && adjm[a][order[2]] && adjm[b][order[2]]) {
        int c = order[2];
        /* triangle_on(a,b,c): rot a:[b,c] b:[c,a] c:[a,b]; edges (a,b),(b,c),(a,c) */
        int ea[3] = {a, b, a}, eb[3] = {b, c, c};
        for (int e = 0; e < 3; e++) { D->eu[e] = ea[e]; D->ew[e] = eb[e]; }
        D->ne = 3;
        D->deg[a] = 2; D->rot[a][0] = b; D->sg[a][0] = 0; D->rot[a][1] = c; D->sg[a][1] = 2;
        D->deg[b] = 2; D->rot[b][0] = c; D->sg[b][0] = 1; D->rot[b][1] = a; D->sg[b][1] = 0;
        D->deg[c] = 2; D->rot[c][0] = a; D->sg[c][0] = 2; D->rot[c][1] = b; D->sg[c][1] = 1;
        t0 = 3;
    } else {
        ASSERT(adjm[a][b]);
        D->deg[a] = 1; D->rot[a][0] = b; D->sg[a][0] = 0;
        D->deg[b] = 1; D->rot[b][0] = a; D->sg[b][0] = 0;
        D->eu[0] = a; D->ew[0] = b; D->ne = 1;
        t0 = 2;
    }
    check(D);
    /* current level */
    Buf lvl = {0}; size_t *off = malloc(sizeof(size_t)); size_t cnt = 1;
    off[0] = 0; serialize(D, &lvl);
    last_t = N - 1;
    int result = (t0 >= N);  /* n == t0: the start drawing itself */
    Drawing *W = malloc(sizeof(Drawing));
    for (int t = t0; t < N; t++) {
        cur_t = t; cur_v = order[t]; nnb = 0;
        for (int s = 0; s < t; s++) if (adjm[cur_v][order[s]]) nbrs[nnb++] = order[s];
        ASSERT(nnb > 0);  /* order must keep the graph connected */
        lvl_next.len = 0; lvl_cnt = 0; set_clear();
        stop_flag = 0;
        for (size_t q = 0; q < cnt && !stop_flag; q++) {
            deserialize(lvl.buf + off[q], W);
            sp = 0;
            ins_rec(W, 0);
        }
        if (t == N - 1 && first_only) {
            result = stop_flag;
            if (verbose && !result)   /* Python prints the (empty) last level in this case */
                fprintf(stderr, "  after vertex %d/%d (v=%d, back-degree %d): 0 labelled drawings\n",
                        t + 1, N, cur_v, nnb);
            break;
        }
        /* swap */
        free(lvl.buf); free(off);
        lvl = lvl_next; lvl_next.buf = NULL; lvl_next.len = lvl_next.cap = 0;
        off = lvl_off; cnt = lvl_cnt; lvl_off = NULL; lvl_cnt = lvl_capn = 0;
        set_clear();
        if (verbose) fprintf(stderr, "  after vertex %d/%d (v=%d, back-degree %d): %zu labelled drawings\n",
                             t + 1, N, cur_v, nnb, cnt);
        if (cnt == 0) { result = 0; break; }
        if (t == N - 1) { result = 1; last_level_count = (long long)cnt; }
    }
    set_clear();
    free(lvl.buf); free(off); free(lvl_off); lvl_off = NULL; lvl_cnt = lvl_capn = 0;
    free(lvl_next.buf); lvl_next.buf = NULL; lvl_next.len = lvl_next.cap = 0;
    free(D); free(W);
    return result;
}

/* ---------------- graph6 ---------------- */
static int parse_g6(const char *s) {
    const unsigned char *p = (const unsigned char *)s;
    if (*p == '>') DIE("header not supported");
    if (*p < 63 || *p > 125) DIE("bad graph6");
    if (*p == 126) DIE("n > 62 not supported");
    N = *p++ - 63;
    if (N > MAXD) DIE("n too large");
    memset(adjm, 0, sizeof adjm);
    int bit = 0; int cur = 0;
    for (int j = 1; j < N; j++)
        for (int i = 0; i < j; i++) {
            if (bit == 0) { if (!*p) DIE("graph6 too short"); cur = *p++ - 63; bit = 6; }
            bit--;
            if (cur >> bit & 1) adjm[i][j] = adjm[j][i] = 1;
        }
    int m = 0; for (int i = 0; i < N; i++) for (int j = i + 1; j < N; j++) m += adjm[i][j];
    return m;
}

int main(int argc, char **argv) {
    int verbose = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "-v")) verbose = 1;
        else if (!strcmp(argv[i], "-a")) first_only = 0;
        else if (!strcmp(argv[i], "-k") && i + 1 < argc) K = atoi(argv[++i]);
        else DIE("usage: draw_enum_c [-k K] [-v] [-a] < graphs.g6");
    }
    pool = malloc(sizeof(Drawing) * STACK);
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        char *tok = NULL, *s = strtok(line, " \t\r\n");
        while (s) { tok = s; s = strtok(NULL, " \t\r\n"); }
        if (!tok) continue;
        int m = parse_g6(tok);
        if (N > MAXD) DIE("n=%d exceeds max rotation length", N);
        if (m > MAXE) DIE("m=%d > %d", m, MAXE);
        if (verbose) fprintf(stderr, "%s n=%d m=%d\n", tok, N, m);
        struct timespec t0, t1;
        clock_gettime(CLOCK_MONOTONIC, &t0);
        int r = drawings_of(verbose);
        clock_gettime(CLOCK_MONOTONIC, &t1);
        double dt = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
        if (!first_only && verbose) fprintf(stderr, "  last level: %lld\n", last_level_count);
        char esc[8192]; int el = 0;   /* JSON-escape (graph6 may contain a backslash) */
        for (const char *q = tok; *q; q++) { if (*q == '\\' || *q == '"') esc[el++] = '\\'; esc[el++] = *q; }
        esc[el] = 0;
        printf("{\"g6\": \"%s\", \"n\": %d, \"m\": %d, \"tool\": \"drawenum_c\", \"two_planar\": %s, \"time_s\": %.3f}\n",
               esc, N, m, r ? "true" : "false", dt);
        fflush(stdout);
    }
    return 0;
}
