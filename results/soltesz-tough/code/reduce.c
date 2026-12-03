/* reduce.c -- randomized "edge-deletion descent" search for leafless minimally t-tough graphs, t<=1/2.
   Fact: if tau(G)=t and S is a tough set with components C_1..C_w, then G is a spanning subgraph of
   J = K_s v (K_{c1} u ... u K_{cw}) and every graph between G and J has toughness exactly t.
   Hence every minimally t-tough graph is reached from some J by repeatedly deleting non-critical edges
   (critical: tau(G-e)<t). Leafless targets are reached through leafless intermediates.
   We start from J (random partition), delete random non-critical edges whose endpoints both have degree>=3,
   and report any leafless graph in which every edge is critical.
   Usage: reduce n s w trials seed                                                                      */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint32_t M; static int DM=3;
static int n; static M adj[32], full; static long tn,td;
static int comps(M alive){ int c=0; while(alive){ M fr=alive&-alive, seen=fr; while(fr){ int v=__builtin_ctz(fr); fr&=fr-1; M nb=adj[v]&alive&~seen; seen|=nb; fr|=nb;} alive&=~seen; c++;} return c;}
static int reach(M alive,int u,int v){ M seen=1u<<u, fr=seen; while(fr){ int x=__builtin_ctz(fr); fr&=fr-1; M nb=adj[x]&alive&~seen;
    if(x==u) nb&=~(1u<<v); if(x==v) nb&=~(1u<<u); if(nb>>v&1) return 1; seen|=nb; fr|=nb;} return 0;}
static uint64_t rs; static uint64_t rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static int ne, eu[512], ev[512]; static char cov[512];
static void edges(void){ ne=0; for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]>>j&1){eu[ne]=i;ev[ne]=j;ne++;} }
/* mark critical edges; also return actual min ratio check (sanity) */
static int mark(long *mn,long *md){ memset(cov,0,ne); int nc=0; long bn=-1,bd=1;
  for(int s=0;s<=n/3;s++){ M S=(s==0)?0:((1u<<s)-1);
    for(;;){ int c=comps(full&~S);
      if(s>0 && c>=2 && (bn<0 || (long)s*bd<bn*(long)c)){bn=s;bd=c;}
      if(s==0 ? c==1 : (long)(c+1)*tn > (long)s*td){ for(int i=0;i<ne;i++) if(!cov[i] && !(S>>eu[i]&1) && !(S>>ev[i]&1) && !reach(full&~S,eu[i],ev[i])){cov[i]=1;nc++;} }
      if(s==0) break; M cc=S&-S, r=S+cc; if(r==0||r>full) break; S=(((r^S)>>2)/cc)|r; if(S>full) break; } }
  *mn=bn;*md=bd; return nc; }
static void g6(void){ char out[200]; int k=0,pos=1; out[0]=n+63; int bits=0,acc=0;
  for(int j=1;j<n;j++)for(int i=0;i<j;i++){ acc=(acc<<1)|((adj[i]>>j)&1); bits++; if(bits==6){out[pos++]=acc+63;acc=0;bits=0;} k++;}
  if(bits){acc<<=(6-bits); out[pos++]=acc+63;} out[pos]=0; printf("%s\n",out); }
int main(int argc,char**argv){ n=atoi(argv[1]); int s=atoi(argv[2]), w=atoi(argv[3]); long trials=atol(argv[4]); rs=atoll(argv[5])*2654435761ULL+12345; if(argc>6) DM=atoi(argv[6]);
  full=(n==32)?~0u:((1u<<n)-1); tn=s; td=w;
  if(s==1 && 2*w>n-s){ fprintf(stderr,"n=%d t=%d/%d skipped: s=1 needs all components of size>=2\n",n,s,w); return 0; } long found=0, hist[600]={0};
  for(long tr=0;tr<trials;tr++){
    /* random composition of n-s into w positive parts */
    int c[32]; for(int i=0;i<w;i++) c[i]=1; for(int r=n-s-w;r>0;r--) c[rnd()%w]++;
    memset(adj,0,sizeof adj); int lab[32]; int p=s; for(int i=0;i<w;i++){ for(int a=0;a<c[i];a++) lab[p+a]=i; p+=c[i]; }
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){ if(i<s||j<s||lab[i]==lab[j]){adj[i]|=1u<<j;adj[j]|=1u<<i;} }
    int ok=1; for(int i=s;i<n;i++) if(__builtin_popcount(adj[i])<2) ok=0; if(!ok){tr--; continue;}
    for(;;){ edges(); long mn,md; int nc=mark(&mn,&md);
      if(mn*td!=tn*md){ fprintf(stderr,"BUG tau changed %ld/%ld\n",mn,md); return 1; }
      int cand[512],nca=0; for(int i=0;i<ne;i++) if(!cov[i] && __builtin_popcount(adj[eu[i]])>=DM && __builtin_popcount(adj[ev[i]])>=DM) cand[nca++]=i;
      if(nc==ne){ found++; {int md=99;for(int i=0;i<n;i++){int d=__builtin_popcount(adj[i]);if(d<md)md=d;} printf("FOUND t=%d/%d mindeg=%d ",s,w,md);}; g6(); fflush(stdout); break; }
      if(nca==0){ hist[ne-nc<599?ne-nc:599]++; break; }
      int e=cand[rnd()%nca]; adj[eu[e]]^=1u<<ev[e]; adj[ev[e]]^=1u<<eu[e]; } }
  fprintf(stderr,"n=%d t=%d/%d trials=%ld found=%ld; dead-ends by #noncritical edges left:",n,s,w,trials,found);
  for(int i=0;i<600;i++) if(hist[i]) fprintf(stderr," %d:%ld",i,hist[i]); fprintf(stderr,"\n"); return 0; }
