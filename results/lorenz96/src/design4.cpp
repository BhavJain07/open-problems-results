// Non-rigorous design of h-sets for Lorenz-96 (N=5) at a parameter F, for the covering chain
//   N0 => N0,  N0 => H_A => H_{A+1} => ... => H_B => N0      (G = P^2, section {x0 = 2, x0' > 0})
// N0 is a box around the period-2 point p(F) of P in the eigenframe of DG(p); H_j is a box around q_j = G^j(q0),
// q0 a point of W^u_loc(p) whose G-orbit returns along W^s(p) (transverse homoclinic orbit found at F = 8 and
// continued in F). Frames: forward-propagated unstable direction, backward-propagated stable 3-plane.
// The output is an input file for cover.cpp in which F is the interval [Flo, Fhi]. Nothing here is rigorous:
// cover.cpp checks everything.
//
// usage: design4 F Flo Fhi A B au as b d K Ke  < guess   (guess: p (4 numbers), t (1 number), optionally dt/dF)
//   au, as : u- and s-radius of N0 ;  b, d : u- and s-radius of every H_j ; K, Ke : subdivision for cover.cpp
//   t : the homoclinic point is q0 = G^3(p + t e_u) (e_u normalised with e_u[0] > 0); t is refined near the guess.
// stderr: diagnostics and a line "NEXT p1 p2 p3 p4 t" with the continued data.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <string>
#include <vector>
#include "capd/capdlib.h"
using namespace capd;

const char* FORM = "par:F;var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+F,(x2-x4)*x0-x1+F,(x3-x0)*x1-x2+F,(x4-x1)*x2-x3+F,(x0-x2)*x3-x4+F;";
DMap f(FORM);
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
  for (int i = 0; i < 300; i++) v = unit(A * v); return v; }
DMatrix frame(const DVector& u, const DMatrix& s) { DMatrix F2(4, 4); for (int i = 0; i < 4; i++) { F2[i][0] = u[i]; for (int c = 0; c < 3; c++) F2[i][c + 1] = s[i][c]; } return F2; }
double ssum(const DMatrix& A) { double sm = 0; for (int i = 1; i < 4; i++) { double r = 0; for (int c = 1; c < 4; c++) r += fabs(A[i][c]); sm = std::max(sm, r); } return sm; }

