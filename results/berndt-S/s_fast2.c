/* S(k) for odd primes k in [lo,hi] via theta-sum reciprocity (Berndt):
   S(h,k) for gcd(h,k)=1: S(h+2k,k)=S(h,k), S(-h,k)=-S(h,k), S(h,k)=0 if h,k odd,
   S(h,k)+S(k,h)=1 if h,k opposite parity; S(h,1)=0.  S(k)=sum_{h=1}^{k-1}S(h,k), odd h contribute 0. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static inline int64_t Shk(uint64_t h, uint64_t k){
  int64_t sign=1, acc=0;
  for(;;){
    if(k==1) return acc;
    uint64_t m=2*k; if(h>=m) h%=m;
    if(h>k){h=m-h; sign=-sign;}
    if((h&1)&&(k&1)) return acc;
    acc+=sign; sign=-sign; uint64_t t=h; h=k; k=t;
  }
}
int main(int argc,char**argv){
  uint64_t lo=strtoull(argv[1],0,10), hi=strtoull(argv[2],0,10);
  char *sieve=calloc(hi+1,1);
  for(uint64_t i=2;i*i<=hi;i++) if(!sieve[i]) for(uint64_t j=i*i;j<=hi;j+=i) sieve[j]=1;
  for(uint64_t k=(lo<3?3:lo);k<=hi;k++){
    if(sieve[k]) continue;
    int64_t S=0; for(uint64_t h=2;h<k;h+=2) S+=Shk(h,k);
    printf("%llu %lld\n",(unsigned long long)k,(long long)S); fflush(stdout);
  }
  return 0;
}
