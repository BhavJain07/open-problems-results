/* brute.c -- independent validation for gen8 (shares no code with gen8.c except gen8fmt.h; the
 * "dfstest" mode includes canon_dfs.h on purpose, to test it against brute force).
 *
 * Canonical form (definition, same as README): lex-min, over sigma in Sym(a), tau in Sym({1..s-1}) and
 * optional transpose, of the code  block 0, block 1, ..., block j = c[j][j], c[0][j], c[j][0], ...,
 * c[j-1][j], c[j][j-1].  Here every group element is enumerated explicitly (tau too).
 *
 * modes:
 *   brute lib N DIR GENDIR    decode Smallsemi-derived tables DIR/au_nN.tables (+ .sd) for order N,
 *                             keep the 3-nilpotent ones, brute-canonicalise them per stratum (a,s) and
 *                             compare the SETS with GENDIR/a{a}s{s}.bin (gen8 -out all, iso+anti);
 *                             also compare the library self-duality flags with brute force.
 *   brute verify FILE|- [K|nodup]  check every K-th record (default 1; nodup = all, no duplicate sort) of a gen8 stream: brute-canonical,
 *                             surjective, no isolated element, expanded n x n table associative and
 *                             3-nilpotent with S^2 = {z} u values; recount self-dual / split (own code);
 *                             if K = 1 also check the stream has no duplicate (sorted check, small files).
 *   brute dfstest a s COUNT SEED   random labelled tables: canon_dfs.h must accept the brute canonical
 *                             form and all its prefixes, reject every non-canonical table, and report
 *                             the same |Aut| and #anti-automorphisms as brute force.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "gen8fmt.h"
#include "canon_dfs.h"

static int PA_n, PT_n; static uint8_t PA[5040][8], PT[720][8];  /* perms of a, perms of 1..s-1 (index 0 fixed) */
static int posx[64], posy[64];
static int perms(int n, uint8_t out[][8], int off) {   /* all perms of {off..off+n-1}, identity on 0..off-1 */
    int cnt = 0, p[8]; for (int i = 0; i < n; i++) p[i] = i;
    for (;;) {
        for (int i = 0; i < off; i++) out[cnt][i] = i;
        for (int i = 0; i < n; i++) out[cnt][off + i] = off + p[i];
        cnt++;
        int i = n - 2; while (i >= 0 && p[i] > p[i + 1]) i--; if (i < 0) break;
        int j = n - 1; while (p[j] < p[i]) j--; int t = p[i]; p[i] = p[j]; p[j] = t;
        for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = p[l]; p[l] = p[r]; p[r] = t; }
    }
    return cnt;
}
static void setup(int a, int s) {
    PA_n = perms(a, PA, 0); PT_n = perms(s - 1, PT, 1);
    int k = 0; for (int j = 0; j < a; j++) { posx[k] = j; posy[k] = j; k++;
        for (int i = 0; i < j; i++) { posx[k] = i; posy[k] = j; k++; posx[k] = j; posy[k] = i; k++; } }
}
/* image under (sigma, tau, eps): U(x,y) = tau(src(sigma^-1 x, sigma^-1 y)); we iterate pi = sigma^-1 */
#define IMG(c, pi, ta, eps, x, y) ((ta)[(eps) ? (c)[(pi)[y]][(pi)[x]] : (c)[(pi)[x]][(pi)[y]]])

