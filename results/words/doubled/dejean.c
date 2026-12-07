// randomized backtracking: alpha+-free word over k letters (alpha = num/den), length N. usage: dejean k num den N seed
#include <stdio.h>
#include <stdlib.h>
int k,num,den,N; char w[200000];
// check the new suffix: any suffix w[n-L..n) with period p and L/p > num/den  -> L*den > num*p
int okend(int n){
  for(int p=1;2*p<=n+p && p<n;p++){
    // longest suffix with period p
    int L=p; while(L<n && w[n-1-L]==w[n-1-L+p]) L++;
    if((long)L*den>(long)num*p) return 0;
  }
  return 1;
}
long nodes=0;
int rec(int n){
  if(n==N) return 1;
  if(++nodes>50000000) return 0;
  int perm[16]; for(int i=0;i<k;i++)perm[i]=i; for(int i=k-1;i>0;i--){int j=rand()%(i+1);int t=perm[i];perm[i]=perm[j];perm[j]=t;}
  for(int t=0;t<k;t++){ w[n]='0'+perm[t]; if(okend(n+1) && rec(n+1)) return 1; }
  return 0;
}
int main(int c,char**v){k=atoi(v[1]);num=atoi(v[2]);den=atoi(v[3]);N=atoi(v[4]);srand(atoi(v[5]));
  if(rec(0)){ w[N]=0; puts(w);} else fprintf(stderr,"fail\n"); }
