#include <stdio.h>
#include <stdlib.h>
/* S(h,k) for gcd(h,k)=1 via: S(h+2k,k)=S(h,k); S(-h,k)=-S(h,k); both odd ->0; opposite parity: S(h,k)=1-S(k,h). */
long long Shk(long long h,long long k){
  long long sign=1, acc=0; /* value = acc + sign*S(h,k) */
  for(;;){
    if(k==1) return acc; /* S(h,1)=empty sum=0 */
    h%= (2*k); if(h<0)h+=2*k;
    if(h>k){h=2*k-h; sign=-sign;}
    if(h==0||h==k) {fprintf(stderr,"gcd\n");exit(1);} 
    if((h&1)&&(k&1)) return acc;
    /* S(h,k)=1-S(k,h) */
    acc+=sign; sign=-sign; long long t=h; h=k; k=t;
  }
}
int isprime(long long n){if(n<2)return 0;for(long long d=2;d*d<=n;d++)if(n%d==0)return 0;return 1;}
int main(int argc,char**argv){long long lo=atoll(argv[1]),hi=atoll(argv[2]);
 for(long long k=lo;k<=hi;k++){ if(k<3||!isprime(k))continue;
  long long S=0; for(long long h=2;h<k;h+=2) S+=Shk(h,k);
  printf("%lld %lld\n",k,S);} }