/* full brute canonical form; also returns #group elements mapping c to its canonical form... */
static void brute_canon(const uint8_t c[8][8], int a, int s, int anti, uint8_t out[8][8]) {
    int L = a * a; uint8_t best[64]; int have = 0;
    for (int eps = 0; eps <= anti; eps++) for (int i = 0; i < PA_n; i++) for (int t = 0; t < PT_n; t++) {
        const uint8_t *pi = PA[i], *ta = PT[t];
        int k = 0, cmp = have ? 0 : -1;
        uint8_t cur[64];
        for (k = 0; k < L; k++) { cur[k] = IMG(c, pi, ta, eps, posx[k], posy[k]);
            if (cmp == 0) { if (cur[k] < best[k]) cmp = -1; else if (cur[k] > best[k]) { cmp = 1; break; } } }
        if (cmp < 0) { memcpy(best, cur, L); have = 1; }
    }
    for (int k = 0; k < L; k++) out[posx[k]][posy[k]] = best[k];
}
/* is c minimal?  counts automorphisms and anti-automorphisms (sigma,tau) */
static int brute_is_min(const uint8_t c[8][8], int a, int s, int anti, long *naut, long *nanti) {
    int L = a * a; uint8_t cc[64]; for (int k = 0; k < L; k++) cc[k] = c[posx[k]][posy[k]];
    *naut = *nanti = 0;
    for (int eps = 0; eps <= anti; eps++) for (int i = 0; i < PA_n; i++) for (int t = 0; t < PT_n; t++) {
        const uint8_t *pi = PA[i], *ta = PT[t]; int k;
        for (k = 0; k < L; k++) { int v = IMG(c, pi, ta, eps, posx[k], posy[k]);
            if (v < cc[k]) return 0; if (v > cc[k]) break; }
        if (k == L) { if (eps) (*nanti)++; else (*naut)++; }
    }
    return 1;
}
/* split support class: group elements by (row zero set, column zero set); a group is split unless all
 * members have the row and column of its first member */
static int split2(const uint8_t c[8][8], int a) {
    uint32_t key[8]; for (int x = 0; x < a; x++) { key[x] = 0; for (int t = 0; t < a; t++) key[x] |= ((uint32_t)(c[x][t] == 0) << t) | ((uint32_t)(c[t][x] == 0) << (8 + t)); }
    int first[8]; for (int x = 0; x < a; x++) { first[x] = x; for (int y = 0; y < x; y++) if (key[y] == key[x]) { first[x] = first[y]; break; } }
    for (int x = 0; x < a; x++) if (first[x] != x) {
        int f = first[x];
        if (memcmp(c[x], c[f], a)) return 1;
        for (int t = 0; t < a; t++) if (c[t][x] != c[t][f]) return 1;
    }
    return 0;
}
/* full-table checks: associativity, 3-nilpotency, S^2 = {z} u {a+1..a+s-1}, A = non-annihilators */
static int table_ok(const uint8_t T[8][8], int n, int a, int s) {
    for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int w = 0; w < n; w++) {
        if (T[T[x][y]][w] != T[x][T[y][w]]) return 0;
        if (T[T[x][y]][w] != a) return 0;            /* S^3 = {z}, z = a */
    }
    unsigned sq = 0; for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) sq |= 1u << T[x][y];
    unsigned want = 0; for (int v = a; v < a + s; v++) want |= 1u << v;
    if (sq != want) return 0;
    for (int x = 0; x < n; x++) { int ann = 1; for (int y = 0; y < n; y++) if (T[x][y] != a || T[y][x] != a) ann = 0;
        if (ann != (x >= a)) return 0; }
    return 1;
}
static int cmpu64(const void *p, const void *q) { uint64_t x = *(const uint64_t*)p, y = *(const uint64_t*)q; return x < y ? -1 : x > y; }

