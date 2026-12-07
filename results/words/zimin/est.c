// Knuth estimator of number of normalized Z3-avoiders per length, k letters
#include <stdio.h>
#include <stdlib.h>
#define MAXN 1024
static int k; static char w[MAXN]; static int n;
static long long cnt[MAXN]; static int best=0;
static int pi_[MAXN], mg[MAXN], sb[MAXN];
// check whether some suffix of w[0..n) is a Z3 instance (only suffixes; prefixes already checked)
static int bad(void){
  // r = reverse(w); prefixes of r = reversed suffixes of w. r[t] = w[n-1-t]
  pi_[0]=0; pi_[1]=0; sb[1]=0; mg[0]=-1; mg[1]=-1;
  int q=0;
  for(int L=2; L<=n; L++){
    char c=w[n-L]; // r[L-1]
    while(q>0 && w[n-1-q]!=c) q=pi_[q];
    if(w[n-1-q]==c) q++;
    pi_[L]=q;
    // shortest nonzero border
    int p=q; sb[L]= p==0?0:(sb[p]>0?sb[p]:p);
    int good = sb[L]>0 && L>=2*sb[L]+1;
    int m = (p>0)?mg[p]:-1;
    if(m>0 && 2*m+1<=L) return 1;
    mg[L] = (p>0 && mg[p]>0) ? mg[p] : (good?L:-1);
  }
  return 0;
}
int main(int argc,char**argv){
  k=atoi(argv[1]); int T=atoi(argv[2]); srand(12345);
  static double est[MAXN]; 
  for(int t=0;t<T;t++){
    n=0; int maxl=-1; double prod=1;
    while(1){
      est[n]+=prod;
      int ml=maxl+2; if(ml>k) ml=k; int ok[3],no=0;
      for(int c=0;c<ml;c++){ w[n++]=c; if(!bad()) ok[no++]=c; n--; }
      if(!no) break;
      int c=ok[rand()%no]; prod*=no; w[n++]=c; if(c>maxl) maxl=c;
    }
  }
  double tot=0;
  for(int i=0;i<MAXN;i++){ if(est[i]>0){ tot+=est[i]/T; if(i%10==0) printf("%d %.3g\n",i,est[i]/T);} }
  printf("total %.3g\n",tot);
}
