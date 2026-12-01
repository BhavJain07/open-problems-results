// local search for counterexamples to cov(XxY,d1,r) >= cov(X,r)cov(Y,r)
// integer metrics; objective = min #uncovered points of XxY using K-1 balls, K=cov(X)cov(Y)
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "cover.h"
#define MX 8
typedef struct { int n; int d[MX][MX]; } met;
static unsigned long long rs;
static unsigned rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static int is_metric(met*M){int n=M->n; for(int i=0;i<n;i++)for(int j=0;j<n;j++){ if(i!=j&&M->d[i][j]<=0) return 0; for(int k=0;k<n;k++) if(M->d[i][j]>M->d[i][k]+M->d[k][j]) return 0;} return 1;}
static void closure(met*M){int n=M->n; for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(M->d[i][k]+M->d[k][j]<M->d[i][j]) M->d[i][j]=M->d[i][k]+M->d[k][j];}
static int covn(met*M,int r){ bs s[MX]; memset(s,0,sizeof s); for(int c=0;c<M->n;c++)for(int p=0;p<M->n;p++) if(M->d[c][p]<=r) bs_set(&s[c],p); return mincover(M->n,M->n,s,M->n); }
// max coverage
static int NB; static bs B[256]; static int UN, BESTCOV, KK; static int sz[256];
static void mc(int start,int left,bs cov,int ccount){
  if(ccount>BESTCOV) BESTCOV=ccount;
  if(left==0||BESTCOV==UN) return;
  for(int s=start;s<NB;s++){
    // bound
    bs n=cov; for(int k=0;k<4;k++) n.w[k]|=B[s].w[k];
    int c=0; for(int k=0;k<4;k++) c+=__builtin_popcountll(n.w[k]);
    if(c==ccount) continue;
    if(c+(left-1)*sz[0] <= BESTCOV) continue; // sz[0] = max ball size
    mc(s+1,left-1,n,c);
    if(BESTCOV==UN) return;
  }
}
static int prodballs(met*X,met*Y,int r){
  int m=X->n,n=Y->n; NB=m*n; UN=m*n; memset(B,0,sizeof(bs)*NB);
  int mx=0;
  for(int c=0;c<NB;c++){ int s=0; for(int p=0;p<NB;p++) if(X->d[c/n][p/n]+Y->d[c%n][p%n]<=r){bs_set(&B[c],p);s++;} if(s>mx)mx=s;}
  sz[0]=mx; return mx;
}
static int score(met*X,met*Y,int r,int*cx,int*cy){
  *cx=covn(X,r); *cy=covn(Y,r);
  if(*cx<2||*cy<2) return 1000;
  int K=(*cx)*(*cy);
  prodballs(X,Y,r);
  bs z; memset(&z,0,sizeof z); BESTCOV=0; mc(0,K-1,z,0);
  return UN-BESTCOV;
}
static void randmet(met*M,int n,int D){ M->n=n; for(int i=0;i<n;i++){M->d[i][i]=0; for(int j=i+1;j<n;j++) M->d[i][j]=M->d[j][i]=1+rnd()%D;} closure(M);}
static int mutate(met*M,int D){ int n=M->n; for(int t=0;t<50;t++){ int i=rnd()%n,j=rnd()%n; if(i==j) continue; int v=M->d[i][j]+((rnd()&1)?1:-1)*(1+rnd()%2); if(v<1||v>D) continue; int o=M->d[i][j]; M->d[i][j]=M->d[j][i]=v; if(is_metric(M)) return 1; M->d[i][j]=M->d[j][i]=o;} return 0; }
int main(int argc,char**argv){
  rs=atoll(argv[1])*2654435761ULL+1; int secs=atoi(argv[2]);
  time_t t0=time(0); long it=0; int best=1000;
  while(time(0)-t0<secs){
    int m=4+rnd()%3, n=4+rnd()%3; int r=2+rnd()%5; int D=2*r+rnd()%3;
    met X,Y; randmet(&X,m,D); randmet(&Y,n,D);
    int cx,cy; int s=score(&X,&Y,r,&cx,&cy); if(s>=1000) continue;
    for(int step=0;step<400;step++){
      met X2=X,Y2=Y; if(rnd()&1) mutate(&X2,D); else mutate(&Y2,D);
      int a,b; int s2=score(&X2,&Y2,r,&a,&b);
      if(s2<=s){X=X2;Y=Y2;s=s2;cx=a;cy=b;}
      it++;
      if(s==0){ printf("FOUND r=%d cx=%d cy=%d\nX:",r,cx,cy); for(int i=0;i<X.n;i++){for(int j=0;j<X.n;j++)printf(" %d",X.d[i][j]);printf(" ;");} printf("\nY:"); for(int i=0;i<Y.n;i++){for(int j=0;j<Y.n;j++)printf(" %d",Y.d[i][j]);printf(" ;");} printf("\n"); fflush(stdout); break; }
    }
    if(s<best){best=s; printf("best=%d (m=%d n=%d r=%d cx=%d cy=%d) it=%ld\n",s,m,n,r,cx,cy,it); fflush(stdout);}
  }
  printf("end it=%ld best=%d\n",it,best);
}
