// Rigorous C^r enclosure of the Poincare map {p = 0, pdot < 0} for the Nose-Hoover oscillator
//   x' = p,  p' = -x - z p,  z' = (p^2 - 1)/Q.
// Input: Qnum Qden direction nret degree order, then 3 lines "lo hi" (hex floats).
// Output: OK, return time, P(box), Taylor coefficients up to degree (hex float bounds).
#include <cstdio>
#include <iostream>
#include <string>
#include "capd/capdlib.h"
using namespace capd;
using namespace std;
using capd::autodiff::Node;

void vf(Node, Node in[], int, Node out[], int, Node par[], int) {
  out[0] = in[1];
  out[1] = -in[0] - in[2] * in[1];
  out[2] = (sqr(in[1]) - 1.0) * par[0];  // par[0] = 1/Q
}
static double rdhex() { string s; cin >> s; return strtod(s.c_str(), nullptr); }
static void pr(const interval& x) { printf("%a %a\n", x.leftBound(), x.rightBound()); }

int main() {
  double qn, qd; int dir, nret, degree, order;
  cin >> qn >> qd >> dir >> nret >> degree >> order;
  const int D = 3;
  IVector x(D);
  for (int i = 0; i < D; ++i) { double lo = rdhex(), hi = rdhex(); x[i] = interval(lo, hi); }
  IMap f(vf, D, D, 1, degree);
  f.setParameter(0, interval(qd) / interval(qn));
  ICnOdeSolver solver(f, order);
  ICoordinateSection section(D, 1, interval(0.0));
  poincare::CrossingDirection cd = dir > 0 ? poincare::PlusMinus : (dir < 0 ? poincare::MinusPlus : poincare::Both);
  ICnPoincareMap pm(solver, section, cd);
  pm.setMaxReturnTime(100.);
  CnMultiMatrixRect2Set set(x, degree);
  IJet jet(D, D, degree);
  interval rt;
  try {
    IVector y = pm(set, jet, rt, nret);
    jet = pm.computeDP(jet);  // flow jet -> Poincare-map jet (return-time corrections)
    printf("OK\n"); pr(rt);
    for (int i = 0; i < D; ++i) pr(y[i]);
    for (int k = 1; k <= degree; ++k) {
      Multipointer p = jet.first(k);
      do {
        printf("M");
        for (size_t j = 0; j < p.dimension(); ++j) printf(" %d", (int)p[j]);
        printf("\n");
        IVector v = jet(p);
        for (int i = 0; i < D; ++i) pr(v[i]);
      } while (jet.hasNext(p));
    }
  } catch (exception& e) { printf("FAIL %s\n", e.what()); return 1; }
  return 0;
}
