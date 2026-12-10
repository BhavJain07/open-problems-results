// Simulated annealing for maximin LHD (k columns incl. run column 0 fixed = identity).
// Objective: lexicographic (min dist, -count at min dist), via phi = sum over pairs of
// W^(-(d - dmin_target))... simpler: energy = sum_{pairs} max(0, T - d)^2 with target T;
// we search for designs with all pairwise d >= T.  Usage: sa n k T metric(0=l2,1=l1,2=linf) seed iters
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
static int n,k,T,met; static int X[8][64];
static unsigned long long rs; static inline unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int dist(int i,int j){int s=0,m=0;for(int c=0;c<k;c++){int d=abs(X[c][i]-X[c][j]); if(met==0)s+=d*d; else if(met==1)s+=d; else if(d>m)m=d;} return met==2?m:s;}
static int pen(int d){return d>=T?0:(T-d)*(T-d)+ (T-d)*4;}
static long rowE(int i){long e=0;for(int j=0;j<n;j++)if(j!=i)e+=pen(dist(i,j));return e;}
int main(int argc,char**argv){n=atoi(argv[1]);k=atoi(argv[2]);T=atoi(argv[3]);met=atoi(argv[4]);rs=atoll(argv[5])*2654435761ULL+12345;long iters=atol(argv[6]);
 for(int c=0;c<k;c++){for(int i=0;i<n;i++)X[c][i]=i; if(c)for(int i=n-1;i>0;i--){int j=rnd()%(i+1);int t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;}}
 long E=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E+=pen(dist(i,j));
 double temp=atof(argv[7]);double t0=temp; long best=E;
 for(long it=0;it<iters && E>0;it++){
   int c=1+rnd()%(k-1), i=rnd()%n, j=rnd()%n;
   if(rnd()%10<8){ for(int tries=0;tries<4*n;tries++){ i=rnd()%n; if(rowE(i)>0)break; } }
   if(i==j)continue;
   long before=rowE(i)+rowE(j)-pen(dist(i,j));
   int t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;
   long after=rowE(i)+rowE(j)-pen(dist(i,j));
   long dE=after-before;
   if(dE<=0 || (double)(rnd()%1000000)/1e6 < exp(-dE/temp)){E+=dE; if(E<best)best=E;}
   else {t=X[c][i];X[c][i]=X[c][j];X[c][j]=t;}
   if(it%1000==0){temp*=0.999; if(temp<0.3)temp=t0;}
 }
 if(E==0){printf("FOUND n=%d k=%d T=%d metric=%d\n",n,k,T,met);for(int i=0;i<n;i++){for(int c=0;c<k;c++)printf("%d ",X[c][i]);printf("\n");} return 0;}
 printf("FAIL best=%ld\n",best); return 1;}
