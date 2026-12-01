// Random model for Omega(u)=2 part: E(x) = sum_{p<=sqrt x} a(p)/(p(p-1)) [u=p^2]
//   + sum_{p<q, pq<=x} a(p)/((p-1)(q-1)),  a(p) = #{n<p : n!+1 >= pq} ~ p - n0.
// Here we use a(p) = p - n0(p^2) (n0 negligible). Exact over primes q <= QE, Mertens beyond.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned long long u64;
int main(){
  const int K=12; double xs[13]; for(int k=0;k<=K;k++) xs[k]=pow(10,k);
  u64 QE=5000000000ULL; u64 PS=1000001; // p up to 1e6 = sqrt(1e12)
  char*s=calloc(PS+1,1); double *A=calloc(PS+2,sizeof(double)); double *A2=calloc(PS+2,sizeof(double)); double *Bq=calloc(PS+2,sizeof(double)); // A[m]=sum_{p<=m} a(p)/(p-1)
  double E[13]={0}, F[13]={0};
  for(u64 i=2;i<=PS;i++){ A[i]=A[i-1]; A2[i]=A2[i-1]; Bq[i]=Bq[i-1]; if(!s[i]){ for(u64 j=i*i;j<=PS;j+=i) s[j]=1;
     double lp=2*log((double)i); int n0=0; double lf=0; while(lf<lp){n0++; lf+=log(n0);} double a=(double)i-n0; if(a<0)a=0;
     A[i]+=a/(i-1.0); double extra=1.0+((i%4==3)?0.5:0.0); A2[i]+=a/(i-1.0)+extra; Bq[i]+=1.0/(i-1.0);
     for(int k=3;k<=K;k++) if((double)i*i<=xs[k]){ E[k]+=a/((double)i*(i-1.0)); F[k]+=a/((double)i*(i-1.0))+extra/i; } } }
  // segmented sieve over q
  u64 SEG=1<<24; char*g=malloc(SEG); u64 B=(u64)sqrt((double)QE)+2;
  for(u64 lo=0;lo<=QE;lo+=SEG){ u64 hi=lo+SEG; if(hi>QE+1)hi=QE+1; memset(g,1,hi-lo);
    for(u64 p=2;p<=B;p++){ if(p<=PS && s[p]) continue; if(p*p>=hi)break; u64 st=p*p; if(st<lo) st=((lo+p-1)/p)*p; for(u64 m=st;m<hi;m+=p) g[m-lo]=0; }
    for(u64 q=lo;q<hi;q++){ if(q<3||!g[q-lo]) continue;
      for(int k=3;k<=K;k++){ double lim=xs[k]/q; if(lim<2) continue; u64 m=(u64)lim; if(m>q-1)m=q-1; if(m>PS)m=PS;
        E[k]+=A[m]/(q-1.0); F[k]+=A2[m]/(q-1.0);
        if(q%4==3){ u64 lo2=(q-1)/2; if(m>lo2) F[k]+=0.5*(Bq[m]-Bq[lo2]); } } } }
  // Mertens tail q in (QE, x/2]: q>QE> sqrt(x) so p<=x/q; sum over q of A[x/q]/q ~ integral
  for(int k=11;k<=K;k++){ double x=xs[k]; double t=0; int N=200000; double a=log(QE), b=log(x/2);
     for(int i=0;i<N;i++){ double lq=a+(b-a)*(i+0.5)/N; double q=exp(lq); u64 m=(u64)(x/q); if(m>PS)m=PS; t+=A[m]/lq*(b-a)/N; } E[k]+=t; F[k]+=2.25*t; }
  for(int k=3;k<=K;k++) printf("%d %.2f %.2f\n",k,E[k],F[k]);
}
