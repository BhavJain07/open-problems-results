// LS printing the violated pairs of the best assignment found. usage: lsres pairs K seed maxit
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int NV,NP,K; int pn[4000],pa[4000][4],pb[4000][4]; int f[200],bf[200];
int occ[200][400],nocc[200];
unsigned long long rs=88172645463325252ULL;unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int bad(int p){int ca[4]={0},cb[4]={0};for(int i=0;i<pn[p];i++){ca[f[pa[p][i]]]++;cb[f[pb[p][i]]]++;}
 for(int c=0;c<K;c++)if(ca[c]!=cb[c])return 0;return 1;}
int main(int argc,char**argv){FILE*F=fopen(argv[1],"r");K=atoi(argv[2]);rs+=atoll(argv[3]);long maxit=atol(argv[4]);
 fscanf(F,"%d %d",&NV,&NP);for(int p=0;p<NP;p++){fscanf(F,"%d",&pn[p]);for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pa[p][i]);occ[pa[p][i]][nocc[pa[p][i]]++]=p;}for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pb[p][i]);occ[pb[p][i]][nocc[pb[p][i]]++]=p;}}
 int best=1<<30;
 for(int v=0;v<NV;v++)f[v]=rnd()%K; int c=0;for(int p=0;p<NP;p++)c+=bad(p);
 double T=1.5;
 for(long it=0;it<maxit;it++){int v=rnd()%NV,old=f[v],nw=(old+1+rnd()%(K-1))%K;
  int b0=0;for(int j=0;j<nocc[v];j++)b0+=bad(occ[v][j]); f[v]=nw; int b1=0;for(int j=0;j<nocc[v];j++)b1+=bad(occ[v][j]);
  int d=b1-b0; if(d<=0||(rnd()%1000000)/1e6<exp(-d/T))c+=d; else f[v]=old;
  T*=0.99999;if(T<0.08)T=0.08;
  if(c<best){best=c;for(int i=0;i<NV;i++)bf[i]=f[i];}}
 for(int i=0;i<NV;i++)f[i]=bf[i];
 printf("best %d\nF",best);for(int i=0;i<NV;i++)printf(" %d",f[i]);printf("\n");
 for(int p=0;p<NP;p++)if(bad(p))printf("P %d\n",p);}
