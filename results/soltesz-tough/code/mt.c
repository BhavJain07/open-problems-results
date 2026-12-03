/* mt.c -- find minimally t-tough graphs with t <= TMAX (default 1/2) and min degree >= 2.
   Reads graph6 on stdin (n <= 32). For each graph:
     tau = min |S|/w(G-S) over S with w(G-S) >= 2 (exact, but only computed when tau <= TMAX;
           pruning: if |S|/w <= TMAX <= 1/2 then w >= 2|S| so |S| <= n/3).
     minimal <=> every edge e is a bridge of G-S for some S (u,v notin S) with w(G-S)+1 > |S|/tau
           (S = empty allowed: bridges of G).  [KKV Prop 2.5; for tau<=1/2 such S has w>=2|S|.]
   Prints every graph with tau <= TMAX that is minimally tau-tough, with its min degree.
   Usage: mt [num den] [strict]   (strict: only tau < num/den)                                   */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint32_t M;
static int n; static M adj[32], full;
static int comps(M alive){ int c=0; while(alive){ M fr=alive&-alive, seen=fr; while(fr){ int v=__builtin_ctz(fr); fr&=fr-1; M nb=adj[v]&alive&~seen; seen|=nb; fr|=nb;} alive&=~seen; c++;} return c;}
static int reach(M alive,int u,int v,int eu,int ev){ /* is v reachable from u in G[alive] minus edge eu-ev */
  M seen=1u<<u, fr=seen; while(fr){ int x=__builtin_ctz(fr); fr&=fr-1; M nb=adj[x]&alive&~seen;
    if(x==eu) nb&=~(1u<<ev); if(x==ev) nb&=~(1u<<eu); if(nb>>v&1) return 1; seen|=nb; fr|=nb;} return 0;}
static int smax;
/* iterate subsets of size k via Gosper */
static long tn,td; /* current best ratio tn/td */
static int ne; static int eu_[512],ev_[512]; static char cov[512]; static int ncov;
static void cover_with(M S){ M alive=full&~S; for(int i=0;i<ne;i++) if(!cov[i]){ int u=eu_[i],v=ev_[i]; if((S>>u&1)||(S>>v&1)) continue;
   if(!reach(alive,u,v,u,v)){cov[i]=1;ncov++;} } }
int main(int argc,char**argv){ long Tn=1,Td=2; int strict=0; if(argc>=3){Tn=atol(argv[1]);Td=atol(argv[2]);} if(argc>=4) strict=1;
  static char line[1024]; long cnt=0,low=0,hits=0,hitsd2=0;
  while(fgets(line,sizeof line,stdin)){ char*p=line; if(*p=='>')continue; n=*p++-63; if(n>32||n<2) continue; memset(adj,0,sizeof adj);
    full=(n==32)?~0u:((1u<<n)-1);
    int k=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++){ int byte=k/6,bit=5-k%6; if((p[byte]-63)>>bit&1){adj[i]|=1u<<j;adj[j]|=1u<<i;} k++;}
    cnt++;
    if(comps(full)!=1) continue;
    smax=n/3; tn=-1;td=1;
    /* tau over S with |S|<=smax */
    for(int s=1;s<=smax;s++){ M S=(1u<<s)-1; while(S<=full && S!=0){ int c=comps(full&~S);
        if(c>=2 && (tn<0 || (long)s*td < tn*(long)c)){tn=s;td=c;}
        M cc=S&-S, r=S+cc; if(r==0) break; S=(((r^S)>>2)/cc)|r; } }
    if(tn<0) continue;
    if(strict? !(tn*Td < Tn*td) : !(tn*Td <= Tn*td)) continue;
    low++;
    ne=0; for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]>>j&1){eu_[ne]=i;ev_[ne]=j;cov[ne]=0;ne++;}
    ncov=0; cover_with(0);
    for(int s=1;s<=smax && ncov<ne;s++){ M S=(1u<<s)-1; while(S<=full && S!=0 && ncov<ne){ int c=comps(full&~S);
        /* witness: (c+1) > s/tau = s*td/tn  <=> (c+1)*tn > s*td */
        if((long)(c+1)*tn > (long)s*td) cover_with(S);
        M cc=S&-S, r=S+cc; if(r==0) break; S=(((r^S)>>2)/cc)|r; } }
    if(ncov==ne){ hits++; int md=99; for(int i=0;i<n;i++){int d=__builtin_popcount(adj[i]); if(d<md)md=d;}
      if(md>=2) hitsd2++;
      printf("tau=%ld/%ld mindeg=%d %s",tn,td,md,line); fflush(stdout);} }
  fprintf(stderr,"graphs=%ld tau<=T=%ld minimal=%ld minimal_mindeg>=2=%ld\n",cnt,low,hits,hitsd2); return 0;}
