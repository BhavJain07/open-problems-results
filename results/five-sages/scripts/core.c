// Greedy group deletion guided by local search. usage: core pairs groups K seed its restarts
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
int NV,NP,K,NG; int pn[4000],pa[4000][4],pb[4000][4]; int f[200];
int gp[200][15]; int act[200]; int pact[4000];
int occ[200][400],nocc[200];
unsigned long long rs=88172645463325252ULL;unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int bad(int p){if(!pact[p])return 0;int ca[4]={0},cb[4]={0};for(int i=0;i<pn[p];i++){ca[f[pa[p][i]]]++;cb[f[pb[p][i]]]++;}
 for(int c=0;c<K;c++)if(ca[c]!=cb[c])return 0;return 1;}
void setp(){memset(pact,0,sizeof pact);for(int g=0;g<NG;g++)if(act[g])for(int j=0;j<15;j++)pact[gp[g][j]]=1;}
int ls(long maxit,int R){int best=1<<30;
 for(int r=0;r<R;r++){for(int v=0;v<NV;v++)f[v]=rnd()%K;int c=0;for(int p=0;p<NP;p++)c+=bad(p);double T=1.5;
  for(long it=0;it<maxit;it++){int v=rnd()%NV,old=f[v],nw=(old+1+rnd()%(K-1))%K;
   int b0=0;for(int j=0;j<nocc[v];j++)b0+=bad(occ[v][j]);f[v]=nw;int b1=0;for(int j=0;j<nocc[v];j++)b1+=bad(occ[v][j]);
   int d=b1-b0;if(d<=0||(rnd()%1000000)/1e6<exp(-d/T))c+=d;else f[v]=old;T*=0.99999;if(T<0.08)T=0.08;
   if(c<best)best=c;if(c==0)return 0;}}
 return best;}
int main(int argc,char**argv){FILE*F=fopen(argv[1],"r");FILE*G=fopen(argv[2],"r");K=atoi(argv[3]);rs+=atoi(argv[4]);long its=atol(argv[5]);int R=atoi(argv[6]);
 fscanf(F,"%d %d",&NV,&NP);for(int p=0;p<NP;p++){fscanf(F,"%d",&pn[p]);for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pa[p][i]);occ[pa[p][i]][nocc[pa[p][i]]++]=p;}for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pb[p][i]);occ[pb[p][i]][nocc[pb[p][i]]++]=p;}}
 fscanf(G,"%d",&NG);for(int g=0;g<NG;g++){int n;fscanf(G,"%d",&n);for(int j=0;j<n;j++)fscanf(G,"%d",&gp[g][j]);act[g]=1;}
 int ord[200];for(int g=0;g<NG;g++)ord[g]=g;for(int g=NG-1;g>0;g--){int j=rnd()%(g+1);int t=ord[g];ord[g]=ord[j];ord[j]=t;}
 setp(); printf("full best %d\n",ls(its,R));fflush(stdout);
 for(int k=0;k<NG;k++){int g=ord[k];act[g]=0;setp();int b=ls(its,R);if(b==0){act[g]=1;}
   int n=0;for(int h=0;h<NG;h++)n+=act[h];printf("try %d -> best %d, active %d\n",g,b,n);fflush(stdout);}
 printf("CORE");for(int g=0;g<NG;g++)if(act[g])printf(" %d",g);printf("\n");}
