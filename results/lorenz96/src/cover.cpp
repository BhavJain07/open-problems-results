// Rigorous verification of covering relations N_i => N_j for P^m, P = Poincare map of an ODE
// to the section {x_k = c} crossed in a fixed direction. Uses CAPD (interval Taylor + Lohner sets).
//
// h-set N_i (in R^n, lying in the section):  N_i = { c_i + E_i q : q in R_i },
//   E_i: n x (n-1) real matrix whose columns have zero k-th component (exact doubles),
//   R_i = [-r_i0, r_i0] x ... x [-r_i,n-2, r_i,n-2], coordinate 0 = the single unstable ("exit") direction.
// Coordinates of y w.r.t. N_j: q = B_j (y - c_j) where B_j encloses the inverse of the n x n matrix [e_k | E_j]
// (rigorous interval Gauss inverse); the first output component is y_k - c, discarded.
//
// Covering N_i => N_j (u = 1) is certified by the sufficient conditions
//  (E)  P^m(left edge  {q0=-r0} x R_s) lies in {Q0 < -1} or in {Q0 > 1}, P^m(right edge) lies in the opposite one;
//  (A)  for every point x in N_i with |Q0(P^m x)| <= 1 one has |Qs(P^m x)| < 1,
// where Q = q / r_j (normalised coordinates). See RESULT.md for the homotopy that turns (E),(A) into the
// definition of a covering relation (Zgliczynski-Gidea 2004).
//
// Input (stdin):
//   n  formula(one token, CAPD syntax, no spaces)  k  c  dir(+1|-1)  order  step(0=adaptive)
//   [only if the formula starts with "par:"]  npar ; for each parameter: name lo hi
//        (the parameter is the closed interval [lo,hi]; lo,hi are read as decimal strings and enclosed
//         outward, so e.g. "7.9" means an interval containing the real number 7.9)
//   m
//   nsets ; for each set: center (n numbers), E (n rows of n-1 numbers), radii (n-1 numbers)
//   nrel  ; for each relation: i j K Ke    (K = pieces in q0 for (A), Ke = pieces per stable dir on edges)
#include <cstdio>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>
#include "capd/capdlib.h"
using namespace capd;
using namespace std;

// With an interval parameter F the h-set moves with F:  N(F) = { c + (F - Fc) dc + E q : q in R }  (dc in the section).
struct HSet { DVector c; DMatrix E; DVector r; IMatrix B; DVector dc; };

int n, K_IDX, dirn, m;
bool MEANVALUE = getenv("COV_MV") != nullptr;
bool PROJFLOW = getenv("COV_NOFLOW") == nullptr;
double cval;
struct Par { string name; interval val; double mid; };
vector<Par> PARS;
bool EXT = false;
// outward enclosure of a decimal string (rigorous: the real number denoted by the string lies in the result)
interval decEnclose(const string& t) { double d = atof(t.c_str()); return interval(nextafter(d, -INFINITY), nextafter(d, INFINITY)); }

