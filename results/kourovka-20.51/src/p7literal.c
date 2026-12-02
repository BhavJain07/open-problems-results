/* p7literal.c: Buckley-MacHale (2013) Problem 7 taken literally: for odd n>3, are there primes
   2<p<q, p | q-1, with n = p + (q-1)/p ?  Equivalently: is p(n-p)+1 prime for some odd prime p<n?
   Counts failures for odd 5 <= n <= N, split by n mod 3, and lists the first few. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static u64 pw(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=(u128)r*a%m;a=(u128)a*a%m;e>>=1;}return r;}
static int mr(u64 n){static const u64 B[7]={2,3,5,7,11,13,17}; if(n<2)return 0; for(int i=0;i<7;i++){if(n%B[i]==0)return n==B[i];}
  u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;} for(int i=0;i<7;i++){u64 x=pw(B[i],d,n);if(x==1||x==n-1)continue;int ok=0;for(int r=1;r<s;r++){x=(u128)x*x%n;if(x==n-1){ok=1;break;}}if(!ok)return 0;}return 1;}
int main(int argc,char**argv){ u64 N=strtoull(argv[1],0,10);
  char*isp=calloc(N+1,1); for(u64 i=2;i<=N;i++)isp[i]=1; for(u64 i=2;i*i<=N;i++)if(isp[i])for(u64 j=i*i;j<=N;j+=i)isp[j]=0;
  u64 fail[3]={0,0,0}, tot=0, shown=0, bad21=0;
  for(u64 n=5;n<=N;n+=2){ tot++; int ok=0;
    for(u64 p=3;p+2<=n;p+=2){ if(!isp[p])continue; if(mr(p*(n-p)+1)){ok=1;break;} if(n%3==0) break; /* only p=3 can work when 3|n */ }
    if(!ok){ fail[n%3]++; if(shown<25){printf("%llu ",(unsigned long long)n);shown++;} if(n%30==21)bad21++; }
  }
  printf("\nN=%llu odd n in [5,N]: %llu; failures with n%%3==0: %llu, n%%3==1: %llu, n%%3==2: %llu; failures n==21 mod 30: %llu\n",
    (unsigned long long)N,(unsigned long long)tot,(unsigned long long)fail[0],(unsigned long long)fail[1],(unsigned long long)fail[2],(unsigned long long)bad21);
  return 0;}
