// Non-rigorous design of the h-sets for Lorenz-96 (N=5, F=8). Everything here only PROPOSES the sets;
// the proof is done by cover.cpp in interval arithmetic.
//
// Section Pi = {x0 = 2, x0' > 0}; P = first return map; p = fixed point of P^2 (period-2 orbit of P).
// N1: box around p in the eigen-frame of DP^2(p). N2: box around a point q0 of W^u_loc(p) that is homoclinic
// (P^{2j}(q0) -> p), with frame (tangent of W^u at q0, orthonormal basis of the "stable" hyperplane at q0).
//
// usage: design2 M t1 t2 k a d1 b2 d2  < p_guess(4 numbers)
//   M  : G = P^(2M)
//   t1,t2 : bracket for the parameter t of x(t)=P^(2k)(p+t e_u) where u-coordinate of P^(12)(x(t)) changes sign
//   a,d1 : u- and s-radii of N1 ;  b2,d2 : u- and s-radii of N2 (u radius in units of the unit tangent)
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include "capd/capdlib.h"
using namespace capd;

DMap f("var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8;");
DOdeSolver sol(f, 24);
DCoordinateSection sec(5, 0, 2.);
DPoincareMap pm(sol, sec, poincare::MinusPlus);

DVector X(const DVector& y) { DVector x(5); x[0] = 2; for (int i = 0; i < 4; i++) x[i + 1] = y[i]; return x; }
DVector Y(const DVector& x) { DVector y(4); for (int i = 0; i < 4; i++) y[i] = x[i + 1]; return y; }
DVector Pn(const DVector& y, int n) { DVector x = X(y); for (int i = 0; i < n; i++) x = pm(x); return Y(x); }
DMatrix DPn(const DVector& y, int n, double h) {
  DMatrix D(4, 4);
  for (int j = 0; j < 4; j++) { DVector e(4); e[j] = h; DVector a = Pn(y + e, n), b = Pn(y - e, n);
    for (int i = 0; i < 4; i++) D[i][j] = (a[i] - b[i]) / (2 * h); }
  return D;
}
double nrm(const DVector& v) { double s = 0; for (int i = 0; i < 4; i++) s += v[i] * v[i]; return sqrt(s); }
DVector unit(const DVector& v) { return v / nrm(v); }
// orthonormal basis of the hyperplane orthogonal to n (3 vectors) via Gram-Schmidt on e_i
DMatrix perpBasis(const DVector& n) {
  DVector nn = unit(n); DMatrix B(4, 3); int c = 0;
  for (int i = 0; i < 4 && c < 3; i++) {
    DVector v(4); v[i] = 1; v = v - (v * nn) * nn;
    for (int k = 0; k < c; k++) { DVector b(4); for (int l = 0; l < 4; l++) b[l] = B[l][k]; v = v - (v * b) * b; }
    if (nrm(v) < 1e-3) continue; v = unit(v);
    for (int l = 0; l < 4; l++) B[l][c] = v[l]; c++;
  }
  return B;
}
DVector powerIt(const DMatrix& A) { DVector v(4); v[0] = 1; v[1] = .3; v[2] = -.2; v[3] = .1;
  for (int i = 0; i < 200; i++) v = unit(A * v); return v; }

