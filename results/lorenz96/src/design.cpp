// Nonrigorous design helper for Lorenz-96: refine homoclinic point on W^u_loc(p) and preview images of h-set corners.
// stdin: p(4) ; E (4x4, columns = frame) ; mode...
#include <cstdio>
#include <cmath>
#include "capd/capdlib.h"
using namespace capd;
DMatrix E(4,4), Ei(4,4); DVector p(4);
DMap f("var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8;");
DOdeSolver sol(f,20); DCoordinateSection sec(5,0,2.); DPoincareMap pm(sol,sec,poincare::MinusPlus);
DVector toX(const DVector&q){DVector x(5);x[0]=2;DVector y=p+E*q;for(int i=0;i<4;i++)x[i+1]=y[i];return x;}
DVector toQ(const DVector&x){DVector y(4);for(int i=0;i<4;i++)y[i]=x[i+1]-p[i];return Ei*y;}
DVector G(const DVector&q,int m){DVector x=toX(q);for(int j=0;j<m;j++)x=pm(x);return toQ(x);}
int main(int argc,char**argv){
  for(int i=0;i<4;i++)scanf("%lf",&p[i]);for(int i=0;i<4;i++)for(int j=0;j<4;j++)scanf("%lf",&E[i][j]);
  Ei=capd::matrixAlgorithms::inverseMatrix(E);
  int mode=atoi(argv[1]);
  if(mode==0){ // bisection for u_j = 0 crossing between u1,u2 with P^(2j)
    double u1=atof(argv[2]),u2=atof(argv[3]);int j=atoi(argv[4]);
    auto ufun=[&](double u){DVector q(4);q[0]=u;return G(q,2*j)[0];};
    double f1=ufun(u1);
    for(int it=0;it<60;it++){double um=0.5*(u1+u2),fm=ufun(um);if(fm*f1>0){u1=um;f1=fm;}else u2=um;}
    printf("%.17g\n",0.5*(u1+u2));
    DVector q(4);q[0]=0.5*(u1+u2);for(int jj=1;jj<=j+4;jj++){DVector r=G(q,2*jj);printf("j=%d Q=%.6e %.6e %.6e %.6e\n",jj,r[0],r[1],r[2],r[3]);}
  }
  if(mode==1){ // preview: center uc, half widths b (u) and d (s), m returns: print images of edges and corners
    double uc=atof(argv[2]),b=atof(argv[3]),d=atof(argv[4]);int m=atoi(argv[5]);
    for(int su=-1;su<=1;su++)for(int k=0;k<9;k++){if(k>0&&su==0)continue;DVector q(4);q[0]=uc+su*b;
      if(k>0){q[1]=((k&1)?d:-d);q[2]=((k&2)?d:-d);q[3]=((k&4)?d:-d);if(k==8){q[1]=q[2]=q[3]=0;}}
      DVector r=G(q,m);printf("su=%d k=%d -> %.6e %.6e %.6e %.6e\n",su,k,r[0],r[1],r[2],r[3]);}
  }
}
// mode 2 appended via separate main is not possible; see design2.cpp
