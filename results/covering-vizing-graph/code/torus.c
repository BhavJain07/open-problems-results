// gamma_r(C_m x C_n) <= K ? via DFS with first centre fixed at (0,0) (vertex-transitive)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXV 1024
#define W (MAXV/64)
typedef struct{uint64_t w[W];}bs;
int m,n,r,V,K; bs ball[MAXV]; int cent[16];
int cyc(int a,int b,int M){int d=abs(a-b)%M; return d<M-d?d:M-d;}
int bsz;
int rec(bs *unc,int depth){
  int u=0,first=-1; for(int k=0;k<W;k++){u+=__builtin_popcountll(unc->w[k]); if(first<0&&unc->w[k]) first=k*64+__builtin_ctzll(unc->w[k]);}
  if(u==0) return 1;
  if(depth>=K) return 0;
  if(u> (K-depth)*bsz) return 0;
  // pick uncovered element: first
  for(int c=0;c<V;c++) if((ball[c].w[first>>6]>>(first&63))&1){
    bs nu; for(int k=0;k<W;k++) nu.w[k]=unc->w[k]&~ball[c].w[k];
    cent[depth]=c; if(rec(&nu,depth+1)) return 1;
  }
  return 0;
}
int main(int argc,char**argv){
  m=atoi(argv[1]);n=atoi(argv[2]);r=atoi(argv[3]);K=atoi(argv[4]); V=m*n;
  for(int c=0;c<V;c++){memset(&ball[c],0,sizeof(bs)); for(int p=0;p<V;p++) if(cyc(c/n,p/n,m)+cyc(c%n,p%n,n)<=r) ball[c].w[p>>6]|=1ULL<<(p&63);}
  bsz=0; for(int k=0;k<W;k++) bsz+=__builtin_popcountll(ball[0].w[k]);
  bs unc; memset(&unc,0,sizeof unc); for(int p=0;p<V;p++) unc.w[p>>6]|=1ULL<<(p&63);
  for(int k=0;k<W;k++) unc.w[k]&=~ball[0].w[k]; cent[0]=0;
  int ok=rec(&unc,1);
  printf("C%d x C%d r=%d: cover with %d balls? %s",m,n,r,K,ok?"YES":"NO");
  if(ok){for(int i=0;i<K;i++) printf(" (%d,%d)",cent[i]/n,cent[i]%n);} printf("\n");
}
