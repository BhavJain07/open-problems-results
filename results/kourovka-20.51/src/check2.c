/* check2.c -- fast independent re-verification of cover2.c (successor of check.c).
   Different code paths from cover2.c: odd-only bit sieve for t; trial division of P itself by
   constant primes 3..113; Baillie-PSW (strong base-2 Miller-Rabin + strong Lucas, Selfridge
   method A) in Montgomery form for the remaining P.  BPSW is proven correct below 2^64
   (no pseudoprime: Feitsma-Galway base-2 SPRP list checked by Gilchrist).
   Prints the same summary line, hash and histogram as cover/cover2/check. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef int64_t i64;
static u64 N_, NI_, ONE_, R2_;
static inline u64 rd(u128 T){ u64 q=(u64)T*NI_; u128 s=T+(u128)q*N_; u64 r=(u64)(s>>64); return r>=N_?r-N_:r; }
static inline u64 mul(u64 a,u64 b){ return rd((u128)a*b); }
static inline u64 add(u64 a,u64 b){ u64 c=a+b; return c>=N_?c-N_:c; }
static inline u64 sub(u64 a,u64 b){ return a>=b?a-b:a+N_-b; }
static inline u64 half(u64 a){ return (a&1)? (a>>1)+(N_>>1)+1 : a>>1; } /* (a+N)/2 for odd a, N odd */
static inline u64 tom(u64 a){ return mul(a%N_,R2_); }
static void setmod(u64 n){ N_=n; u64 x=n; for(int i=0;i<6;i++)x*=2-n*x; NI_=(u64)0-x; ONE_=(u64)(((u128)1<<64)%n); R2_=(u64)(((u128)ONE_*ONE_)%n); }
static int sprp2(u64 n){ u64 d=n-1; int s=__builtin_ctzll(d); d>>=s; u64 x=tom(2), r=ONE_, m1=n-ONE_;
  while(d){ if(d&1) r=mul(r,x); x=mul(x,x); d>>=1; }
  if(r==ONE_||r==m1) return 1; while(--s>0){ r=mul(r,r); if(r==m1) return 1; if(r==ONE_) return 0; } return 0; }
static int jac(i64 a,u64 n){ int r=1; u64 x; if(a<0){ x=(u64)(-a)%n; if((n&3)==3) r=-r; } else x=(u64)a%n;
  while(x){ while(!(x&1)){ x>>=1; u64 k=n&7; if(k==3||k==5) r=-r; } u64 t=x; x=n; n=t; if((x&3)==3&&(n&3)==3) r=-r; x%=n; } return n==1?r:0; }
static int issq(u64 n){ u64 r=(u64)__builtin_sqrtl((long double)n); while(r*r>n) r--; while((r+1)*(r+1)<=n) r++; return r*r==n; }
static int slucas(u64 n){ /* N_ already set to n */
  if(issq(n)) return 0;
  i64 D=5; for(;;){ int j=jac(D,n); if(j==-1) break; if(j==0 && (u64)(D<0?-D:D)!=n) return 0; D = D>0 ? -(D+2) : -D+2; }
  i64 Q=(1-D)/4;
  u64 Dm=tom((u64)((D%(i64)n+(i64)n)%(i64)n)), Qm=tom((u64)((Q%(i64)n+(i64)n)%(i64)n));
  u64 d=n+1; int s=__builtin_ctzll(d); d>>=s;
  u64 U=0, V=add(ONE_,ONE_), Qk=ONE_; /* k=0, P=1 */
  for(int b=63-__builtin_clzll(d); b>=0; b--){
    U=mul(U,V); V=sub(mul(V,V),add(Qk,Qk)); Qk=mul(Qk,Qk);
    if((d>>b)&1){ u64 u2=add(U,V), v2=add(mul(Dm,U),V); U=half(u2); V=half(v2); Qk=mul(Qk,Qm); }
  }
  if(U==0||V==0) return 1;
  for(int r=1;r<s;r++){ V=sub(mul(V,V),add(Qk,Qk)); Qk=mul(Qk,Qk); if(V==0) return 1; }
  return 0; }