static int mode_verify(const char *file, long every, int dupcheck) {
    FILE *f = strcmp(file, "-") ? fopen(file, "rb") : stdin; if (!f) { perror(file); return 1; }
    ts3_header h; if (fread(&h, sizeof h, 1, f) != 1 || memcmp(h.magic, "TS3NIL1", 8)) { fprintf(stderr, "bad header\n"); return 1; }
    int n = h.n, a = h.a, s = h.s, anti = h.anti; setup(a, s);
    long tot = 0, chk = 0, bad_canon = 0, bad_tab = 0, bad_split_filter = 0, sd = 0, sp = 0, spsd = 0, bad_aut = 0;
    uint64_t *all = NULL; long cap = 0;
    uint64_t buf[4096]; size_t got;
    while ((got = fread(buf, 8, 4096, f)) > 0) for (size_t i = 0; i < got; i++, tot++) {
        if (every == 1 && dupcheck) { if (tot >= cap) { cap = cap ? 2 * cap : 1 << 20; all = realloc(all, cap * 8); } all[tot] = buf[i]; }
        if (tot % every) continue;
        chk++;
        uint8_t c[8][8], T[8][8]; ts3_unpack(buf[i], a, s, c); ts3_expand(buf[i], n, a, s, T);
        long na, nx;
        if (!brute_is_min(c, a, s, anti, &na, &nx)) bad_canon++;
        if (!table_ok(T, n, a, s)) bad_tab++;
        int q = split2(c, a); if (h.filter && !q) bad_split_filter++;
        if (na < 1) bad_aut++;
        int d = nx > 0; sd += d; sp += q; spsd += q && d;
    }
    long dup = 0;
    if (every == 1 && dupcheck && tot) { qsort(all, tot, 8, cmpu64); for (long i = 1; i < tot; i++) if (all[i] == all[i - 1]) dup++; }
    printf("verify n=%d a=%d s=%d %s filter=%s part=%d/%d: records=%ld checked=%ld | non-canonical=%ld bad-table=%ld "
           "not-split-in-split-file=%ld duplicates=%s | selfdual=%ld split=%ld split_selfdual=%ld",
           n, a, s, anti ? "iso+anti" : "iso", h.filter ? "split" : "all", h.part, h.nparts, tot, chk, bad_canon, bad_tab,
           bad_split_filter, every == 1 && dupcheck ? (dup ? "YES" : "0") : "n/a", sd, sp, spsd);
    if (anti && every == 1) printf(" => iso=%ld iso-split=%ld", 2 * tot - sd, 2 * sp - spsd);
    printf("  %s\n", bad_canon || bad_tab || bad_split_filter || dup || bad_aut ? "FAIL" : "OK");
    free(all);
    return 0;
}

