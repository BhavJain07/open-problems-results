// debug: growth of enclosure of P^n(edge of N_i) for n=1..m
#include <cstdio>
#include <iostream>
#include "capd/capdlib.h"
using namespace capd; using namespace std;
int main(int argc,char**argv){
  int which=atoi(argv[1]); int order=atoi(argv[2]); double step=atof(argv[3]); int setType=atoi(argv[4]);
  int n,K,dir,order0;double c,step0;string fs;cin>>n>>fs>>K>>c>>dir>>order0>>step0;int m;cin>>m;int ns;cin>>ns;
  DVector cc(n);DMatrix E(n,n-1);DVector r(n-1);
  for(int s=0;s<ns;s++){DVector c1(n);DMatrix E1(n,n-1);DVector r1(n-1);for(int i=0;i<n;i++)cin>>c1[i];for(int i=0;i<n;i++)for(int a=0;a<n-1;a++)cin>>E1[i][a];for(int a=0;a<n-1;a++)cin>>r1[a];
    if(s==which){cc=c1;E=E1;r=r1;}}
  IMap f(fs); IOdeSolver solver(f,order); if(step>0){solver.setStep(interval(step));solver.turnOffStepControl();}
  ICoordinateSection sec(n,K,interval(c)); IPoincareMap pm(solver,sec,poincare::MinusPlus);
  IVector x(n),r0(n);IMatrix C(n,n);for(int i=0;i<n;i++){x[i]=cc[i];C[i][0]=(i==K);for(int a=0;a<n-1;a++)C[i][a+1]=E[i][a];}
  r0[1]=-r[0];for(int a=1;a<n-1;a++)r0[a+1]=interval(-r[a],r[a]);
  for(int k=1;k<=m;k++){
    IVector y;
    try{
    if(setType==0){C0HOTripletonSet s(x,C,r0); y=pm(s,k);}
    else if(setType==1){C0Rect2Set s(x,C,r0); y=pm(s,k);}
    else {C0TripletonSet s(x,C,r0); y=pm(s,k);}
    }catch(exception&e){printf("k=%d exception\n",k);break;}
    double w=0;for(int i=0;i<n;i++)w=std::max(w,y[i].rightBound()-y[i].leftBound());
    printf("k=%d maxwidth=%.3e  y1=[%.6f,%.6f]\n",k,w,y[1].leftBound(),y[1].rightBound());fflush(stdout);}
}