#define TD(r) if(P%r==0) return P==r;
static int prime(u64 P){ if(P<2) return 0; if(!(P&1)) return P==2;
  TD(3)TD(5)TD(7)TD(11)TD(13)TD(17)TD(19)TD(23)TD(29)TD(31)TD(37)TD(41)TD(43)TD(47)TD(53)TD(59)TD(61)TD(67)TD(71)TD(73)TD(79)TD(83)TD(89)TD(97)TD(101)TD(103)TD(107)TD(109)TD(113)
  if(P<12769) return 1;
  setmod(P); if(!sprp2(P)) return 0; return slucas(P); }
int main(int argc,char**argv){
  if(argc>1&&!strcmp(argv[1],"selftest")){
    for(u64 n=0;n<3000000;n++){int td=n>1; for(u64 d=2;d*d<=n;d++)if(n%d==0){td=0;break;} if(td!=prime(n)){printf("MISMATCH %llu\n",(unsigned long long)n);return 1;}}
    u64 psp[]={2047,3277,4033,4681,8321,15841,29341,42799,49141,52633,65281,74665,80581,85489,88357,90751,3215031751ULL,2152302898747ULL,3474749660383ULL,341550071728321ULL,3825123056546413051ULL,
      /* strong Lucas pseudoprimes (Selfridge) must pass Lucas but fail base 2 */ 5459,5777,10877,16109,18971,22499,24569,25199,40309,58519};
    for(unsigned i=0;i<sizeof psp/8;i++) if(prime(psp[i])){printf("PSP accepted %llu\n",(unsigned long long)psp[i]);return 1;}
    /* large known primes */
    u64 pr[]={1000000000039ULL,999999999989ULL,4611686018427387847ULL,18446744073709551557ULL>>2|1};
    printf("large: %d %d %d\n",prime(pr[0]),prime(pr[1]),prime(pr[2]));
    printf("selftest ok\n"); return 0; }
  u64 lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  int p7 = argc>3 && !strcmp(argv[3],"p7"); /* "H1" mode: prime t, n restricted to odd primes */
  u64 hist[1000]; memset(hist,0,sizeof hist); u64 cnt=0,hash=0,maxn=0,maxt=0;
  u64 sq=1; while(sq*sq<hi)sq++; sq+=1;
  char*c=calloc(sq+1,1); u64*pr=malloc(8*(sq+1)); u64 np=0;
  for(u64 i=3;i<=sq;i+=2) if(!c[i]){pr[np++]=i; for(u64 j=i*i;j<=sq;j+=2*i)c[j]=1;}
  const u64 W=1ULL<<23; uint8_t*bits=malloc(W/8+1);
  u64 base=lo|1; if(base<5)base=5;
  for(;base<hi;base+=2*W){
    memset(bits,0xff,W/8+1); u64 top=base+2*W; if(top>hi)top=hi;
    for(u64 i=0;i<np;i++){u64 p=pr[i]; if(p*p>=top)break; u64 s=p*p; if(s<base){s=(base+p-1)/p*p; if(!(s&1))s+=p;}
      for(u64 j=s;j<top;j+=2*p){u64 k=(j-base)>>1; bits[k>>3]&=~(1u<<(k&7));}}
    for(u64 t=base;t<top;t+=2){u64 k=(t-base)>>1; if(!(bits[k>>3]>>(k&7)&1))continue;
      u64 n; for(n=3;n+2<=t;n+=2){ if(p7){int c2=0; for(u64 d=3;d*d<=n;d+=2) if(n%d==0){c2=1;break;} if(c2)continue;} if(prime(n*(t-n)+1))break; }
      if(n+2>t){printf("NOWITNESS %llu\n",(unsigned long long)t);continue;}
      cnt++; hist[n<999?n:999]++; hash=hash*1000003ULL+(t*131+n); if(n>maxn){maxn=n;maxt=t;}
    }
  }
  printf("range [%llu,%llu) %s: %llu  maxn=%llu at t=%llu hash=%016llx\n",(unsigned long long)lo,(unsigned long long)hi,p7?"primes>=5 (prime n only)":"primes>=5",(unsigned long long)cnt,(unsigned long long)maxn,(unsigned long long)maxt,(unsigned long long)hash);
  for(int i=0;i<1000;i++)if(hist[i])printf("n=%d %llu\n",i,(unsigned long long)hist[i]);
  return 0;}
