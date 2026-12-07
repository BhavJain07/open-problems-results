#include <cstdio>
#include <iostream>
#include "capd/capdlib.h"
using namespace capd; using namespace std;
DMap f("var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8;");
DOdeSolver sol(f,24); DCoordinateSection sec(5,0,2.); DPoincareMap pm(sol,sec,poincare::MinusPlus);
int main(){ int n,K,dir,order0;double c,step0;string fs;cin>>n>>fs>>K>>c>>dir>>order0>>step0;int m;cin>>m;int ns;cin>>ns;
  DVector c1(5);DMatrix E1(5,4);DVector r1(4);for(int i=0;i<n;i++)cin>>c1[i];for(int i=0;i<n;i++)for(int a=0;a<n-1;a++)cin>>E1[i][a];for(int a=0;a<n-1;a++)cin>>r1[a];
  for(int col=0;col<4;col++){ for(int k=1;k<=6;k++){DVector x=c1,y=c1;for(int i=0;i<5;i++){x[i]+=1e-6*E1[i][col];y[i]-=1e-6*E1[i][col];}
     for(int j=0;j<k;j++){x=pm(x);y=pm(y);} DVector d=(x-y)/2e-6; printf("col %d P^%d |D v|=%.4e\n",col,k,sqrt(d*d));}}
}
