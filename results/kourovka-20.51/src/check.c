/* check.c -- independent re-verification of cover.c.
   Different code paths: odd-only bit sieve for t, and Baillie-PSW (strong base-2
   Miller-Rabin + strong Lucas test with Selfridge parameters) for P = n(t-n)+1.
   BPSW has no counterexample below 2^64 (Feitsma/Gilchrist table), so it is a
   deterministic test in this range.  Recomputes the least odd n for every prime
   t in [lo,hi) and prints the same summary line + hash as cover.c. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef int64_t i64;
static inline u64 mm(u64 a,u64 b,u64 m){return (u64)((u128)a*b%m);}
static u64 pw(u64 a,u64 e,u64 m){u64 r=1%m;a%=m;while(e){if(e&1)r=mm(r,a,m);a=mm(a,a,m);e>>=1;}return r;}
static int sprp2(u64 n){u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;}u64 x=pw(2,d,n);if(x==1||x==n-1)return 1;
  while(--s>0){x=mm(x,x,n);if(x==n-1)return 1;}return 0;}
static int jacobi(i64 a,u64 n){ /* n odd positive */ int r=1; u64 aa; if(a<0){aa=(u64)(-a)%n; if((n&3)==3)r=-r;} else aa=(u64)a%n;
  while(aa){while(!(aa&1)){aa>>=1;u64 t=n&7;if(t==3||t==5)r=-r;} u64 t=aa;aa=n;n=t; if((aa&3)==3&&(n&3)==3)r=-r; aa%=n;} return n==1?r:0;}
static int issq(u64 n){u64 r=(u64)__builtin_sqrtl((long double)n);while(r*r>n)r--;while((r+1)*(r+1)<=n)r++;return r*r==n;}
static int slucas(u64 n){ i64 D=5; while(1){int j=jacobi(D,n); if(j==-1)break; if(j==0){ u64 ad=D<0?-D:D; if(ad!=n) return 0;} D = D>0? -(D+2) : -D+2; }
  u64 P=1; i64 Q=(1-D)/4; u64 Qm=(u64)((Q%(i64)n+(i64)n)%(i64)n); u64 Dm=(u64)((D%(i64)n+(i64)n)%(i64)n);
  u64 d=n+1; int s=0; while(!(d&1)){d>>=1;s++;}
  /* compute U_d, V_d, Q^d by binary method */
  u64 U=0,V=2,Qk=1; /* for k=0 */
  int bits=64-__builtin_clzll(d);
  u64 inv2=(n+1)/2;
  for(int b=bits-1;b>=0;b--){
    /* double: U2k=U*V, V2k=V^2-2Q^k */
    U=mm(U,V,n); V=(mm(V,V,n)+n-mm(2,Qk,n))%n; Qk=mm(Qk,Qk,n);
    if((d>>b)&1){ /* k+1: U'=(P U + V)/2, V'=(D U + P V)/2 */
      u64 u2=(mm(P,U,n)+V)%n, v2=(mm(Dm,U,n)+mm(P,V,n))%n;
      U=mm(u2,inv2,n); V=mm(v2,inv2,n); Qk=mm(Qk,Qm,n);}
  }
  if(U==0||V==0)return 1;
  for(int r=1;r<s;r++){ V=(mm(V,V,n)+n-mm(2,Qk,n))%n; Qk=mm(Qk,Qk,n); if(V==0)return 1;}
  return 0;}
static int bpsw(u64 n){ if(n<2)return 0; static const int sp[]={2,3,5,7,11,13,17,19,23,29,31,37,41,43,47};
  for(int i=0;i<15;i++){if(n%sp[i]==0)return n==(u64)sp[i];} if(n<2209)return 1;
  if(!sprp2(n))return 0; if(issq(n))return 0; return slucas(n);}
int main(int argc,char**argv){
  if(argc>1&&!strcmp(argv[1],"selftest")){ /* compare against trial division up to 2e6 */
    for(u64 n=0;n<2000000;n++){int td=n>1; for(u64 d=2;d*d<=n;d++)if(n%d==0){td=0;break;} if(td!=bpsw(n)){printf("MISMATCH %llu\n",(unsigned long long)n);return 1;}}
    /* known strong pseudoprimes base 2 and Carmichaels must be rejected */
    u64 psp[]={2047,3277,4033,4681,8321,15841,29341,42799,49141,52633,65281,74665,80581,85489,88357,90751,3215031751ULL,2152302898747ULL,3474749660383ULL,341550071728321ULL,3825123056546413051ULL};
    for(unsigned i=0;i<sizeof psp/8;i++) if(bpsw(psp[i])){printf("PSP accepted %llu\n",(unsigned long long)psp[i]);return 1;}
    printf("selftest ok\n");return 0;}
  u64 lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  u64 hist[1000]; memset(hist,0,sizeof hist); u64 cnt=0,hash=0,maxn=0,maxt=0;
  /* small primes for sieve */
  u64 sq=1; while(sq*sq<hi)sq++; sq+=1;
  char*c=calloc(sq+1,1); u64*pr=malloc(8*(sq+1)); u64 np=0;
  for(u64 i=3;i<=sq;i+=2) if(!c[i]){pr[np++]=i; for(u64 j=i*i;j<=sq;j+=2*i)c[j]=1;}
  const u64 W=1ULL<<23; /* odd numbers per block */
  uint8_t*bits=malloc(W/8+1);
  u64 base=lo|1; if(base<5)base=5;
  for(;base<hi;base+=2*W){
    memset(bits,0xff,W/8+1);
    u64 top=base+2*W; if(top>hi)top=hi;
    for(u64 i=0;i<np;i++){u64 p=pr[i]; if(p*p>=top)break; u64 s=p*p; if(s<base){s=(base+p-1)/p*p; if(!(s&1))s+=p;}
      for(u64 j=s;j<top;j+=2*p){u64 k=(j-base)>>1; bits[k>>3]&=~(1u<<(k&7));}}
    for(u64 t=base;t<top;t+=2){u64 k=(t-base)>>1; if(!(bits[k>>3]>>(k&7)&1))continue;
      u64 n; for(n=3;n+2<=t;n+=2) if(bpsw(n*(t-n)+1))break;
      if(n+2>t){printf("NOWITNESS %llu\n",(unsigned long long)t);continue;}
      cnt++; hist[n<999?n:999]++; hash=hash*1000003ULL+(t*131+n); if(n>maxn){maxn=n;maxt=t;}
    }
  }
  printf("range [%llu,%llu) primes>=5: %llu  maxn=%llu at t=%llu hash=%016llx\n",(unsigned long long)lo,(unsigned long long)hi,(unsigned long long)cnt,(unsigned long long)maxn,(unsigned long long)maxt,(unsigned long long)hash);
  for(int i=0;i<1000;i++)if(hist[i])printf("n=%d %llu\n",i,(unsigned long long)hist[i]);
  return 0;}
