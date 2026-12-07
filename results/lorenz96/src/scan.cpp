// Nonrigorous (CAPD double, Taylor order 20) scan of the fundamental domain of W^u(p) for P^2:
// prints sign changes of the u-coordinate of P^(2j)(p+u e_u) with small |u|,|s| (homoclinic crossings).
// usage: scan u0 lam n J eps  < pframe
#include <cstdio>
#include <cmath>
#include <vector>
#include "capd/capdlib.h"
using namespace capd;
DMatrix E(4,4), Ei(4,4); DVector p(4);
int main(int argc,char**argv){
  DMap f("var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8;");
  DOdeSolver sol(f,20); DCoordinateSection sec(5,0,2.); DPoincareMap pm(sol,sec,poincare::MinusPlus);
  for(int i=0;i<4;i++)scanf("%lf",&p[i]);for(int i=0;i<4;i++)for(int j=0;j<4;j++)scanf("%lf",&E[i][j]);
  Ei=capd::matrixAlgorithms::inverseMatrix(E);
  double u0=atof(argv[1]),lam=atof(argv[2]);int n=atoi(argv[3]),J=atoi(argv[4]);double eps=atof(argv[5]);
  for(int sg=-1;sg<=1;sg+=2){std::vector<double> prev;double uprev=0;
    for(int a=0;a<=n;a++){double u=sg*u0*exp(log(lam)*a/n);DVector x(5);x[0]=2;for(int i=0;i<4;i++)x[i+1]=p[i]+u*E[i][0];
      std::vector<double> cur;
      for(int j=1;j<=J;j++){x=pm(x);x=pm(x);DVector y(4);for(int i=0;i<4;i++)y[i]=x[i+1]-p[i];DVector q=Ei*y;
        double sn=std::max(fabs(q[1]),std::max(fabs(q[2]),fabs(q[3])));cur.push_back(q[0]);cur.push_back(sn);}
      if(a>0)for(int j=0;j<J;j++){double u1=prev[2*j],u2=cur[2*j];
        if(u1*u2<=0&&fabs(u1)<eps&&fabs(u2)<eps&&cur[2*j+1]<eps)printf("cross u in [%.15g,%.15g] j=%d s=%.4g u_j %.4g %.4g\n",uprev,u,j+1,cur[2*j+1],u1,u2);}
      prev=cur;uprev=u;fflush(stdout);}}
}
