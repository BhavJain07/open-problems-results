// Independent re-implementation (written for the paper check, not derived from incid.c).
// For X given, list all pairs (n,q), q prime <= X/2, n < q, q | n!+1, with n <= X/q - 1 when q*q > X.
// Plain 64-bit % reduction modulo the largest power of q that is <= X; segmented sieve.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
int main(int argc,char**argv){
  uint64_t X=strtoull(argv[1],0,10), Q=X/2;
  uint64_t B=1; while((B+1)*(B+1)<=Q) B++;
  uint8_t *bc=calloc(B+1,1); uint64_t *bp=malloc(sizeof(uint64_t)*(B+1)); size_t nb=0;
  for(uint64_t i=2;i<=B;i++) if(!bc[i]){ bp[nb++]=i; for(uint64_t j=i*i;j<=B;j+=i) bc[j]=1; }
  uint64_t QS = argc>2 ? strtoull(argv[2],0,10) : 3; if(QS<3) QS=3; // optional start (resume)
  if(QS==3) printf("1 2 1\n"); // q=2: only 1!+1 = 2
  const uint64_t W=1<<22; uint8_t *seg=malloc(W);
  for(uint64_t lo=QS; lo<=Q; lo+=W){ uint64_t hi=lo+W; if(hi>Q+1) hi=Q+1; memset(seg,1,hi-lo);
    for(size_t j=0;j<nb;j++){ uint64_t p=bp[j]; if(p*p>=hi) break; uint64_t st=p*p; if(st<lo) st=((lo+p-1)/p)*p; for(uint64_t m=st;m<hi;m+=p) seg[m-lo]=0; }
    for(uint64_t q=lo;q<hi;q++){ if(!seg[q-lo]) continue;
      uint64_t L = (q*q>X) ? X/q-1 : q-1; if(L>q-1) L=q-1;
      uint64_t M=q; while(M<=X/q) M*=q;   // largest power of q that is <= X
      uint64_t f=1;
      for(uint64_t n=1;n<=L;n++){ f=(f*n)%M; if(f%q==q-1){ uint64_t g=(f+1)%M, e=0, t=1;
          if(g==0){ while(t<M){t*=q;e++;} } else { while(g%q==0){g/=q;e++;} }
          printf("%llu %llu %llu\n",(unsigned long long)n,(unsigned long long)q,(unsigned long long)e);} } } }
  return 0; }
