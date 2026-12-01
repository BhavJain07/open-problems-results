// Independent soundness checker: reads lines "u n" and verifies, for each,
// (i) u is composite (trial division), (ii) n < smallest prime factor of u,
// (iii) n! + 1 == 0 mod u (direct computation with 128-bit arithmetic).
// Also checks the list is strictly increasing. Prints count and max.
#include <stdio.h>
#include <stdint.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
int main(int c,char**v){ FILE*f=fopen(v[1],"r"); u64 u,n,prev=0,cnt=0,bad=0;
  while(fscanf(f,"%llu %llu",&u,&n)==2){ cnt++;
    if(u<=prev){bad++;printf("order %llu\n",u);} prev=u;
    u64 p=0; for(u64 d=2; d*d<=u; d++) if(u%d==0){p=d;break;}
    if(!p){bad++;printf("prime %llu\n",u);continue;}
    if(n>=p){bad++;printf("n>=p %llu\n",u);continue;}
    u64 r=1%u; for(u64 k=2;k<=n;k++) r=(u64)((u128)r*k%u);
    if((r+1)%u){bad++;printf("fail %llu %llu\n",u,n);} }
  printf("checked %llu entries, %llu failures, max %llu\n",cnt,bad,prev); return bad!=0; }
