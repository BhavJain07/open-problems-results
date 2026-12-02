// Local search for B in F_3^n (n=4, N=81): maximise top-s sum of D_B(a)=|B∩(a+B)|.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define NN 81
static int n=4, N=81, add_[NN][NN], neg_[NN];
static int D[NN]; static unsigned char inB[NN];
static double rnd(){return rand()/(RAND_MAX+1.0);}
static int topsum(int s){ int cnt[NN+1]={0}; for(int a=0;a<N;a++)cnt[D[a]]++; int k=0,sum=0; for(int v=N;v>=0&&k<s;v--){int take=cnt[v]; if(take>s-k)take=s-k; k+=take; sum+=take*v;} return sum; }
// toggling element x in B changes D[a] for all a: D[a] = #{b in B: b+a in B}
static void toggle(int x){ // update D
  int sgn = inB[x]? -1: 1;
  if(sgn<0){ inB[x]=0; }
  // pairs (b, b+a) with b=x: a = y - x for y in B ; with b+a = x: a = x - b for b in B
  for(int y=0;y<N;y++) if(inB[y]){ D[add_[y][neg_[x]]]+=sgn; D[add_[x][neg_[y]]]+=sgn; }
  D[0]+=sgn; // pair (x,x)
  if(sgn>0) inB[x]=1;
}
int main(int argc,char**argv){
  int s=atoi(argv[1]), t=atoi(argv[2]); long iters=atol(argv[3]); int restarts=atoi(argv[4]); srand(atoi(argv[5]));
  for(int x=0;x<N;x++){int r=0,m=1,a=x;for(int k=0;k<n;k++){r+=((3-a%3)%3)*m;a/=3;m*=3;}neg_[x]=r;}
  for(int x=0;x<N;x++)for(int y=0;y<N;y++){int r=0,m=1,a=x,b=y;for(int k=0;k<n;k++){r+=((a%3+b%3)%3)*m;a/=3;b/=3;m*=3;}add_[x][y]=r;}
  int bestall=-1; unsigned char bestB[NN];
  for(int rs=0;rs<restarts;rs++){
    for(int a=0;a<N;a++){D[a]=0;inB[a]=0;}
    int el[NN]; for(int i=0;i<N;i++)el[i]=i; for(int i=N-1;i>0;i--){int j=rand()%(i+1);int tt=el[i];el[i]=el[j];el[j]=tt;}
    for(int i=0;i<t;i++) toggle(el[i]);
    int cur=topsum(s); double T0=2.0;
    for(long it=0;it<iters;it++){
      double T=T0*(1-(double)it/iters)+0.01;
      int x,y; do{x=rand()%N;}while(!inB[x]); do{y=rand()%N;}while(inB[y]);
      toggle(x); toggle(y); int nw=topsum(s);
      if(nw>=cur || rnd()<exp((nw-cur)/T)){ cur=nw; if(cur>bestall){bestall=cur; for(int a=0;a<N;a++)bestB[a]=inB[a];} }
      else { toggle(y); toggle(x); }
    }
  }
  printf("%d %d %d B=",s,t,bestall); for(int a=0;a<N;a++) if(bestB[a]) printf("%d,",a); printf("\n");
  return 0;
}