IVector imageCoords(IPoincareMap& pm, const HSet& S, const IVector& qbox, const HSet& T, interval& rt, int m = ::m) {
  // initial set: c + E*qmid + E*(q - qmid); represent as C0HOTripletonSet(x, C, r0)
  int d = n - 1;
  // with an interval parameter (EXT), the ODE is extended by the variable F with F' = 0 (last coordinate), so the
  // parameter enters the Lohner-type set as one more (linear) direction instead of as a wrapped interval constant.
  int ne = EXT ? n + 1 : n;
  IVector x(ne); IMatrix C(ne, ne); IVector r0(ne);
  DVector qm(d);
  for (int a = 0; a < d; a++) qm[a] = qbox[a].mid().leftBound();
  for (int i = 0; i < n; i++) {
    interval s = interval(S.c[i]);
    for (int a = 0; a < d; a++) s += interval(S.E[i][a]) * interval(qm[a]);
    x[i] = s;
    C[i][0] = (i == K_IDX) ? 1. : 0.;
    for (int a = 0; a < d; a++) C[i][a + 1] = S.E[i][a];
  }
  r0[0] = 0.;
  for (int a = 0; a < d; a++) r0[a + 1] = qbox[a] - interval(qm[a]);
  // the section coordinate of x must be exactly c
  x[K_IDX] = interval(cval);
  IVector cj(n);
  for (int i = 0; i < n; i++) cj[i] = T.c[i];
  IVector q;
  if (EXT) {
    // F = Fc + phi, phi in [F] - Fc; the source set is c + phi dc + E q, so phi enters through the column (dc, 1)
    interval Fm(PARS[0].mid);
    x[n] = Fm; C[n][n] = 1.; r0[n] = PARS[0].val - Fm;
    for (int i = 0; i < n; i++) C[i][n] = S.dc[i];
    IVector cje(ne); IMatrix Be(ne, ne);
    for (int i = 0; i < n; i++) { cje[i] = cj[i]; for (int l = 0; l < n; l++) Be[i][l] = T.B[i][l]; }
    cje[n] = Fm; Be[n][n] = 1.;
    // target coordinates B (y - c - phi dc) = B (y - c) - (B dc) phi
    IVector Bdc = T.B * IVector(T.dc);
    for (int i = 0; i < n; i++) Be[i][n] = -Bdc[i];
    IVector qe;
    if (!MEANVALUE) {
      C0HOTripletonSet set(x, C, r0);
      qe = pm(set, cje, Be, rt, m);
    } else {
      // mean value form in the extended space (x, F): P(X) in P(xbar) + [DP(X)] (X - xbar), X = xbar + C r0 convex.
      C0HOTripletonSet cs(x);
      interval rt0;
      IVector yc = pm(cs, rt0, m);
      C1Rect2Set c1(x, C, r0);
      IMatrix DF(ne, ne);
      IVector yX = pm(c1, DF, rt, m);
      IMatrix DP = pm.computeDP(yX, DF);
      IMatrix M = Be * DP * C;
      qe = Be * (yc - cje) + M * r0;
      IVector q2 = Be * (yX - cje);
      for (int i = 0; i < ne; i++) { interval z; if (intersection(qe[i], q2[i], z)) qe[i] = z; }
    }
    q = IVector(n); for (int i = 0; i < n; i++) q[i] = qe[i];
  } else if (!MEANVALUE) {
    C0HOTripletonSet set(x, C, r0);
    q = pm(set, cj, T.B, rt, m);
  } else {
    // mean value form: P^m(X) in P^m(x) + [DP^m(X)] (X - x), X = x + C r0 (convex), x = centre.
    // (1) image of the centre (a thin interval vector) with a C0 set
    C0HOTripletonSet cs(x);
    interval rt0;
    IVector yc = pm(cs, rt0, m);
    // (2) enclosure of DP^m over the whole piece with a C1 set
    C1Rect2Set c1(x, C, r0);
    IMatrix DF(n, n);
    IVector yX = pm(c1, DF, rt, m);
    IMatrix DP = pm.computeDP(yX, DF);
    IMatrix M = T.B * DP * C;           // interval matrix
    if (getenv("COVDBG")) { static int cnt = 0; if (cnt++ < 2) { cout << "yc=" << yc << "\nyX=" << yX << "\nDP=" << DP << "\nM=" << M << "\nr0=" << r0 << endl; } }
    q = T.B * (yc - cj) + M * r0;
    // also intersect with the direct C0-type enclosure of the whole image (both are valid)
    IVector q2 = T.B * (yX - cj);
    for (int i = 0; i < n; i++) { interval z; if (intersection(q[i], q2[i], z)) q[i] = z; }
  }
  IVector Q(d);
  for (int a = 0; a < d; a++) Q[a] = q[a + 1] / interval(T.r[a]);
  return Q;
}