int main(int argc, char** argv) {
  if (argc < 12) { fprintf(stderr, "usage: design4 F Flo Fhi A B au as b d K Ke < guess\n"); return 1; }
  double F = atof(argv[1]); std::string Flo = argv[2], Fhi = argv[3];
  int A = atoi(argv[4]), B = atoi(argv[5]);
  double au = atof(argv[6]), as = atof(argv[7]), b = atof(argv[8]), d = atof(argv[9]);
  int K = atoi(argv[10]), Ke = atoi(argv[11]);
  sol.setStep(0.02); sol.turnOffStepControl();   // fixed step: the numerical map is then smooth in the initial point
  DVector p(4); double tg;
  for (int i = 0; i < 4; i++) if (scanf("%lf", &p[i]) != 1) return 1;
  if (scanf("%lf", &tg) != 1) return 1;
  int L = B + 2;
  DMatrix D, Es, Fp, Fi; DVector eu, w; std::vector<DVector> q; double lam;
  auto coords = [&](const DVector& y) { return Fi * (y - p); };
  auto smax = [&](const DVector& q) { return std::max(fabs(q[1]), std::max(fabs(q[2]), fabs(q[3]))); };
  // solve(Fv): periodic point p, eigenframe, homoclinic orbit q_0..q_L at parameter Fv (guesses p, tg are updated)
  auto solve = [&](double Fv, bool verbose) -> bool {
  sol.getVectorField().setParameter("F", Fv);
  for (int it = 0; it < 5; it++) {
    DVector r = Pn(p, 2) - p; DMatrix D = DPn(p, 2, 1e-7);
    for (int i = 0; i < 4; i++) D[i][i] -= 1;
    p = p - capd::matrixAlgorithms::gauss(D, r);
    if (it == 4 && verbose) fprintf(stderr, "newton |r|=%g\n", nrm(r));
  }
  D = DPn(p, 2, 1e-7);
  eu = powerIt(D); if (eu[0] < 0) eu = -eu;
  double lam = (D * eu) * eu;
  DVector ell = powerIt(Transpose(D));
  Es = perpBasis(ell);
  if (verbose) fprintf(stderr, "F=%.10g lambda_u=%.10g\n", Fv, lam);
  Fp = frame(eu, Es); Fi = capd::matrixAlgorithms::inverseMatrix(Fp);
  // homoclinic point: q0(t) = G^3(p + t e_u). Coarse: root of g6(t) = u-coordinate of G^6(q0(t)) near the guess;
  // fine: root of g8(t) = u-coordinate of G^8(q0(t)) (closer to p, where the linear frame is more accurate).
  auto q0of = [&](double t) { return Pn(p + t * eu, 6); };
  auto gk = [&](double t, int k) { return coords(Pn(q0of(t), 2 * k))[0]; };
  auto rootnear = [&](double tc, double rel, int k, int ns, double& ts) {
    double best = -1, bt1 = 0, bt2 = 0;
    double tprev = tc * (1 - rel), gprev = gk(tprev, k);
    for (int i = 1; i <= ns; i++) {
      double t = tc * (1 - rel + 2 * rel * i / ns), gt = gk(t, k);
      if (gt * gprev <= 0 && std::fabs(gt) < 0.5 && std::fabs(gprev) < 0.5) {
        double dist = std::fabs(0.5 * (t + tprev) - tc);
        if (best < 0 || dist < best) { best = dist; bt1 = tprev; bt2 = t; }
      }
      tprev = t; gprev = gt;
    }
    if (best < 0) return false;
    double t1 = bt1, t2 = bt2, g1 = gk(t1, k);
    for (int it = 0; it < 80; it++) { double tm = 0.5 * (t1 + t2); double gm = gk(tm, k); if (gm * g1 > 0) { t1 = tm; g1 = gm; } else t2 = tm; }
    ts = 0.5 * (t1 + t2); return true; };
  double t6;
  if (!rootnear(tg, 2e-3, 6, 120, t6)) { fprintf(stderr, "no homoclinic sign change (g6) near t=%g\n", tg); return false; }
  // refine: q0 = q0of(t6) + s w (w = tangent of W^u), s = root of the u-coordinate of G^8(q0) (adding s w to a point
  // of size O(1) avoids the loss of precision of p + t e_u with t ~ 1e-7)
  DVector qc = q0of(t6);
  w = unit(q0of(t6 * (1 + 1e-4)) - q0of(t6 * (1 - 1e-4)));
  auto h8 = [&](double sv) { return coords(Pn(qc + sv * w, 16))[0]; };
  double s1 = 0, s2 = 0, hs1 = 0; bool found = false;
  for (int i = 1; i <= 2000 && !found; i++) {
    double a1 = 1e-11 * (i - 1), a2 = 1e-11 * i;
    for (int sg = -1; sg <= 1 && !found; sg += 2) {
      double h1 = h8(sg * a1), h2 = h8(sg * a2);
      if (h1 * h2 <= 0 && std::fabs(h1) < 0.5 && std::fabs(h2) < 0.5) { s1 = sg * a1; s2 = sg * a2; hs1 = h1; found = true; }
    }
  }
  if (!found) { fprintf(stderr, "refinement failed\n"); return false; }
  for (int it = 0; it < 60; it++) { double sm = 0.5 * (s1 + s2); double hm = h8(sm); if (hm * hs1 > 0) { s1 = sm; hs1 = hm; } else s2 = sm; }
  DVector q0 = qc + 0.5 * (s1 + s2) * w;
  if (verbose) fprintf(stderr, "t6=%.17g s=%.3e\n", t6, 0.5 * (s1 + s2));
  tg = t6;
  q.assign(L + 1, DVector(4)); q[0] = q0;
  for (int j = 1; j <= L; j++) q[j] = Pn(q[j - 1], 2);
  if (verbose) for (int j = 0; j <= L; j++) { DVector c = coords(q[j]); fprintf(stderr, "q%d: u=%.3e s=%.3e\n", j, c[0], smax(c)); }
  return true; };
  // derivatives of the centres with respect to F (central differences), so that the h-sets can move with F.
  // Step 1: dt/dF from a tiny step (the root t is well conditioned); step 2: centres at F +- hF with hF = 1e-4
  // (the positions q_j have numerical noise ~1e-7 in the unstable direction, so hF must not be too small).
  DVector p0 = p; double t0 = tg;
  double dtdF;
  if (scanf("%lf", &dtdF) != 1) {   // no guess for dt/dF given: estimate it with a tiny step
    double h1 = 1e-7;
    if (!solve(F + h1, false)) return 1; double tP = tg; p = p0; tg = t0;
    if (!solve(F - h1, false)) return 1; double tM = tg; p = p0; tg = t0;
    dtdF = (tP - tM) / (2 * h1);
  }
  double hF = 1e-4;
  tg = t0 + dtdF * hF;
  if (!solve(F + hF, false)) return 1;
  DVector pP = p; std::vector<DVector> qP = q; double tPh = tg;
  p = p0; tg = t0 - dtdF * hF;
  if (!solve(F - hF, false)) return 1;
  DVector pM = p; std::vector<DVector> qM = q; double tMh = tg;
  dtdF = (tPh - tMh) / (2 * hF);
  p = p0; tg = t0;
  if (!solve(F, true)) return 1;
  double ts = tg;
  DVector dp = (pP - pM) / (2 * hF);
  std::vector<DVector> dq(L + 1); for (int j = 0; j <= L; j++) dq[j] = (qP[j] - qM[j]) / (2 * hF);
  if (getenv("DDBG")) for (int j = 0; j <= L; j++) { DVector a = coords(qP[j] - pP + p), b = coords(qM[j] - pM + p), c = coords(q[j]); fprintf(stderr, "q%d rel p, u: F+h %.4e  F %.4e  F-h %.4e ; s0 %.4e %.4e %.4e\n", j, a[0], c[0], b[0], a[1], c[1], b[1]); }
  fprintf(stderr, "|dp/dF|=%.3g", nrm(dp)); for (int j = A; j <= B; j++) fprintf(stderr, " |dq%d/dF|=%.3g", j, nrm(dq[j])); fprintf(stderr, "\n");
  // forward unstable directions, backward stable planes (pulled back from E^s(p) at q_{B+1})
  std::vector<DMatrix> J(B + 1);
  for (int j = 0; j <= B; j++) J[j] = DPn(q[j], 2, 1e-8);
  std::vector<DVector> U(B + 2); U[0] = w;
  for (int j = 0; j <= B; j++) U[j + 1] = unit(J[j] * U[j]);
  std::vector<DMatrix> S(B + 2); S[B + 1] = Es;
  for (int j = B; j >= 0; j--) {
    DMatrix T = capd::matrixAlgorithms::inverseMatrix(J[j]) * S[j + 1];
    DMatrix O(4, 3);
    for (int c = 0; c < 3; c++) { DVector v(4); for (int i = 0; i < 4; i++) v[i] = T[i][c];
      for (int k2 = 0; k2 < c; k2++) { DVector o(4); for (int i = 0; i < 4; i++) o[i] = O[i][k2]; v = v - (v * o) * o; }
      v = unit(v); for (int i = 0; i < 4; i++) O[i][c] = v[i]; }
    S[j] = O;
  }
  { DMatrix Am = capd::matrixAlgorithms::inverseMatrix(frame(U[A], S[A])) * D * Fp;
    DVector ca = capd::matrixAlgorithms::inverseMatrix(frame(U[A], S[A])) * (p - q[A]);
    fprintf(stderr, "N0->H%d: lambda=%.3g |A_ss|=%.3g ; p in H-frame u=%.3g\n", A, Am[0][0], ssum(Am), ca[0]); }
  for (int j = A; j < B; j++) {
    DMatrix Am = capd::matrixAlgorithms::inverseMatrix(frame(U[j + 1], S[j + 1])) * J[j] * frame(U[j], S[j]);
    fprintf(stderr, "H%d->H%d: lambda=%.3g |A_ss|=%.3g\n", j, j + 1, Am[0][0], ssum(Am));
  }
  { DMatrix Am = Fi * J[B] * frame(U[B], S[B]); DVector c2 = coords(q[B + 1]);
    fprintf(stderr, "H%d->N0: lambda=%.3g |A_ss|=%.3g ; image centre u=%.3g s=%.3g\n", B, Am[0][0], ssum(Am), c2[0], smax(c2)); }
  // sanity: the orbit must return to p
  { DVector c = coords(q[B + 1]); if (std::fabs(c[0]) > 1e-4 || smax(c) > 1e-2) { fprintf(stderr, "BAD homoclinic orbit\n"); return 1; } }
  fprintf(stderr, "NEXT %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n", p[0], p[1], p[2], p[3], ts, dp[0], dp[1], dp[2], dp[3], dtdF);
  printf("5 %s 0 2 1 20 0\n1 F %s %s %.17g\n2\n%d\n", FORM, Flo.c_str(), Fhi.c_str(), F, B - A + 2);
  auto emit = [&](const DVector& c, const DMatrix& F2, double ru, double rs, const DVector& dc) {
    printf("2"); for (int i = 0; i < 4; i++) printf(" %.17g", c[i]); printf("\n0 0 0 0\n");
    for (int i = 0; i < 4; i++) printf("%.17g %.17g %.17g %.17g\n", F2[i][0], F2[i][1], F2[i][2], F2[i][3]);
    printf("%.17g %.17g %.17g %.17g\n", ru, rs, rs, rs);
    printf("0"); for (int i = 0; i < 4; i++) printf(" %.17g", dc[i]); printf("\n"); };
  emit(p, Fp, au, as, dp);
  // optional per-set scaling of the s-radius: DESIGN_DSCALE="j:factor,j:factor" (j = index of q_j)
  std::vector<double> dsc(B + 1, 1.0);
  if (const char* e = getenv("DESIGN_DSCALE")) { std::string str(e); size_t pos = 0;
    while (pos < str.size()) { size_t c = str.find(':', pos), k = str.find(',', pos); if (k == std::string::npos) k = str.size();
      int j = atoi(str.substr(pos, c - pos).c_str()); double fct = atof(str.substr(c + 1, k - c - 1).c_str());
      if (j >= 0 && j <= B) dsc[j] = fct; pos = k + 1; } }
  for (int j = A; j <= B; j++) emit(q[j], frame(U[j], S[j]), b, d * dsc[j], dq[j]);
  int nH = B - A + 1;
  printf("%d\n0 0 %d %d\n0 1 %d %d\n", nH + 2, K, Ke, K, Ke);
  for (int j = 1; j < nH; j++) printf("%d %d %d %d\n", j, j + 1, K, Ke);
  printf("%d 0 %d %d\nhalf 2\n", nH, K, Ke);
  return 0;
}
