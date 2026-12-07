// Exhaustive DFS for Zimin Z3 = ABACABA avoidance over k letters.
// usage: z3 k [maxdepth_report]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
static void dfs(int maxl){
  cnt[n]++;
  if(n>best){best=n; printf("len %d: ",n); for(int i=0;i<n;i++)putchar('0'+w[i]); putchar('\n'); fflush(stdout);}
  int ml = maxl+2; if(ml>k) ml=k;
  for(int c=0;c<ml;c++){
    w[n++]=c;
    if(!bad()) dfs(c>maxl?c:maxl);
    n--;
  }
}
int main(int argc,char**argv){
  k=atoi(argv[1]);
  // normalization: letters introduced in order. maxl = largest letter used so far (-1 initially)
  n=0; dfs(-1);
  for(int i=0;i<=best;i++) printf("cnt[%d]=%lld\n",i,cnt[i]);
  printf("max avoider length %d => f=%d\n",best,best+1);
}
