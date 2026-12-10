// Annealing on smooth phi-type energy E = sum_pairs (T/d)^q (squared-L2 d), column swaps, run col fixed.
// usage: sa3 n k T seed iters t0 q   -> prints FOUND + design when min d >= T
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static int n,k,T; static int X[8][64]; static double q; static double PW[20000];
static unsigned long long rs; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int dist(int i,int j){int s=0;for(int c=0;c<k;c++){int d=X[c][i]-X[c][j];s+=d*d;}return s;}
static double rowE(int i,int skip){double e=0;for(int j=0;j<n;j++)if(j!=i&&j!=skip)e+=PW[dist(i,j)];return e;}
static int mind(){int m=1<<30;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int d=dist(i,j);if(d<m)m=d;}return m;}
int main(int argc,char**argv){n=atoi(argv[1]);k=atoi(argv[2]);T=atoi(argv[3]);rs=atoll(argv[4])*2654435761ULL+99;long iters=atol(argv[5]);double t0=atof(argv[6]);q=atof(argv[7]);
 for(int d=1;d<20000;d++)PW[d]=pow((double)T/d,q);
 for(int c=0;c<k;c++){for(int i=0;i<n;i++)X[c][i]=i; if(c)for(int i=n-1;i>0;i--){int j=rnd()%(i+1);int t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;}}
 double temp=t0; int best=0;
 for(long it=0;it<iters;it++){
   int c=1+rnd()%(k-1), i=rnd()%n, j=rnd()%n; if(i==j)continue;
   double before=rowE(i,j)+rowE(j,i);
   int t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;
   double after=rowE(i,j)+rowE(j,i);
   double dE=after-before;
   if(dE<=0 || (double)(rnd()%1000000)/1e6 < exp(-dE/temp)){
     if(0){int m=0; if(m>best)best=m; if(m>=T){printf("FOUND n=%d k=%d T=%d metric=0\n",n,k,T);for(int r=0;r<n;r++){for(int cc=0;cc<k;cc++)printf("%d ",X[cc][r]);printf("\n");}return 0;}}
   } else {t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;}
   if(it%500==0){int m=mind(); if(m>best)best=m; if(m>=T){printf("FOUND n=%d k=%d T=%d metric=0\n",n,k,T);for(int r=0;r<n;r++){for(int cc=0;cc<k;cc++)printf("%d ",X[cc][r]);printf("\n");}return 0;}}
   if(it%1000==0){temp*=0.998; if(temp<t0*1e-3)temp=t0;}
 }
 printf("FAIL best=%d\n",best); return 1;}
