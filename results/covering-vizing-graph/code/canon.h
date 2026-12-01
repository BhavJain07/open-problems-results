// canonical form for graphs with n<=16 vertices via individualization-refinement
// (no automorphism pruning; fine for the sparse graphs used here)
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
static int CNn; static uint16_t CNadj[16];
static u128 CNbest; static int CNhave;
static void refine(int *col){ // col values 0..n-1; refine to equitable partition, invariantly
  int n=CNn;
  for(;;){
    // signature: (col, sorted neighbour colours) -> encode as array
    int sig[16][17];
    for(int v=0;v<n;v++){ int cnt[16]={0}; for(int u=0;u<n;u++) if(CNadj[v]>>u&1) cnt[col[u]]++;
      sig[v][0]=col[v]; for(int c=0;c<n;c++) sig[v][c+1]=cnt[c]; }
    // sort vertices by signature, assign new colours = rank of distinct signatures
    int ord[16]; for(int i=0;i<n;i++) ord[i]=i;
    for(int i=1;i<n;i++){int x=ord[i],j=i-1; while(j>=0 && memcmp(sig[ord[j]],sig[x],sizeof(int)*(n+1))>0){ord[j+1]=ord[j];j--;} ord[j+1]=x;}
    int nc[16]; int k=0; int changed=0;
    for(int i=0;i<n;i++){ if(i>0 && memcmp(sig[ord[i]],sig[ord[i-1]],sizeof(int)*(n+1))!=0) k=i; nc[ord[i]]=k; }
    // colour = index of first vertex in sorted order having that signature (keeps cell sizes meaningful)
    for(int v=0;v<n;v++) if(nc[v]!=col[v]) changed=1;
    memcpy(col,nc,sizeof(int)*n);
    if(!changed) return;
  }
}
static void cn_rec(int *col){
  int n=CNn; refine(col);
  // find target cell: colour with size>1, smallest size, then smallest colour
  int sz[16]={0}; for(int v=0;v<n;v++) sz[col[v]]++;
  int tc=-1; for(int c=0;c<n;c++) if(sz[c]>1 && (tc<0 || sz[c]<sz[tc])) tc=c;
  if(tc<0){ int pos[16]; for(int v=0;v<n;v++) pos[col[v]]=v; // pos[i]=vertex at position i
    u128 code=0; int b=0; for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){ if(CNadj[pos[i]]>>pos[j]&1) code|=((u128)1)<<b; b++; }
    if(!CNhave || code>CNbest){CNbest=code;CNhave=1;} return; }
  for(int v=0;v<n;v++) if(col[v]==tc){
    // automorphism pruning: if an earlier vertex u of the same cell is a twin of v, the transposition
    // (u v) is an automorphism fixing the current partition, so the branch for v repeats the branch for u
    int skip=0; for(int u=0;u<v;u++) if(col[u]==tc && ((CNadj[u]&~(1u<<v))==(CNadj[v]&~(1u<<u)))){skip=1;break;}
    if(skip) continue;
    int c2[16]; memcpy(c2,col,sizeof(int)*n);
    for(int u=0;u<n;u++) if(col[u]==tc && u!=v) c2[u]=tc+1; // v keeps tc, rest of cell becomes tc+1 (free since cell size>1)
    cn_rec(c2);
  }
}
static u128 canon(int n,const uint16_t*adj){ CNn=n; memcpy(CNadj,adj,sizeof(uint16_t)*n); CNhave=0; int col[16]; memset(col,0,sizeof col); cn_rec(col); return CNbest; }
