#include <stdio.h>
#include <stdlib.h>
#include <math.h>
/* S(k) = -sum_{h even} sum_j (-1)^{j + (hj mod k)}  (valid for odd prime k) */
int isprime(int n){if(n<2)return 0;for(int d=2;d*d<=n;d++)if(n%d==0)return 0;return 1;}
int main(int argc,char**argv){int lo=atoi(argv[1]),hi=atoi(argv[2]);
 for(int k=lo;k<=hi;k++){ if(k<3||!isprime(k))continue;
  long long S=0;
  for(int h=2;h<k;h+=2){ int r=0; long long t=0; for(int j=1;j<k;j++){ r+=h; if(r>=k)r-=k; t+= ((j^r)&1)? -1:1;} S-=t;}
  double Ho=0; for(int j=1;j<k;j+=2)Ho+=1.0/j;
  double E=k*Ho-(k-1)-S;
  printf("%d %lld %.4f %.4f\n",k,S,(double)S/k,E/k);
 }}