/* ---- library mode ---- */
typedef struct { uint64_t code; uint8_t sd; } ent;
static int cmpent(const void *p, const void *q) { return cmpu64(p, q); }
static int mode_lib(int N, const char *dir, const char *gendir) {
    char p[512]; snprintf(p, sizeof p, "%s/au_n%d.tables", dir, N);
    FILE *f = fopen(p, "rb"); if (!f) { perror(p); return 1; }
    fseek(f, 0, SEEK_END); long sz = ftell(f); rewind(f); uint8_t *tab = malloc(sz); if (fread(tab, 1, sz, f) != (size_t)sz) return 1; fclose(f);
    long NT = sz / (N * N);
    snprintf(p, sizeof p, "%s/au_n%d.sd", dir, N); f = fopen(p, "rb"); uint8_t *sdf = malloc(NT); if (fread(sdf, 1, NT, f) != (size_t)NT) return 1; fclose(f);
    ent *L[9][9]; long nL[9][9] = {{0}}, capL[9][9] = {{0}};
    memset(L, 0, sizeof L);
    long n3 = 0, nnull = 0, sd_mismatch = 0;
    for (long k = 0; k < NT; k++) {
        uint8_t T[8][8]; for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) T[x][y] = tab[k * N * N + x * N + y];
        int z = T[T[0][0]][0], nil = 1;
        for (int x = 0; x < N && nil; x++) for (int y = 0; y < N && nil; y++) for (int w = 0; w < N; w++) if (T[T[x][y]][w] != z) { nil = 0; break; }
        if (!nil) continue;
        n3++;
        unsigned sq = 0; for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) sq |= 1u << T[x][y];
        int s = __builtin_popcount(sq);
        if (s == 1) { nnull++; continue; }
        int Aidx[8], a = 0; for (int x = 0; x < N; x++) { int ann = 1; for (int y = 0; y < N; y++) if (T[x][y] != z || T[y][x] != z) ann = 0; if (!ann) Aidx[a++] = x; }
        int lab[8], nl = 1; for (int v = 0; v < N; v++) lab[v] = -1; lab[z] = 0;
        for (int v = 0; v < N; v++) if ((sq >> v & 1) && v != z) lab[v] = nl++;
        uint8_t c[8][8], cn[8][8];
        for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) c[x][y] = lab[T[Aidx[x]][Aidx[y]]];
        setup(a, s); brute_canon(c, a, s, 1, cn);
        long na, nx; brute_is_min(cn, a, s, 1, &na, &nx);
        if ((nx > 0) != (sdf[k] != 0)) sd_mismatch++;
        if (nL[a][s] >= capL[a][s]) { capL[a][s] = capL[a][s] ? 2 * capL[a][s] : 1024; L[a][s] = realloc(L[a][s], capL[a][s] * sizeof(ent)); }
        L[a][s][nL[a][s]].code = ts3_pack(cn, a, s); L[a][s][nL[a][s]].sd = nx > 0; nL[a][s]++;
    }
    printf("lib n=%d: entries=%ld 3-nilpotent=%ld (null=%ld) library-sd-flag mismatches=%ld\n", N, NT, n3, nnull, sd_mismatch);
    int allok = sd_mismatch == 0;
    for (int s = 2; s <= N; s++) for (int a = 1; a + s <= N; a++) {
        snprintf(p, sizeof p, "%s/a%ds%d.bin", gendir, a, s);
        FILE *g = fopen(p, "rb"); long ng = 0; uint64_t *G = NULL;
        if (g) { ts3_header h; if (fread(&h, sizeof h, 1, g) != 1) return 1; long cap = 1024; G = malloc(cap * 8); uint64_t v;
            while (fread(&v, 8, 1, g) == 1) { if (ng >= cap) { cap *= 2; G = realloc(G, cap * 8); } G[ng++] = v; } fclose(g);
            if (h.anti != 1 || h.filter != 0 || h.a != a || h.s != s) { printf("  %s: wrong header\n", p); allok = 0; } }
        if (!nL[a][s] && !ng) continue;
        qsort(L[a][s], nL[a][s], sizeof(ent), cmpent); if (ng) qsort(G, ng, 8, cmpu64);
        long dupL = 0, i = 0, j = 0, onlyL = 0, onlyG = 0, sdL = 0;
        for (long t = 0; t < nL[a][s]; t++) { sdL += L[a][s][t].sd; if (t && L[a][s][t].code == L[a][s][t - 1].code) dupL++; }
        while (i < nL[a][s] || j < ng) {
            if (j >= ng || (i < nL[a][s] && L[a][s][i].code < G[j])) { onlyL++; i++; }
            else if (i >= nL[a][s] || G[j] < L[a][s][i].code) { onlyG++; j++; }
            else { i++; j++; }
        }
        int ok = !dupL && !onlyL && !onlyG;
        printf("  stratum a=%d s=%d (|N|=%d): library=%ld (selfdual %ld, iso %ld) generator=%ld  lib-dups=%ld only-lib=%ld only-gen=%ld  %s\n",
               a, s, N - a, nL[a][s], sdL, 2 * nL[a][s] - sdL, ng, dupL, onlyL, onlyG, ok ? "SAME SET" : "DIFFER");
        if (!ok) allok = 0;
        free(G);
    }
    printf("lib n=%d: %s\n", N, allok ? "ALL STRATA IDENTICAL" : "FAIL");
    return 0;
}

