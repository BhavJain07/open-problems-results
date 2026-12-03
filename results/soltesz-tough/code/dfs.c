/* dfs.c -- EXHAUSTIVE search, via the sandwich lemma, of all connected graphs H on n vertices
   with tau(H) <= 1/2 and min degree >= DM (optionally 2-connected), and of the minimally tough ones.
   Sandwich lemma: if tau(H)=t and S is a tough set of H with components C_1..C_w, then
   H <= J = K_s v (K_{|C_1|} u ... u K_{|C_w|}), tau(J) = s/w = t, and every graph between H and J has
   toughness t. Deleting the edges of J - H one at a time therefore passes only through graphs with
   toughness t and min degree >= delta(H), and each deleted edge is non-critical when deleted.
   So a search from all such J, deleting non-critical edges while keeping min degree >= DM
   (and 2-connectivity, if asked), visits EVERY such H. States are deduplicated by nauty canonical form.
   Output: every visited state in which all edges are critical (= minimally tau-tough), and counts.
   Usage: dfs n DM [2conn] [log2_hashsize]                                                         */

#include "nauty.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint32_t M;
static int n, DM=2, TWOCONN=0; static M adj[32], full;
static int comps(M alive){ int c=0; while(alive){ M fr=alive&-alive, seen=fr; while(fr){ int v=__builtin_ctz(fr); fr&=fr-1; M nb=adj[v]&alive&~seen; seen|=nb; fr|=nb;} alive&=~seen; c++;} return c;}
static int reach(M alive,int u,int v){ M seen=1u<<u, fr=seen; while(fr){ int x=__builtin_ctz(fr); fr&=fr-1; M nb=adj[x]&alive&~seen;
    if(x==u) nb&=~(1u<<v); if(x==v) nb&=~(1u<<u); if(nb>>v&1) return 1; seen|=nb; fr|=nb;} return 0;}
typedef struct { uint64_t a,b; } K;
static K *tab; static uint64_t tmask; static long nstates=0;
static uint64_t hk(K k){ uint64_t h=k.a*0x9E3779B97F4A7C15ULL ^ (k.b+0x632BE59BD9B4E019ULL)*0xC2B2AE3D27D4EB4FULL; return h^(h>>29); }
static int insert(K k){ uint64_t i=hk(k)&tmask; for(;;){ if(tab[i].a==0&&tab[i].b==0){tab[i]=k; nstates++; if((uint64_t)nstates*10>(tmask+1)*7){fprintf(stderr,"hash table too full\n");exit(2);} return 1;}
    if(tab[i].a==k.a&&tab[i].b==k.b) return 0; i=(i+1)&tmask; } }
/* canonical key; bit 127 set so key never zero */
static K canon(void){ graph g[32], cg[32]; int lab[32],ptn[32],orb[32]; static DEFAULTOPTIONS_GRAPH(opt); statsblk st;
  opt.getcanon=TRUE; int m=SETWORDSNEEDED(n); EMPTYGRAPH(g,m,n);
  for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]>>j&1) ADDONEEDGE(g,i,j,m);
  densenauty(g,lab,ptn,orb,&opt,&st,m,n,cg);
  K k={0,1ULL<<63}; int bb=0; for(int j=1;j<n;j++) for(int i=0;i<j;i++){ if(ISELEMENT(GRAPHROW(cg,i,m),j)){ if(bb<64) k.a|=1ULL<<bb; else k.b|=1ULL<<(bb-64);} bb++; }
  return k; }
static void fromkey(K k){ memset(adj,0,sizeof adj); int bit=0; for(int j=1;j<n;j++) for(int i=0;i<j;i++){ int x= bit<64 ? (k.a>>bit)&1 : (k.b>>(bit-64))&1; if(x){adj[i]|=1u<<j;adj[j]|=1u<<i;} bit++; } }
static int ne, eu[256], ev[256]; static char cov[256];
static int mindeg(void){ int md=99; for(int i=0;i<n;i++){int d=__builtin_popcount(adj[i]); if(d<md)md=d;} return md; }
static int twoconn(void){ if(comps(full)!=1) return 0; for(int v=0;v<n;v++) if(comps(full&~(1u<<v))!=1) return 0; return 1; }
/* toughness restricted to |S|<=n/3 (exact whenever tau<=1/2); returns 0 if none */
static int tau(long *tn,long *td){ long bn=-1,bd=1; for(int s=1;s<=n/3;s++){ M S=(1u<<s)-1; while(S<=full){ int c=comps(full&~S);
      if(c>=2&&(bn<0||(long)s*bd<bn*(long)c)){bn=s;bd=c;} M cc=S&-S,r=S+cc; S=(((r^S)>>2)/cc)|r; } } if(bn<0) return 0; *tn=bn;*td=bd; return 1; }
