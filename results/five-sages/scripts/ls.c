#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "t5.h"
static int K; static int f[NV]; static int code[NR];
static int rowsof[NV][GS]; static int nrowsof[NV];
static unsigned long long rs=88172645463325252ULL;
static unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (unsigned)rs;}
static int rowcode(int r){int c[4]={0};for(int i=0;i<S;i++)c[f[RV[r][i]]]++; return c[0]*36+c[1]*6+c[2];}
static int cost(){int t=0;for(int v=0;v<NV;v++)for(int a=0;a<GS;a++)for(int b=a+1;b<GS;b++)if(code[GR[v][a]]==code[GR[v][b]])t++;return t;}
int main(int argc,char**argv){K=atoi(argv[1]);rs+=atoll(argv[2]);long maxit=atol(argv[3]);
 for(int v=0;v<NV;v++)nrowsof[v]=0;
 for(int r=0;r<NR;r++)for(int i=0;i<S;i++){int v=RV[r][i];rowsof[v][nrowsof[v]++]=r;}
 int best=1<<30;
 for(int restart=0;;restart++){
 for(int v=0;v<NV;v++)f[v]=rnd()%K;
 for(int r=0;r<NR;r++)code[r]=rowcode(r);
 int c=cost(); double T=2.0;
 for(long it=0;it<maxit;it++){
  int v=rnd()%NV,old=f[v],nw=(old+1+rnd()%(K-1))%K;
  f[v]=nw; int sv[GS];for(int j=0;j<nrowsof[v];j++){int r=rowsof[v][j];sv[j]=code[r];code[r]=rowcode(r);}
  int c2=cost(); int d=c2-c;
  if(d<=0 || (rnd()%100000)/100000.0 < __builtin_exp(-d/T)){c=c2;}
  else{f[v]=old;for(int j=0;j<nrowsof[v];j++)code[rowsof[v][j]]=sv[j];}
  T*=0.999995; if(T<0.05)T=0.05;
  if(c<best){best=c;fprintf(stderr,"restart %d it %ld best %d\n",restart,it,best);}
  if(c==0){for(int v=0;v<NV;v++)printf("%d ",f[v]);printf("\n");return 0;}
 }}
}
