// Nonrigorous Rossler exploration: return map on {x=0, x'>0}.
#include <cstdio>
#include "capd/capdlib.h"
using namespace capd;
int main(){
  DMap f("par:a,b,c;var:x,y,z;fun:-y-z,x+a*y,b+z*(x-c);"); f.setParameter("a",0.2);f.setParameter("b",0.2);f.setParameter("c",5.7);
  DOdeSolver s(f,20); DCoordinateSection sec(3,0,0.); DPoincareMap pm(s,sec,poincare::MinusPlus);
  DVector x(3); x[0]=0;x[1]=-5;x[2]=0.03;
  for(int i=0;i<100;i++) x=pm(x);
  for(int i=0;i<2000;i++){DVector y=pm(x); printf("%.10f %.10f %.10f %.10f\n",x[1],x[2],y[1],y[2]); x=y;}
}