static int mark(long tn,long td){ ne=0; for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(adj[i]>>j&1){eu[ne]=i;ev[ne]=j;ne++;}
  memset(cov,0,ne); int nc=0;
  for(int s=0;s<=n/3&&nc<ne;s++){ M S=(s==0)?0:((1u<<s)-1);
    while(S<=full&&nc<ne){ int c=comps(full&~S);
      if(s==0? 1 : (long)(c+1)*tn > (long)s*td){ for(int i=0;i<ne;i++) if(!cov[i]&&!(S>>eu[i]&1)&&!(S>>ev[i]&1)&&!reach(full&~S,eu[i],ev[i])){cov[i]=1;nc++;} }
      if(s==0) break; M cc=S&-S,r=S+cc; S=(((r^S)>>2)/cc)|r; } }
  return nc; }
static K *stk; static long sp=0, scap;
static void push(K k){ if(sp==scap){ scap*=2; stk=realloc(stk,scap*sizeof(K)); } stk[sp++]=k; }
static void g6(FILE*f){ char out[64]; int pos=1,acc=0,bits=0; out[0]=n+63; for(int j=1;j<n;j++)for(int i=0;i<j;i++){acc=(acc<<1)|((adj[i]>>j)&1); if(++bits==6){out[pos++]=acc+63;acc=0;bits=0;}}
  if(bits){acc<<=(6-bits);out[pos++]=acc+63;} out[pos]=0; fprintf(f,"%s\n",out); }
static long starts=0; static int S_, W_, part[32];
static void buildJ(void){ memset(adj,0,sizeof adj); int lab[32],p=S_; for(int i=0;i<W_;i++){ for(int a=0;a<part[i];a++) lab[p+a]=i; p+=part[i]; }
  for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(i<S_||j<S_||lab[i]==lab[j]){adj[i]|=1u<<j;adj[j]|=1u<<i;}
  if(mindeg()>=DM && (!TWOCONN||twoconn())){ K k=canon(); if(insert(k)){push(k);starts++;} } }
static void parts(int idx,int rem,int maxp){ /* fill part[idx..W_-1], nonincreasing, each <=maxp, sum rem, each>=1 */
  if(idx==W_){ if(rem==0) buildJ(); return; }
  int left=W_-idx; for(int v=(rem-(left-1)<maxp?rem-(left-1):maxp); v>=1; v--){ if(v*left<rem) break; part[idx]=v; parts(idx+1,rem-v,v); } }
int main(int argc,char**argv){ n=atoi(argv[1]); DM=atoi(argv[2]); if(argc>3) TWOCONN=atoi(argv[3]); int lg=argc>4?atoi(argv[4]):24;
  full=(1u<<n)-1; tmask=(1ULL<<lg)-1; tab=calloc(tmask+1,sizeof(K)); scap=1<<20; stk=malloc(scap*sizeof(K));
  for(S_=1;3*S_<=n;S_++) for(W_=2*S_; S_+W_<=n; W_++) parts(0,n-S_,n-S_);
  fprintf(stderr,"start graphs J: %ld\n",starts);
  long minimal=0, minimald2=0, bad=0; long cnt_t[64][64]; memset(cnt_t,0,sizeof cnt_t);
  while(sp>0){ K k=stk[--sp]; fromkey(k); long tn,td;
    if(!tau(&tn,&td)){ bad++; continue; }
    cnt_t[tn][td]++;
    int nc=mark(tn,td);
    if(nc==ne){ minimal++; int md=mindeg(); if(md>=2) minimald2++; printf("MINIMAL tau=%ld/%ld mindeg=%d ",tn,td,md); g6(stdout); fflush(stdout); continue; }
    int E=ne; int lu[256],lv[256]; char lc[256]; for(int i=0;i<E;i++){lu[i]=eu[i];lv[i]=ev[i];lc[i]=cov[i];}
    for(int i=0;i<E;i++) if(!lc[i]){ int u=lu[i],v=lv[i];
      if(__builtin_popcount(adj[u])-1<DM || __builtin_popcount(adj[v])-1<DM) continue;
      adj[u]^=1u<<v; adj[v]^=1u<<u;
      if(!TWOCONN||twoconn()){ K k2=canon(); if(insert(k2)) push(k2); }
      adj[u]^=1u<<v; adj[v]^=1u<<u; } }
  fprintf(stderr,"n=%d DM=%d twoconn=%d states=%ld minimal=%ld minimal_mindeg>=2=%ld bad=%ld\n",n,DM,TWOCONN,nstates,minimal,minimald2,bad);
  fprintf(stderr,"states by tau:"); for(int a=1;a<64;a++) for(int b=1;b<64;b++) if(cnt_t[a][b]) fprintf(stderr," %d/%d:%ld",a,b,cnt_t[a][b]); fprintf(stderr,"\n");
  return 0; }
