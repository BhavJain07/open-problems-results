// Forward-checking search with propagation; Knuth estimator or full search.
// usage: fc pairs K mode(est|full) [probes|maxnodes] [seed]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int NV,NP,K; int pn[4000],pa[4000][4],pb[4000][4];
int occ[200][400],nocc[200];
typedef struct { unsigned char dom[200]; } St;
static inline int popc(int x){return __builtin_popcount(x);}
// check pair p given domains; returns 0 if violated for sure; filters if one var left unassigned.
int prop(St*s){
  int changed=1;
  while(changed){changed=0;
    for(int p=0;p<NP;p++){
      int un=-1,nun=0,side=0; int ca[4]={0},cb[4]={0};
      for(int i=0;i<pn[p];i++){int v=pa[p][i];if(popc(s->dom[v])==1)ca[__builtin_ctz(s->dom[v])]++;else{nun++;un=v;side=0;}}
      for(int i=0;i<pn[p];i++){int v=pb[p][i];if(popc(s->dom[v])==1)cb[__builtin_ctz(s->dom[v])]++;else{nun++;un=v;side=1;}}
      if(nun>1)continue;
      if(nun==0){int eq=1;for(int c=0;c<K;c++)if(ca[c]!=cb[c])eq=0; if(eq)return 0; continue;}
      int nd=0;
      for(int c=0;c<K;c++)if(s->dom[un]>>c&1){int xa[4],xb[4];memcpy(xa,ca,16);memcpy(xb,cb,16);if(side)xb[c]++;else xa[c]++;
        int eq=1;for(int d=0;d<K;d++)if(xa[d]!=xb[d])eq=0; if(!eq)nd|=1<<c;}
      if(nd!=s->dom[un]){s->dom[un]=nd;if(!nd)return 0;changed=1;}
    }
  }
  return 1;
}
int pick(St*s){int best=-1,bd=99,bdeg=-1;
  for(int v=0;v<NV;v++){int d=popc(s->dom[v]);if(d<=1)continue;
    if(d<bd||(d==bd&&nocc[v]>bdeg)){bd=d;bdeg=nocc[v];best=v;}}
  return best;}
unsigned long long rs=1;unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
long long nodes=0,maxnodes;
int full(St*s,int depth){nodes++; if(nodes>maxnodes)return -1;
  int v=pick(s); if(v<0){printf("SOL");for(int i=0;i<NV;i++)printf(" %d",__builtin_ctz(s->dom[i]));printf("\n");return 1;}
  for(int c=0;c<K;c++)if(s->dom[v]>>c&1){St t=*s;t.dom[v]=1<<c;if(prop(&t)){int r=full(&t,depth+1);if(r)return r;}}
  return 0;}
int main(int argc,char**argv){FILE*F=fopen(argv[1],"r");K=atoi(argv[2]);
 fscanf(F,"%d %d",&NV,&NP);for(int p=0;p<NP;p++){fscanf(F,"%d",&pn[p]);for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pa[p][i]);occ[pa[p][i]][nocc[pa[p][i]]++]=p;}for(int i=0;i<pn[p];i++){fscanf(F,"%d",&pb[p][i]);occ[pb[p][i]][nocc[pb[p][i]]++]=p;}}
 St s0; for(int v=0;v<NV;v++)s0.dom[v]=(1<<K)-1;
 s0.dom[0]=1; // symbol symmetry: first view gets symbol 0
 if(!prop(&s0)){printf("UNSAT at root\n");return 0;}
 if(!strcmp(argv[3],"est")){int probes=atoi(argv[4]);rs+=argc>5?atoi(argv[5]):0;double tot=0;
  for(int pr=0;pr<probes;pr++){St s=s0;double w=1;
   while(1){tot+=w;int v=pick(&s);if(v<0)break;St ch[4];int n=0;
     for(int c=0;c<K;c++)if(s.dom[v]>>c&1){St t=s;t.dom[v]=1<<c;if(prop(&t))ch[n++]=t;}
     if(!n)break;w*=n;s=ch[rnd()%n];}
  }
  printf("est nodes %.3e\n",tot/probes);}
 else {maxnodes=atoll(argv[4]);int r=full(&s0,0);printf("result %d nodes %lld\n",r,nodes);}
}
