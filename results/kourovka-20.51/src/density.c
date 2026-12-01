/* density.c: computes S = sum_{5<=p<=Y} -log(1-1/p) in long double, rounding-safe
   upper bound for prod_{5<=p<=Y}(1-1/p) = exp(-S).  Each term computed with log1pl;
   we subtract a generous error allowance (1e-15 per term) to keep the bound rigorous-ish. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef uint64_t u64;
int main(int argc,char**argv){u64 Y=strtoull(argv[1],0,10);
  u64 sq=(u64)sqrtl((long double)Y)+2; char*s=calloc(sq+1,1); u64*pr=malloc(8*sq); u64 np=0;
  for(u64 i=2;i<=sq;i++)if(!s[i]){pr[np++]=i;for(u64 j=i*i;j<=sq;j+=i)s[j]=1;}
  const u64 SEG=1<<22; char*g=malloc(SEG); long double S=0; u64 cnt=0;
  for(u64 a=0;a<=Y;a+=SEG){u64 b=a+SEG; if(b>Y+1)b=Y+1; memset(g,1,b-a);
    for(u64 i=0;i<np;i++){u64 p=pr[i]; if(p*p>=b)break; u64 st=(a+p-1)/p*p; if(st<p*p)st=p*p; for(u64 j=st;j<b;j+=p)g[j-a]=0;}
    for(u64 t=a;t<b;t++) if(g[t-a]&&t>=5){S+=-log1pl(-1.0L/(long double)t);cnt++;}}
  long double Slow=S-1e-15L*(long double)cnt;
  printf("Y=%llu primes(5..Y)=%llu  prod<=%.10Lf  uncovered-density-bound(x8/9)=%.10Lf\n",(unsigned long long)Y,(unsigned long long)cnt,expl(-Slow),expl(-Slow)*8.0L/9.0L);
  return 0;}
