// Independent checker #2 (C, exact integer arithmetic) for the C_2(ABBB) <= 8/5 certificate.
// Reads cert_ABBB.csv (see check_abbb_py.py for format), puts all potentials over a common
// denominator D (computed here, __int128 arithmetic), and checks for all 2^16 4x4 blocks:
//   5*(D*obj + H(left) - H(right) + V(top) - V(bottom)) <= 8*D.
// Blocks are encoded column-major here (cell (r,c) -> bit 4c+r), unlike the Python checker.
// obj is computed by testing, for each of the 8 directions, the 4 cells of the line from the
// corner/edge start (start row = 3 if dr<0 else 0; start col = 3 if dc<0 else 0).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef __int128 i128;
typedef long long ll;

static ll gcdll(ll a, ll b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { ll t = a % b; a = b; b = t; } return a; }

#define MAXE 20000
static int kind[MAXE]; static int code[MAXE]; static ll num[MAXE], den[MAXE]; static int ne;

// H blocks: 4 rows x 3 cols ; code = sum over (r,c) bit[A] << (4c + r)   (12 bits)
// V blocks: 3 rows x 4 cols ; code = sum bit << (3c + r)                 (12 bits)
static i128 Hs[4096], Vs[4096];

int main(int argc, char **argv) {
  FILE *f = fopen(argc > 1 ? argv[1] : "cert_ABBB.csv", "r");
  if (!f) { perror("open"); return 2; }
  char line[512];
  while (fgets(line, sizeof line, f)) {
    if (line[0] == '#' || line[0] == '\n' || !strncmp(line, "kind", 4)) continue;
    char k, pat[64]; char val[128];
    if (sscanf(line, "%c,%63[^,],%127s", &k, pat, val) != 3) { fprintf(stderr, "bad line %s", line); return 2; }
    int rows = 0, col = 0, c = 0;
    int isH = (k == 'H');
    for (char *p = pat; *p; p++) {
      if (*p == '/') { rows++; col = 0; continue; }
      if (*p == 'A') c |= 1 << (isH ? (4 * col + rows) : (3 * col + rows));
      else if (*p != 'B') { fprintf(stderr, "bad char\n"); return 2; }
      col++;
    }
    if ((isH && (rows != 3 || col != 3)) || (!isH && (rows != 2 || col != 4))) { fprintf(stderr, "bad shape %s\n", pat); return 2; }
    ll p, q = 1;
    if (strchr(val, '/')) sscanf(val, "%lld/%lld", &p, &q); else sscanf(val, "%lld", &p);
    kind[ne] = isH; code[ne] = c; num[ne] = p; den[ne] = q; ne++;
  }
  fclose(f);
  ll D = 1;
  for (int i = 0; i < ne; i++) { ll g = gcdll(D, den[i]); D = D / g * den[i]; if (D > (1LL << 40)) { fprintf(stderr, "denominator too large\n"); return 2; } }
  for (int i = 0; i < ne; i++) {
    i128 v = (i128)num[i] * (D / den[i]);
    if (kind[i]) Hs[code[i]] = v; else Vs[code[i]] = v;
  }
  i128 worst = -((i128)1 << 100); long tight = 0;
  for (int X = 0; X < 65536; X++) {
    // X column-major: cell (r,c) bit 4c+r ; bit 1 = 'A'
#define CELL(r, c) ((X >> (4 * (c) + (r))) & 1)
    int obj = 0;
    for (int dr = -1; dr <= 1; dr++) for (int dc = -1; dc <= 1; dc++) {
      if (!dr && !dc) continue;
      int r0 = dr < 0 ? 3 : 0, c0 = dc < 0 ? 3 : 0, ok = 1;
      for (int i = 0; i < 4; i++) { int a = CELL(r0 + i * dr, c0 + i * dc); if (a != (i == 0)) { ok = 0; break; } }
      obj += ok;
    }
    int hl = 0, hr = 0, vt = 0, vb = 0;
    for (int r = 0; r < 4; r++) for (int c = 0; c < 3; c++) { hl |= CELL(r, c) << (4 * c + r); hr |= CELL(r, c + 1) << (4 * c + r); }
    for (int r = 0; r < 3; r++) for (int c = 0; c < 4; c++) { vt |= CELL(r, c) << (3 * c + r); vb |= CELL(r + 1, c) << (3 * c + r); }
    i128 lhs = 5 * ((i128)D * obj + Hs[hl] - Hs[hr] + Vs[vt] - Vs[vb]);
    i128 rhs = (i128)8 * D;
    if (lhs - rhs > worst) worst = lhs - rhs;
    if (lhs == rhs) tight++;
  }
  printf("entries %d, common denominator %lld, max(5*LHS*D - 8*D) = %lld, tight blocks = %ld\n", ne, D, (ll)worst, tight);
  puts(worst <= 0 ? "CERTIFICATE VALID" : "CERTIFICATE INVALID");
  return worst <= 0 ? 0 : 1;
}
