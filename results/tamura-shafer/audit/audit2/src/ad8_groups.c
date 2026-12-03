/* ad8_groups.c -- AUDIT2: re-decide collision groups with own S-level canonical forms and own P-level decider.
 * Input (stdin): lines "<anything> <size> g:op g:op ..." (A8 group format) or "g:op g:op" pairs.
 * Usage: ad8_groups tabA tabB [stride] [offset]   (process every stride-th line, starting at offset)
 * Mode "ctl": ad8_groups tabA tabB ctl <count> <seed>   positive controls (arbitrary P-relabellings). */
#include "ad8_common.h"
#include "ad_piso.h"
static uint8_t *TAB; static long NT;
static void unpack(long g, uint8_t t[8][8]) { const uint8_t *pk = TAB + 24*g; for (int a = 0; a < 64; a++) { int bit = 3*a; uint32_t v = pk[bit >> 3] >> (bit & 7); if ((bit & 7) > 5) v |= (uint32_t)pk[(bit >> 3) + 1] << (8 - (bit & 7)); t[a >> 3][a & 7] = v & 7; } }
static void obj(long g, int op, uint8_t t[8][8]) { uint8_t u[8][8]; unpack(g, u); if (op) transpose8(u, t); else memcpy(t, u, 64); }
static mag_t PA, PB, PT;
static uint64_t rs = 0x1234567ULL; static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static void scramble(mag_t P, mag_t out) { int s[256]; s[0] = 0; for (int i = 1; i <= PQ; i++) s[i] = i; for (int i = PQ; i > 1; i--) { int j = 1 + rnd() % i; int x = s[i]; s[i] = s[j]; s[j] = x; }
    for (int X = 1; X <= PQ; X++) for (int Y = 1; Y <= PQ; Y++) out[s[X]][s[Y]] = (uint8_t)s[P[X][Y]]; }
int main(int argc, char **argv) {
    for (int i = 1; i <= 2; i++) { FILE *f = fopen(argv[i], "rb"); fseek(f, 0, SEEK_END); long k = ftell(f) / 24; rewind(f); TAB = realloc(TAB, (NT + k) * 24); if (fread(TAB + 24*NT, 24, k, f) != (size_t)k) return 1; fclose(f); NT += k; }
    if (getenv("PLIMIT")) PLIMIT = atol(getenv("PLIMIT"));
    if (argc > 3 && !strcmp(argv[3], "ctl")) { long undec = 0;
        long cnt = atol(argv[4]); rs ^= strtoull(argv[5], 0, 10) * 0x9E3779B97F4A7C15ULL; long ok = 0, fail = 0, sdtested = 0, maxn = 0;
        for (long c = 0; c < cnt; c++) {
            long g = rnd() % NT; uint8_t t[8][8], u[8][8]; obj(g, 0, t);
            int null = 1; for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if (t[x][y] != t[0][0]) null = 0; if (null) continue;
            /* control 1: P(S) vs arbitrary relabelling of P(S) */
            powerset_mag(8, t, PA); scramble(PA, PB); int r = decide(PA, PB); if (PNODES > maxn) maxn = PNODES;
            if (r == 1) ok++; else if (r < 0) { undec++; printf("CTL UNDECIDED (node limit) relabel g=%ld\n", g); } else { fail++; printf("CTL FAIL relabel g=%ld r=%d reason=%d\n", g, r, PREASON); }
            printf("ctl g=%ld r=%d nodes=%ld\n", g, r, PNODES); fflush(stdout);
            /* control 2: if self-dual, P(S) vs relabelled P(S^op) */
            transpose8(t, u); cf_t a = canon8(t), b = canon8(u);
            if (!memcmp(a.v, b.v, 64)) { sdtested++; powerset_mag(8, u, PT); scramble(PT, PB); r = decide(PA, PB); if (PNODES > maxn) maxn = PNODES; if (r == 1) ok++; else if (r < 0) { undec++; printf("CTL UNDECIDED (node limit) selfdual g=%ld\n", g); } else { fail++; printf("CTL FAIL selfdual g=%ld r=%d\n", g, r); } printf("ctl-sd g=%ld r=%d nodes=%ld\n", g, r, PNODES); fflush(stdout); }
        }
        printf("CONTROLS iso-expected tests: found_iso=%ld WRONG_noniso=%ld undecided=%ld (self-dual tests %ld) max_nodes=%ld\n", ok, fail, undec, sdtested, maxn);
        return fail ? 3 : 0;
    }
    long stride = argc > 3 ? atol(argv[3]) : 1, offset = argc > 4 ? atol(argv[4]) : 0;
    char line[4096]; long ln = 0, groups = 0, sdp = 0, sother = 0, ppairs = 0, iso = 0, undec = 0, why[5] = {0}, maxn = 0, members = 0;
    while (fgets(line, sizeof line, stdin)) {
        if ((ln++ - offset) % stride != 0 || ln - 1 < offset) continue;
        long g[16]; int op[16], m = 0; char *p = line, *tok;
        while ((tok = strsep(&p, " \n")) && m < 16) { char *c = strchr(tok, ':'); if (!c) continue; g[m] = atol(tok); op[m] = atoi(c + 1); m++; }
        if (m < 2) continue; groups++; members += m;
        uint8_t T[16][8][8]; cf_t cf[16]; int cls[16];
        for (int i = 0; i < m; i++) { obj(g[i], op[i], T[i]); cf[i] = canon8(T[i]); cls[i] = i; }
        for (int i = 0; i < m; i++) if (cls[i] == i) for (int j = i + 1; j < m; j++) if (cls[j] == j && !memcmp(cf[i].v, cf[j].v, 64)) { cls[j] = i; if (g[i] == g[j]) sdp++; else { sother++; printf("S-ISO DIFFERENT ENTRIES %ld:%d %ld:%d\n", g[i], op[i], g[j], op[j]); } }
        for (int i = 0; i < m; i++) if (cls[i] == i) for (int j = i + 1; j < m; j++) if (cls[j] == j) {
            ppairs++; powerset_mag(8, T[i], PA); powerset_mag(8, T[j], PB);
            int r = decide(PA, PB); if (PNODES > maxn) maxn = PNODES; why[PREASON]++;
            if (r == 1) { iso++; printf("P-ISOMORPHIC %ld:%d %ld:%d  *** COUNTEREXAMPLE? ***\n", g[i], op[i], g[j], op[j]); }
            else if (r < 0) { undec++; printf("UNDECIDED %ld:%d %ld:%d\n", g[i], op[i], g[j], op[j]); }
            else printf("nonisomorphic %ld:%d %ld:%d reason=%s nodes=%ld\n", g[i], op[i], g[j], op[j], PREASON == 1 ? "WL" : PREASON == 2 ? "IWL" : "search", PNODES);
            fflush(stdout);
        }
    }
    printf("RESULT groups=%ld members=%ld selfdual_pairs=%ld S-iso_other=%ld P-pairs=%ld P-isomorphic=%ld undecided=%ld  by WL=%ld IWL=%ld search=%ld  max_nodes=%ld\n",
           groups, members, sdp, sother, ppairs, iso, undec, why[1], why[2], why[3], maxn);
    return 0;
}
