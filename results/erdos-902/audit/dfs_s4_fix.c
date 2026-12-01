/* Independent audit search (written without reading src/).
   DFS over orientations of inverse pairs with sound pruning:
   Poss[x] = set of y that could still dominate x (y->x iff y^{-1}x in D) under some completion.
   Prune when some 4-set {e,a,b,c} has empty Poss[e]&Poss[a]&Poss[b]&Poss[c].
   At a full assignment Poss is exact, so surviving leaves are exactly S_4 Cayley tournaments
   (by left-translation every 4-set is a translate of one containing e). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
static int n, M[128][128], inv[128], E, m, rep[64];
static u128 Poss[128];
static long long nodes=0, found=0;
static int st[128]; /* 1 in D, 0 out, -1 unknown */
static int elems[128], ne;
static int K, FIX=0; /* set size: check k-sets containing e, k=K */
static int ok(void){
  u128 pe=Poss[E];
  if(!pe) return 0;
  if(K==1) return 1;
  for(int i=0;i<ne;i++){ u128 pa=pe&Poss[elems[i]]; if(!pa) return 0;
    if(K==2) continue;
    for(int j=i+1;j<ne;j++){ u128 pb=pa&Poss[elems[j]]; if(!pb) return 0;
      if(K==3) continue;
      for(int k=j+1;k<ne;k++) if(!(pb&Poss[elems[k]])) return 0; } }
  return 1;
}
/* mark h as OUT of D: for all x, y = x*h^{-1} cannot dominate x */
static void markout(int h, u128 *save){
  int hi=inv[h];
  for(int x=0;x<n;x++){ save[x]=Poss[x]; Poss[x]&=~(((u128)1)<<M[x][hi]); }
}
static void restore(u128 *save){ memcpy(Poss,save,sizeof(u128)*n); }
static void dfs(int d){
  nodes++;
  if(!ok()) return;
  if(d==m){ found++; printf("FOUND D=");
    for(int g=0;g<n;g++) if(st[g]==1) printf("%d,",g); printf("\n"); fflush(stdout); return; }
  u128 save[128];
  int g=rep[d], gi=inv[g];
  for(int c=0;c<((d==0&&FIX)?1:2);c++){
    int in = c==0? g: gi, out = c==0? gi: g;
    st[in]=1; st[out]=0;
    markout(out,save);
    dfs(d+1);
    restore(save);
    st[in]=-1; st[out]=-1;
  }
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); K=argc>2?atoi(argv[2]):4; FIX=argc>3?atoi(argv[3]):0;
  if(fscanf(f,"%d",&n)!=1) return 1;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(fscanf(f,"%d",&M[i][j])!=1) return 1;
  E=-1; for(int i=0;i<n;i++){int ok1=1; for(int j=0;j<n;j++) if(M[i][j]!=j||M[j][i]!=j) ok1=0; if(ok1) E=i;}
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(M[i][j]==E) inv[i]=j;
  for(int i=0;i<n;i++) if(i!=E && inv[i]==i){ printf("involution\n"); return 1; }
  m=0; for(int i=0;i<n;i++) if(i!=E && i<inv[i]) rep[m++]=i;
  /* optional variable order: reverse */
  ne=0; for(int i=0;i<n;i++) if(i!=E) elems[ne++]=i;
  for(int x=0;x<n;x++){ Poss[x]=0; for(int y=0;y<n;y++) if(y!=x) Poss[x]|=((u128)1)<<y; }
  for(int i=0;i<n;i++) st[i]=-1; st[E]=0;
  dfs(0);
  printf("DONE n=%d m=%d K=%d nodes=%lld found=%lld\n",n,m,K,nodes,found);
  return 0;
}