int main(int argc, char** argv) {
  int M = atoi(argv[1]); double t1 = atof(argv[2]), t2 = atof(argv[3]); int k = atoi(argv[4]);
  double a = atof(argv[5]), d1 = atof(argv[6]), b2 = atof(argv[7]), d2 = atof(argv[8]);
  DVector p(4); for (int i = 0; i < 4; i++) scanf("%lf", &p[i]);
  // Newton for p = P^2(p)
  for (int it = 0; it < 6; it++) {
    DVector r = Pn(p, 2) - p; DMatrix D = DPn(p, 2, 1e-7);
    for (int i = 0; i < 4; i++) D[i][i] -= 1;
    p = p - capd::matrixAlgorithms::gauss(D, r);
    fprintf(stderr, "newton %d |r|=%g\n", it, nrm(r));
  }
  DMatrix D = DPn(p, 2, 1e-7);
  DVector eu = powerIt(D); double lam = (D * eu) * eu;
  DVector ell = powerIt(Transpose(D));
  DMatrix Es = perpBasis(ell);   // stable eigenspace = ker of left unstable eigenvector
  fprintf(stderr, "lambda_u = %.12g\n", lam);
  // coordinates relative to p in frame [eu|Es]
  DMatrix F(4, 4); for (int i = 0; i < 4; i++) { F[i][0] = eu[i]; for (int c = 0; c < 3; c++) F[i][c + 1] = Es[i][c]; }
  DMatrix Fi = capd::matrixAlgorithms::inverseMatrix(F);
  auto coords = [&](const DVector& y) { return Fi * (y - p); };
  auto smax = [&](const DVector& q) { return std::max(fabs(q[1]), std::max(fabs(q[2]), fabs(q[3]))); };
  // (i) bisection in t
  auto xt = [&](double t) { return Pn(p + t * eu, 2 * k); };
  auto g = [&](const DVector& y) { return coords(Pn(y, 12))[0]; };
  double g1 = g(xt(t1)), g2 = g(xt(t2));
  fprintf(stderr, "bracket g: %g %g\n", g1, g2);
  if (g1 * g2 > 0) { fprintf(stderr, "no sign change\n"); return 1; }
  for (int it = 0; it < 80; it++) { double tm = 0.5 * (t1 + t2); double gm = g(xt(tm)); if (gm * g1 > 0) { t1 = tm; g1 = gm; } else t2 = tm; }
  DVector q0 = xt(0.5 * (t1 + t2));
  DVector w = unit(xt(t2 * (1 + 1e-3)) - xt(t2 * (1 - 1e-3)));  // tangent of W^u at q0
  // (iii) correct along w, now using the final iterate P^(2M)
  auto gM = [&](const DVector& y) { return coords(Pn(y, 2 * M))[0]; };
  double s1 = -6e-11, s2 = 6e-11; double h1 = gM(q0 + s1 * w), h2 = gM(q0 + s2 * w);
  fprintf(stderr, "tau bracket %g %g\n", h1, h2);
  if (h1 * h2 < 0) { for (int it = 0; it < 60; it++) { double sm = 0.5 * (s1 + s2); double hm = gM(q0 + sm * w); if (hm * h1 > 0) { s1 = sm; h1 = hm; } else s2 = sm; }
    q0 = q0 + 0.5 * (s1 + s2) * w; }
  DVector cq = coords(q0);
  fprintf(stderr, "q0 coords in p-frame: u=%.6e s=%.3e\n", cq[0], smax(cq));
  for (int j = 1; j <= M; j++) { DVector c = coords(Pn(q0, 2 * j)); fprintf(stderr, "  P^%d(q0): u=%.4e s=%.4e\n", 2 * j, c[0], smax(c)); }
  // stable hyperplane at q0: orthogonal complement of top right singular vector of DP^{2M}(q0)
  DMatrix DM = DPn(q0, 2 * M, 1e-9);
  DVector v1 = powerIt(Transpose(DM) * DM);
  DMatrix S2 = perpBasis(v1);
  fprintf(stderr, "|DP^2M(q0) w| = %.4e\n", nrm(DM * w));
  // output cover input
  printf("5 var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8; 0 2 1 20 0\n");
  printf("%d\n2\n", 2 * M);
  printf("2"); for (int i = 0; i < 4; i++) printf(" %.17g", p[i]); printf("\n");
  printf("0 0 0 0\n");
  for (int i = 0; i < 4; i++) printf("%.17g %.17g %.17g %.17g\n", eu[i], Es[i][0], Es[i][1], Es[i][2]);
  printf("%.17g %.17g %.17g %.17g\n", a, d1, d1, d1);
  printf("2"); for (int i = 0; i < 4; i++) printf(" %.17g", q0[i]); printf("\n");
  printf("0 0 0 0\n");
  for (int i = 0; i < 4; i++) printf("%.17g %.17g %.17g %.17g\n", w[i], S2[i][0], S2[i][1], S2[i][2]);
  printf("%.17g %.17g %.17g %.17g\n", b2, d2, d2, d2);
  printf("3\n0 0 8 1\n0 1 8 1\n1 0 8 1\n");
}
