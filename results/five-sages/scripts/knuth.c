// Knuth estimate of DFS tree size (same order/pruning as dfs.c). usage: knuth pairs K probes
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int NV,NP,K; int pn[4000],pa[4000][4],pb[4000][4];
int order[200],pos[200],f[200]; int chk[200][4000],nchk[200];
int bad(int p){int ca[4]={0},cb[4]={0};for(int i=0;i<pn[p];i++){ca[f[pa[p][i]]]++;cb[f[pb[p][i]]]++;}
 for(int c=0;c<K;c++)if(ca[c]!=cb[c])return 0;return 1;}
unsigned long long rs=1234567;unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int main(int argc,char**argv){FILE*F=fopen(argv[1],"r");K=atoi(argv[2]);int probes=atoi(argv[3]);
 fscanf(F,"%d %d",&NV,&NP);for(int p=0;p<NP;p++){fscanf(F,"%d",&pn[p]);for(int i=0;i<pn[p];i++)fscanf(F,"%d",&pa[p][i]);for(int i=0;i<pn[p];i++)fscanf(F,"%d",&pb[p][i]);}
 int as[200]={0};
 for(int d=0;d<NV;d++){int best=-1,bs=-1;
  for(int v=0;v<NV;v++)if(!as[v]){int s=0,t=0;
   for(int p=0;p<NP;p++){int in=0,miss=0;for(int i=0;i<pn[p];i++){if(pa[p][i]==v||pb[p][i]==v)in=1;else{if(!as[pa[p][i]])miss++;if(!as[pb[p][i]])miss++;}}
    if(in){if(miss==0)s+=1000;else t+=10-miss;}}
   if(s+t>bs){bs=s+t;best=v;}}
  order[d]=best;as[best]=1;pos[best]=d;}
 for(int p=0;p<NP;p++){int m=0;for(int i=0;i<pn[p];i++){if(pos[pa[p][i]]>m)m=pos[pa[p][i]];if(pos[pb[p][i]]>m)m=pos[pb[p][i]];}chk[m][nchk[m]++]=p;}
 double tot=0; double lvl[201]={0};
 for(int pr=0;pr<probes;pr++){double w=1;int mx=-1;
  for(int d=0;d<NV;d++){int v=order[d];int ok[4],n=0;
   for(int c=0;c<K&&c<=mx+1;c++){f[v]=c;int g=1;for(int j=0;j<nchk[d];j++)if(bad(chk[d][j])){g=0;break;}if(g)ok[n++]=c;}
   tot+=w; lvl[d]+=w; if(!n)break; w*=n; int c=ok[rnd()%n]; f[v]=c; if(c>mx)mx=c;}
 }
 printf("est nodes %.3e\n",tot/probes);
 for(int d=0;d<NV;d+=5)printf("d%d %.2e\n",d,lvl[d]/probes);}
