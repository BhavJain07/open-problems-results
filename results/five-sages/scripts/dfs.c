// Plain DFS over views in a greedy order; prune when a fully-assigned pair has equal multisets.
// usage: dfs pairs.txt K [maxnodes]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int NV,NP,K; int pn[4000],pa[4000][4],pb[4000][4];
int order[200],pos[200],f[200]; long long nodes=0,maxnodes;
int chk[200][4000],nchk[200];
int bad(int p){int ca[4]={0},cb[4]={0};for(int i=0;i<pn[p];i++){ca[f[pa[p][i]]]++;cb[f[pb[p][i]]]++;}
 for(int c=0;c<K;c++)if(ca[c]!=cb[c])return 0;return 1;}
long long sols=0;
void dfs(int d,int mx){nodes++; if(nodes>maxnodes){printf("ABORT nodes %lld\n",nodes);exit(0);}
 if(d==NV){sols++; printf("SOL:");for(int i=0;i<NV;i++)printf(" %d",f[i]);printf("\n");exit(0);}
 int v=order[d];
 for(int c=0;c<K && c<=mx+1;c++){f[v]=c;int ok=1;
  for(int j=0;j<nchk[d];j++)if(bad(chk[d][j])){ok=0;break;}
  if(ok)dfs(d+1,c>mx?c:mx);}
 f[v]=-1;}
int main(int argc,char**argv){FILE*F=fopen(argv[1],"r");K=atoi(argv[2]);maxnodes=argc>3?atoll(argv[3]):(long long)4e18;
 fscanf(F,"%d %d",&NV,&NP);for(int p=0;p<NP;p++){fscanf(F,"%d",&pn[p]);for(int i=0;i<pn[p];i++)fscanf(F,"%d",&pa[p][i]);for(int i=0;i<pn[p];i++)fscanf(F,"%d",&pb[p][i]);}
 // greedy order: repeatedly pick view maximizing number of pairs completed (ties: most pairs touched with assigned)
 int as[200]={0};
 for(int d=0;d<NV;d++){int best=-1,bs=-1;
  for(int v=0;v<NV;v++)if(!as[v]){int s=0,t=0;
   for(int p=0;p<NP;p++){int in=0,miss=0;for(int i=0;i<pn[p];i++){if(pa[p][i]==v||pb[p][i]==v)in=1;else{if(!as[pa[p][i]])miss++;if(!as[pb[p][i]])miss++;}}
    if(in){if(miss==0)s+=1000;else t+=10-miss;}}
   if(s+t>bs){bs=s+t;best=v;}}
  order[d]=best;as[best]=1;pos[best]=d;}
 for(int p=0;p<NP;p++){int m=0;for(int i=0;i<pn[p];i++){if(pos[pa[p][i]]>m)m=pos[pa[p][i]];if(pos[pb[p][i]]>m)m=pos[pb[p][i]];}chk[m][nchk[m]++]=p;}
 for(int d=0;d<NV;d++)fprintf(stderr,"%d:%d ",d,nchk[d]);fprintf(stderr,"\n");
 memset(f,-1,sizeof f);dfs(0,-1);printf("UNSAT nodes %lld\n",nodes);}
