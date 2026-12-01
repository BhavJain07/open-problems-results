// exact "cover with <= K sets?" solver with root reductions; universe <= 1024
// reductions: drop sets contained in another set; drop elements whose covering-set family contains
// another element's family (covering the latter forces covering the former). Bounds: greedy packings
// of elements pairwise not covered by a common set, in several orders.
#include <stdint.h>
#include <string.h>
#define SW 16
typedef struct{uint64_t w[SW];} sbs;
static inline int sb_t(const sbs*a,int i){return a->w[i>>6]>>(i&63)&1;}
static inline void sb_s(sbs*a,int i){a->w[i>>6]|=1ULL<<(i&63);}
static inline int sb_sub(const sbs*a,const sbs*b){for(int k=0;k<SW;k++) if(a->w[k]&~b->w[k]) return 0; return 1;}
static inline int sb_cnt(const sbs*a){int c=0;for(int k=0;k<SW;k++)c+=__builtin_popcountll(a->w[k]);return c;}
static int XN, XE; static sbs XS[1024]; static sbs XCOV[1024]; // XCOV[e]=sets containing e
static sbs XCONF[1024]; static int XK, XSOL[64]; static long XNODES, XLIMIT; static int XABORT;
static int xord[3][1024];
static int x_rec(sbs*unc,int depth){
  int u=sb_cnt(unc); if(!u) return 1; if(depth>=XK) return 0;
  if(XLIMIT && ++XNODES>XLIMIT){XABORT=1;return 0;} if(XABORT) return 0;
  for(int o=0;o<3;o++){ sbs av=*unc; int cnt=0; for(int i=0;i<XE;i++){int e=xord[o][i]; if(!sb_t(&av,e)) continue; cnt++; if(depth+cnt>XK) return 0; for(int k=0;k<SW;k++) av.w[k]&=~XCONF[e].w[k];} }
  int be=-1,bc=1<<30;
  for(int k=0;k<SW;k++){uint64_t x=unc->w[k]; while(x){int e=k*64+__builtin_ctzll(x); x&=x-1; int c=sb_cnt(&XCOV[e]); if(c<bc){bc=c;be=e;}}}
  for(int k=0;k<SW;k++){uint64_t x=XCOV[be].w[k]; while(x){int s=k*64+__builtin_ctzll(x); x&=x-1;
    sbs nu; for(int j=0;j<SW;j++) nu.w[j]=unc->w[j]&~XS[s].w[j]; XSOL[depth]=s; if(x_rec(&nu,depth+1)) return 1; }}
  return 0;
}
// sets[0..ns-1] over universe 0..ne-1. returns 1 if coverable with <=K sets (solution in XSOL, original set ids)
static int x_solve(int ns,int ne,const sbs*sets,int K){
  static int alive[1024], ealive[1024], map[1024];
  for(int s=0;s<ns;s++) alive[s]=1; for(int e=0;e<ne;e++) ealive[e]=1;
  int changed=1;
  while(changed){ changed=0;
    // restrict sets to alive elements
    static sbs R[1024]; sbs EM; memset(&EM,0,sizeof EM); for(int e=0;e<ne;e++) if(ealive[e]) sb_s(&EM,e);
    for(int s=0;s<ns;s++) if(alive[s]) for(int k=0;k<SW;k++) R[s].w[k]=sets[s].w[k]&EM.w[k];
    for(int a=0;a<ns;a++) if(alive[a]) for(int b=0;b<ns;b++) if(b!=a && alive[b] && sb_sub(&R[a],&R[b])){ if(sb_sub(&R[b],&R[a]) && b>a) continue; alive[a]=0; changed=1; break; }
    static sbs C[1024]; for(int e=0;e<ne;e++){ memset(&C[e],0,sizeof(sbs)); if(ealive[e]) for(int s=0;s<ns;s++) if(alive[s] && sb_t(&sets[s],e)) sb_s(&C[e],s); }
    for(int e=0;e<ne;e++) if(ealive[e]) for(int f=0;f<ne;f++) if(f!=e && ealive[f] && sb_sub(&C[f],&C[e])){ if(sb_sub(&C[e],&C[f]) && f>e) continue; ealive[e]=0; changed=1; break; }
  }
  XN=0; for(int s=0;s<ns;s++) if(alive[s]){ map[XN]=s; memset(&XS[XN],0,sizeof(sbs)); XN++; }
  XE=0; static int emap[1024]; for(int e=0;e<ne;e++) if(ealive[e]) emap[e]=XE++;
  for(int i=0;i<XN;i++) for(int e=0;e<ne;e++) if(ealive[e] && sb_t(&sets[map[i]],e)) sb_s(&XS[i],emap[e]);
  for(int e=0;e<XE;e++){ memset(&XCOV[e],0,sizeof(sbs)); memset(&XCONF[e],0,sizeof(sbs)); }
  for(int i=0;i<XN;i++) for(int e=0;e<XE;e++) if(sb_t(&XS[i],e)){ sb_s(&XCOV[e],i); for(int k=0;k<SW;k++) XCONF[e].w[k]|=XS[i].w[k]; }
  // orders: by fewest covering sets, natural, reversed
  for(int i=0;i<XE;i++){xord[0][i]=i; xord[1][i]=i; xord[2][i]=XE-1-i;}
  for(int i=1;i<XE;i++){int x=xord[0][i],j=i-1,cx=sb_cnt(&XCOV[x]); while(j>=0 && sb_cnt(&XCOV[xord[0][j]])>cx){xord[0][j+1]=xord[0][j];j--;} xord[0][j+1]=x;}
  sbs unc; memset(&unc,0,sizeof unc); for(int e=0;e<XE;e++) sb_s(&unc,e);
  XK=K; XNODES=0; XABORT=0; int ok=x_rec(&unc,0);
  if(ok) for(int i=0;i<K;i++) XSOL[i]=map[XSOL[i]];
  return ok;
}
