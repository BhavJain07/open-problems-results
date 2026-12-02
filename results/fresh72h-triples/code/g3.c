// Exhaustive g_3(s,t) = max over |B|=t of sum of top-s values of D_B(a)=|B ∩ (a+B)|, a in F_3^3.
#include <stdio.h>
#include <stdint.h>
#define N 27
static int add[N][N];
static uint32_t T[N][3][512];
int main(){
  for(int x=0;x<N;x++)for(int y=0;y<N;y++){int r=0,m=1,a=x,b=y;for(int k=0;k<3;k++){r+=((a%3+b%3)%3)*m;a/=3;b/=3;m*=3;}add[x][y]=r;}
  // shift_a(B) = {b - a : b in B}; then |B ∩ (a+B)| = popcount(B & (B shifted so bit b+a set for b in B))
  for(int a=0;a<N;a++)for(int c=0;c<3;c++)for(int v=0;v<512;v++){uint32_t o=0;for(int i=0;i<9;i++)if(v>>i&1)o|=1u<<add[c*9+i][a];T[a][c][v]=o;}
  static int best[N+1][N+1]; static uint32_t arg[N+1][N+1];
  for(uint32_t rest=0; rest < (1u<<26); rest++){
    uint32_t B = (rest<<1)|1u; int t=__builtin_popcount(B);
    int cnt[N+1]={0};
    for(int a=0;a<N;a++){uint32_t S=T[a][0][B&511]|T[a][1][(B>>9)&511]|T[a][2][B>>18]; cnt[__builtin_popcount(B&S)]++;}
    int s=0,sum=0;
    for(int v=N;v>=0;v--) for(int k=0;k<cnt[v];k++){ s++; sum+=v; if(sum>best[s][t]){best[s][t]=sum;arg[s][t]=B;} }
  }
  for(int s=1;s<=N;s++)for(int t=1;t<=N;t++) printf("%d %d %d %u\n",s,t,best[s][t],arg[s][t]);
  return 0;
}
