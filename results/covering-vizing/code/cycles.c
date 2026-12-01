#include <stdio.h>
#include <stdlib.h>
#include "cover.h"
int cyc(int a,int b,int m){int d=abs(a-b)%m; return d<m-d?d:m-d;}
int main(){
  for(int k=1;k<=4;k++) for(int m=3;m<=12;m++) for(int n=m;n<=12;n++){
    if(m*n>256) continue;
    int gm=(m+2*k)/(2*k+1), gn=(n+2*k)/(2*k+1);
    bs sets[256]; memset(sets,0,sizeof sets);
    for(int c=0;c<m*n;c++) for(int p=0;p<m*n;p++) if(cyc(c/n,p/n,m)+cyc(c%n,p%n,n)<=k) bs_set(&sets[c],p);
    int g=mincover(m*n,m*n,sets,gm*gn);
    if(g<gm*gn) printf("k=%d C%d x C%d: prod=%d < %d*%d  VIOLATION\n",k,m,n,g,gm,gn);
  }
  printf("done\n");
}
