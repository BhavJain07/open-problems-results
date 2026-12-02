// DFS for a properly coloured Hamiltonian path in K_{n,n}, starting in A.
// col[i*n+j] = colour of a_i b_j. out: 2n-1 edges as pairs (i,j).
static int N; static const int *C; static int usedA, usedB; static int path[64][2]; static long nodes;
static int dfs(int side, int v, int lastc, int depth){
  if(depth==2*N-1) return 1;
  if(++nodes > 2000000L) return -1;
  if(side==0){
    for(int j=0;j<N;j++) if(!(usedB>>j&1) && C[v*N+j]!=lastc){
      usedB|=1<<j; path[depth][0]=v; path[depth][1]=j;
      int r=dfs(1,j,C[v*N+j],depth+1); if(r) return r; usedB&=~(1<<j);
    }
  } else {
    for(int i=0;i<N;i++) if(!(usedA>>i&1) && C[i*N+v]!=lastc){
      usedA|=1<<i; path[depth][0]=i; path[depth][1]=v;
      int r=dfs(0,i,C[i*N+v],depth+1); if(r) return r; usedA&=~(1<<i);
    }
  }
  return 0;
}
int find_pchp(int n, const int *col, int *out){
  N=n; C=col; nodes=0;
  for(int a=0;a<n;a++){ usedA=1<<a; usedB=0; int r=dfs(0,a,-1,0);
    if(r==1){ for(int t=0;t<2*n-1;t++){out[2*t]=path[t][0]; out[2*t+1]=path[t][1];} return 1;}
    if(r<0) return -1; }
  return 0;
}
