// independent check of the lavidal/SolvedConjectures 4x7 circle counterexample
#include <stdio.h>
#include <stdlib.h>
#include "cover.h"
int cd(int a,int b,int L){int t=((a-b)%L+L)%L; return t<L-t?t:L-t;}
int main(){
  int X[4]={0,2,6,8}, Y[7]={0,3,8,9,14,15,20}, r=5;
  bs sx[4]={0},sy[7]={0},sp[28]={0};
  for(int i=0;i<4;i++)for(int j=0;j<4;j++) if(cd(X[i],X[j],12)<=r) bs_set(&sx[i],j);
  for(int i=0;i<7;i++)for(int j=0;j<7;j++) if(cd(Y[i],Y[j],23)<=r) bs_set(&sy[i],j);
  for(int c=0;c<28;c++)for(int p=0;p<28;p++) if(cd(X[c/7],X[p/7],12)+cd(Y[c%7],Y[p%7],23)<=r) bs_set(&sp[c],p);
  printf("cov X=%d cov Y=%d cov XxY=%d\n",mincover(4,4,sx,4),mincover(7,7,sy,7),mincover(28,28,sp,28));
}
