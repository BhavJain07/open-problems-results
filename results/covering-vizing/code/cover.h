// exact minimum set cover by branch and bound; universe <= 256 elements
#include <stdint.h>
#include <string.h>
typedef struct { uint64_t w[4]; } bs;
static inline int bs_empty(const bs*a){return !(a->w[0]|a->w[1]|a->w[2]|a->w[3]);}
static inline int bs_test(const bs*a,int i){return (a->w[i>>6]>>(i&63))&1;}
static inline void bs_set(bs*a,int i){a->w[i>>6]|=1ULL<<(i&63);}
static inline int bs_cnt_and(const bs*a,const bs*b){int c=0;for(int k=0;k<4;k++)c+=__builtin_popcountll(a->w[k]&b->w[k]);return c;}
static int CN; static bs CS[256]; static int CBEST; static int CMAXSZ;
static int cv_rec(bs unc,int depth){
  if(bs_empty(&unc)){ if(depth<CBEST)CBEST=depth; return 1;}
  if(depth+1>=CBEST) return 0;
  // lower bound: ceil(|unc| / maxsize)
  int u=0; for(int k=0;k<4;k++) u+=__builtin_popcountll(unc.w[k]);
  int mx=0; for(int s=0;s<CN;s++){int c=bs_cnt_and(&CS[s],&unc); if(c>mx)mx=c;}
  if(depth+(u+mx-1)/mx>=CBEST) return 0;
  // choose uncovered element with fewest covering sets
  int bestE=-1,bestC=1<<30;
  for(int k=0;k<4;k++){uint64_t x=unc.w[k]; while(x){int b=__builtin_ctzll(x); x&=x-1; int e=k*64+b; int c=0; for(int s=0;s<CN;s++) if(bs_test(&CS[s],e)) c++; if(c<bestC){bestC=c;bestE=e;}}}
  for(int s=0;s<CN;s++) if(bs_test(&CS[s],bestE)){
    bs n=unc; for(int k=0;k<4;k++) n.w[k]&=~CS[s].w[k];
    cv_rec(n,depth+1);
  }
  return 0;
}
// sets over universe 0..n-1, sets[i] = ball i; returns min cover size
static int mincover(int n,int nsets,bs*sets,int ub){
  CN=nsets; memcpy(CS,sets,sizeof(bs)*nsets); CBEST=ub+1;
  bs unc; memset(&unc,0,sizeof unc); for(int i=0;i<n;i++) bs_set(&unc,i);
  cv_rec(unc,0); return CBEST;
}