int main() {
  string formula; double step;
  int order;
  cin >> n >> formula >> K_IDX >> cval >> dirn >> order >> step;
  if (formula.rfind("par:", 0) == 0) {
    int np; cin >> np;
    for (int p = 0; p < np; p++) { Par P; string lo, hi; string fc; cin >> P.name >> lo >> hi >> fc;
      interval a = decEnclose(lo), b = decEnclose(hi);
      if (lo == hi) P.val = a; else P.val = interval(a.leftBound(), b.rightBound());
      P.mid = atof(fc.c_str());   // expansion point Fc (a double)
      PARS.push_back(P);
      printf("parameter %s in [%.17g, %.17g]\n", P.name.c_str(), P.val.leftBound(), P.val.rightBound()); }
  }
  cin >> m;
  int ns; cin >> ns;
  vector<HSet> H(ns);
  for (auto& S : H) {
    S.c = DVector(n); S.E = DMatrix(n, n - 1); S.r = DVector(n - 1);
    for (int i = 0; i < n; i++) cin >> S.c[i];
    for (int i = 0; i < n; i++) for (int a = 0; a < n - 1; a++) cin >> S.E[i][a];
    for (int a = 0; a < n - 1; a++) cin >> S.r[a];
    S.dc = DVector(n);
    if (!PARS.empty()) { for (int i = 0; i < n; i++) cin >> S.dc[i];
      if (S.dc[K_IDX] != 0.) { printf("dc not in section\n"); return 1; } }
    if (S.c[K_IDX] != cval) { printf("center not on section\n"); return 1; }
    for (int a = 0; a < n - 1; a++) if (S.E[K_IDX][a] != 0.) { printf("frame not in section\n"); return 1; }
    IMatrix M(n, n);
    // Target chart: y - c = tau * v + E q, with v = (double approx of) the vector field at c. For y in the section
    // this gives tau = 0 and q = the domain parametrisation, so the chart is consistent with N = {c + E q}.
    // Projecting along v (instead of e_k) makes the crossing-time smear of the Poincare map enclosure (which lies
    // along the flow direction) fall mostly into the discarded tau coordinate. Any v transverse to the section is valid.
    DMap fd(formula); for (auto& P : PARS) fd.setParameter(P.name, P.mid); DVector v = fd(S.c);
    if (!PROJFLOW) { for (int i = 0; i < n; i++) v[i] = (i == K_IDX) ? 1. : 0.; }
    if (v[K_IDX] == 0.) { printf("v not transverse\n"); return 1; }
    for (int i = 0; i < n; i++) { M[i][0] = v[i]; for (int a = 0; a < n - 1; a++) M[i][a + 1] = S.E[i][a]; }
    S.B = capd::matrixAlgorithms::gaussInverseMatrix(M);
  }
  // Extended system for an interval parameter: "par:F;var:x..;fun:f..;" -> "var:x..,F;fun:f..,0;"
  string fext = formula;
  if (!PARS.empty()) {
    if (PARS.size() != 1) { printf("only one parameter supported\n"); return 1; }
    EXT = true;
    string pre = "par:" + PARS[0].name + ";";
    if (fext.rfind(pre, 0) != 0) { printf("formula must start with %s\n", pre.c_str()); return 1; }
    fext = fext.substr(pre.size());
    size_t pf = fext.find(";fun:");
    fext.insert(pf, "," + PARS[0].name);
    size_t pe = fext.rfind(';');
    fext.insert(pe, ",0");
    printf("extended vector field: %s\n", fext.c_str());
  }
  int ne = EXT ? n + 1 : n;
  IMap f(fext);
  IOdeSolver solver(f, order);
  if (step > 0) { solver.setStep(interval(step)); solver.turnOffStepControl(); }
  ICoordinateSection section(ne, K_IDX, interval(cval));
  IPoincareMap pm(solver, section, dirn > 0 ? poincare::MinusPlus : poincare::PlusMinus);
  int d = n - 1;

  // disjointness of all pairs: enclose N_j (resp. N_i) in the normalised coordinates of N_i (resp. N_j);
  // the pair is disjoint if some coordinate range misses [-1,1].
  bool allok = true;
  // N_j is split into k^d sub-boxes (k = 1, then 12); each sub-box must be separated from N_i by some coordinate.
  auto sep = [&](int i, int j, int& which) {
    for (int k : {1, 12}) {
      long tot = 1; for (int a = 0; a < d; a++) tot *= k;
      bool all = true;
      for (long id = 0; id < tot && all; id++) {
        long t = id; IVector qq(d);
        for (int a = 0; a < d; a++) { int ia = t % k; t /= k;
          double lo = -H[j].r[a] + 2 * H[j].r[a] * ia / k, hi = -H[j].r[a] + 2 * H[j].r[a] * (ia + 1) / k;
          if (ia == 0) lo = -H[j].r[a]; if (ia == k - 1) hi = H[j].r[a];
          qq[a] = interval(lo, hi); }
        IVector y(n);
        for (int l = 0; l < n; l++) { interval s = H[j].c[l]; for (int a = 0; a < d; a++) s += interval(H[j].E[l][a]) * qq[a]; y[l] = s; }
        IVector ci(n); for (int l = 0; l < n; l++) ci[l] = H[i].c[l];
        IVector dy = y - ci;
        if (EXT) { interval phi = PARS[0].val - interval(PARS[0].mid);   // the sets move with F: add phi (dc_j - dc_i)
          for (int l = 0; l < n; l++) dy[l] += phi * (interval(H[j].dc[l]) - interval(H[i].dc[l])); }
        IVector q = H[i].B * dy;
        bool ok1 = false;
        for (int a = 0; a < d; a++) { interval u = q[a + 1] / interval(H[i].r[a]); if (u.leftBound() > 1 || u.rightBound() < -1) { which = a; ok1 = true; break; } }
        if (!ok1) all = false;
      }
      if (all) return true;
    }
    return false; };
  int ndis = 0;
  for (int i = 0; i < ns; i++) for (int j = i + 1; j < ns; j++) {
    int w1 = -1, w2 = -1;
    bool disj = sep(i, j, w1) || sep(j, i, w2);
    if (!disj) { printf("disjoint(N%d,N%d): FAIL\n", i, j); allok = false; } else ndis++;
  }
  printf("pairwise disjointness: %d of %d pairs certified\n", ndis, ns * (ns - 1) / 2);
  // transversality of the h-sets themselves: the section coordinate of the vector field has the crossing sign
  // (dirn) on every N_i (for every F in the parameter interval). The set N_i is enclosed in 4^d sub-boxes.
  {
    int nf = 0;
    for (int i = 0; i < ns; i++) {
      bool okf = true; const int k = 4; long tot = 1; for (int a = 0; a < d; a++) tot *= k;
      interval phi = EXT ? PARS[0].val - interval(PARS[0].mid) : interval(0.);
      for (long id = 0; id < tot && okf; id++) {
        long t = id; IVector qq(d);
        for (int a = 0; a < d; a++) { int ia = t % k; t /= k; qq[a] = interval(-H[i].r[a] + 2 * H[i].r[a] * ia / k, -H[i].r[a] + 2 * H[i].r[a] * (ia + 1) / k);
          if (ia == 0) qq[a].setLeftBound(-H[i].r[a]); if (ia == k - 1) qq[a].setRightBound(H[i].r[a]); }
        IVector y(ne);
        for (int l = 0; l < n; l++) { interval s = H[i].c[l] + phi * interval(H[i].dc[l]); for (int a = 0; a < d; a++) s += interval(H[i].E[l][a]) * qq[a]; y[l] = s; }
        if (EXT) y[n] = PARS[0].val;
        interval fk = f(y)[K_IDX];
        if (!(dirn > 0 ? fk.leftBound() > 0 : fk.rightBound() < 0)) okf = false;
      }
      if (okf) nf++; else { printf("transversality of N%d: FAIL\n", i); allok = false; }
    }
    printf("sets transversal to the section (crossing direction): %d of %d certified\n", nf, ns);
  }
  if (getenv("COV_CHECKONLY")) { printf(allok ? "CHECKS OK\n" : "CHECKS FAILED\n"); return allok ? 0 : 2; }
  interval rtGlobal(0.); bool firstGlobal = true;
  int nr; cin >> nr;
  for (int t = 0; t < nr; t++) {
    int i, j, K, Ke; cin >> i >> j >> K >> Ke;
    const HSet &S = H[i], &T = H[j];
    bool ok = true;
    interval rtAll;
    bool firstRt = true;
    // (E) edges
    int side[2];
    for (int e = 0; e < 2; e++) {
      double u = e == 0 ? -S.r[0] : S.r[0];
      int nb = 1; for (int a = 1; a < d; a++) nb *= Ke;
      interval Uhull; bool first = true;
      for (int b = 0; b < nb; b++) {
        IVector qb(d); qb[0] = interval(u);
        int bb = b;
        for (int a = 1; a < d; a++) { int id = bb % Ke; bb /= Ke;
          double lo = -S.r[a] + 2 * S.r[a] * id / Ke, hi = -S.r[a] + 2 * S.r[a] * (id + 1) / Ke;
          qb[a] = interval(lo, hi); }
        interval rt;
        IVector Q;
        try { Q = imageCoords(pm, S, qb, T, rt); }
        catch (exception& ex) { printf("rel %d->%d edge %d piece %d: exception %s\n", i, j, e, b, ex.what()); ok = false; break; }
        Uhull = first ? Q[0] : intervalHull(Uhull, Q[0]); first = false;
        rtAll = firstRt ? rt : intervalHull(rtAll, rt); firstRt = false;
      }
      side[e] = (Uhull.rightBound() < -1) ? -1 : (Uhull.leftBound() > 1 ? 1 : 0);
      printf("rel N%d=>N%d edge %s: Q0 in [%.6g, %.6g] side %d\n", i, j, e ? "right" : "left", Uhull.leftBound(), Uhull.rightBound(), side[e]);
    }
    if (!(side[0] != 0 && side[1] != 0 && side[0] == -side[1])) ok = false;
    // (A) whole set, adaptive bisection in q0: a piece is accepted if its image misses |Q0|<=1
    // or has all |Qs|<1; otherwise it is bisected (up to depth 50). Pieces tile [-r0,r0] exactly.
    double smax = 0; int nin = 0, nev = 0;
    vector<pair<pair<double,double>,int>> stack;
    for (int p = K - 1; p >= 0; p--) {
      double lo = -S.r[0] + 2 * S.r[0] * p / K, hi = -S.r[0] + 2 * S.r[0] * (p + 1) / K;
      if (p == K - 1) hi = S.r[0];
      if (p == 0) lo = -S.r[0];
      stack.push_back({{lo, hi}, 0});
    }
    while (!stack.empty() && ok) {
      auto pc = stack.back(); stack.pop_back();
      double lo = pc.first.first, hi = pc.first.second; int depth = pc.second;
      IVector qb(d);
      qb[0] = interval(lo, hi);
      for (int a = 1; a < d; a++) qb[a] = interval(-S.r[a], S.r[a]);
      interval rt; IVector Q;
      try { Q = imageCoords(pm, S, qb, T, rt); nev++; }
      catch (exception& ex) { printf("rel %d->%d piece [%g,%g]: exception %s\n", i, j, lo, hi, ex.what()); ok = false; break; }
      rtAll = intervalHull(rtAll, rt);
      if (Q[0].rightBound() < -1 || Q[0].leftBound() > 1) continue;
      double s = 0;
      for (int a = 1; a < d; a++) s = std::max(s, std::max(std::fabs(Q[a].leftBound()), std::fabs(Q[a].rightBound())));
      if (s < 1) { nin++; if (s > smax) smax = s; continue; }
      double mid = 0.5 * (lo + hi);
      if (depth >= 50 || !(mid > lo && mid < hi)) { printf("rel %d->%d: piece [%.17g,%.17g] fails, |Qs|=%g\n", i, j, lo, hi, s); smax = s; ok = false; break; }
      stack.push_back({{mid, hi}, depth + 1});
      stack.push_back({{lo, mid}, depth + 1});
    }
    if (!(smax < 1)) ok = false;
    if (ok) { rtGlobal = firstGlobal ? rtAll : intervalHull(rtGlobal, rtAll); firstGlobal = false; }
    printf("rel N%d=>N%d: %d image pieces evaluated, %d meet |Q0|<=1, max|Qs| there = %.6g, return time in [%.6g, %.6g]  => %s\n",
           i, j, nev, nin, smax, rtAll.leftBound(), rtAll.rightBound(), ok ? "COVERS" : "FAIL");
    fflush(stdout);
    if (!ok) allok = false;
  }
  // Half-step disjointness (used for the entropy of the flow): P(N_i) and N_j are disjoint for all i, j, where P is the
  // first return map (one crossing). N_i is split into HALFK pieces in q0; each image piece must miss N_j in some
  // normalised coordinate. Enabled when the input contains a final line "half HALFK".
  string tag; int halfK = 0;
  if (cin >> tag && tag == "half") cin >> halfK;
  if (halfK > 0) {
    // enclosure of P(piece) as a box in R^n (C0 Lohner set, F as an extra variable when EXT), then for each N_j the
    // normalised chart coordinates B_j (y - c_j - phi dc_j) / r_j of that box must miss [-1,1] in some coordinate.
    int ne = EXT ? n + 1 : n;
    vector<bool> pairOk(ns * ns, true);
    for (int i = 0; i < ns; i++) {
      for (int p = 0; p < halfK; p++) {
        double lo = -H[i].r[0] + 2 * H[i].r[0] * p / halfK, hi = -H[i].r[0] + 2 * H[i].r[0] * (p + 1) / halfK;
        if (p == 0) lo = -H[i].r[0]; if (p == halfK - 1) hi = H[i].r[0];
        IVector x(ne); IMatrix C(ne, ne); IVector r0(ne);
        DVector qm(d); IVector qb(d); qb[0] = interval(lo, hi);
        for (int a = 1; a < d; a++) qb[a] = interval(-H[i].r[a], H[i].r[a]);
        for (int a = 0; a < d; a++) qm[a] = qb[a].mid().leftBound();
        for (int l = 0; l < n; l++) { interval s = interval(H[i].c[l]); for (int a = 0; a < d; a++) s += interval(H[i].E[l][a]) * interval(qm[a]);
          x[l] = s; C[l][0] = (l == K_IDX) ? 1. : 0.; for (int a = 0; a < d; a++) C[l][a + 1] = H[i].E[l][a]; }
        x[K_IDX] = interval(cval);
        r0[0] = 0.; for (int a = 0; a < d; a++) r0[a + 1] = qb[a] - interval(qm[a]);
        interval phi(0.);
        if (EXT) { interval Fm(PARS[0].mid); phi = PARS[0].val - Fm; x[n] = Fm; C[n][n] = 1.; r0[n] = phi;
          for (int l = 0; l < n; l++) C[l][n] = H[i].dc[l]; }
        IVector Y;
        try { C0HOTripletonSet set(x, C, r0); interval rt; Y = pm(set, rt, 1); }
        catch (exception& ex) { printf("half-step %d piece %d: exception %s\n", i, p, ex.what()); for (int j = 0; j < ns; j++) pairOk[i * ns + j] = false; continue; }
        for (int j = 0; j < ns; j++) {
          IVector dy(n); for (int l = 0; l < n; l++) dy[l] = Y[l] - interval(H[j].c[l]) - phi * interval(H[j].dc[l]);
          IVector q = H[j].B * dy;
          bool miss = false;
          for (int a = 0; a < d; a++) { interval u = q[a + 1] / interval(H[j].r[a]); if (u.leftBound() > 1 || u.rightBound() < -1) miss = true; }
          if (!miss) pairOk[i * ns + j] = false;
        }
      }
    }
    int nh = 0;
    for (int i = 0; i < ns; i++) for (int j = 0; j < ns; j++) {
      if (pairOk[i * ns + j]) nh++; else { printf("half-step disjointness P(N%d) vs N%d: FAIL\n", i, j); allok = false; } }
    printf("half-step disjointness P(N_i) cap N_j = empty: %d of %d pairs certified\n", nh, ns * ns);
  }
  printf("return time of G on the union of the N_i: [%.10g, %.10g]\n", rtGlobal.leftBound(), rtGlobal.rightBound());
  printf(allok ? "ALL VERIFIED\n" : "NOT ALL VERIFIED\n");
  return allok ? 0 : 2;
}