/* ---- dfstest ---- */
static uint64_t rs = 88172645463325252ULL; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static int mode_dfstest(int a, int s, long count, uint64_t seed) {
    rs ^= seed * 0x9E3779B97F4A7C15ULL; setup(a, s);
    long bad = 0, ncanon_rand = 0;
    cdfs_t D; memset(&D, 0, sizeof D);
    for (long it = 0; it < count; it++) {
        uint8_t c[8][8] = {{0}}, cn[8][8] = {{0}};
        /* bias towards structure: sometimes copy rows to create twins / symmetric tables */
        int style = rnd() % 4;
        for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) c[x][y] = rnd() % s;
        if (style == 1 && a > 1) { int u = rnd() % a, v = rnd() % a; for (int t = 0; t < a; t++) { c[v][t] = c[u][t]; c[t][v] = c[t][u]; } }
        if (style == 2) for (int x = 0; x < a; x++) for (int y = 0; y < x; y++) c[x][y] = c[y][x];
        if (style == 3) for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) c[x][y] = (rnd() % 3) ? 0 : c[x][y];
        for (int anti = 0; anti <= 1; anti++) {
            setup(a, s); brute_canon(c, a, s, anti, cn);
            /* canonical form and every prefix (restriction to 0..e-1) must be accepted */
            for (int e = 1; e <= a; e++) {
                setup(e, s); long na, nx; int bm = brute_is_min(cn, e, s, anti, &na, &nx);
                D.e = e; memcpy(D.c, cn, sizeof cn);
                int dm = cdfs_is_canonical(&D, s, anti);
                /* canon_dfs counts sigma's (tau induced on the values that occur); brute force also
                 * counts the free permutations of the u' unused non-zero values: factor u'! */
                unsigned used = 0; for (int x = 0; x < e; x++) for (int y = 0; y < e; y++) if (cn[x][y]) used |= 1u << cn[x][y];
                long fr = 1; for (int i = 2; i <= s - 1 - __builtin_popcount(used); i++) fr *= i;
                if (!bm || !dm || D.naut * fr != na || D.nanti * fr != nx) { bad++; if (bad < 5) printf("canon/prefix mismatch e=%d anti=%d bm=%d dm=%d aut %ld/%ld anti %ld/%ld\n", e, anti, bm, dm, D.naut, na, D.nanti, nx); }
            }
            setup(a, s);
            long na, nx; int bm = brute_is_min(c, a, s, anti, &na, &nx);
            D.e = a; memcpy(D.c, c, sizeof c);
            int dm = cdfs_is_canonical(&D, s, anti);
            unsigned used = 0; for (int x = 0; x < a; x++) for (int y = 0; y < a; y++) if (c[x][y]) used |= 1u << c[x][y];
            long fr = 1; for (int i = 2; i <= s - 1 - __builtin_popcount(used); i++) fr *= i;
            if (bm != dm || (bm && (D.naut * fr != na || D.nanti * fr != nx))) { bad++; if (bad < 5) printf("random-table verdict mismatch anti=%d bm=%d dm=%d\n", anti, bm, dm); }
            ncanon_rand += bm;
        }
    }
    printf("dfstest a=%d s=%d tables=%ld (x2 modes; canonical random draws %ld): mismatches=%ld  %s\n", a, s, count, ncanon_rand, bad, bad ? "FAIL" : "OK");
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 5 && !strcmp(argv[1], "lib")) return mode_lib(atoi(argv[2]), argv[3], argv[4]);
    if (argc >= 3 && !strcmp(argv[1], "verify")) return mode_verify(argv[2], argc > 3 && strcmp(argv[3], "nodup") ? atol(argv[3]) : 1, !(argc > 3 && !strcmp(argv[3], "nodup")));
    if (argc >= 6 && !strcmp(argv[1], "dfstest")) return mode_dfstest(atoi(argv[2]), atoi(argv[3]), atol(argv[4]), strtoull(argv[5], 0, 10));
    fprintf(stderr, "usage: see header\n"); return 1;
}
