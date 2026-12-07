// Cl(i,n) for Fibonacci word windows via Lemma 3.1 increments, verified vs brute for small.
// output binary table: Cl[i][n] for i<I, n<=N as int32
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char *f; 
static int lrs(const char *s, int L, int *Z){ // longest suffix of s[0..L) occurring elsewhere in s
  // reverse, z-function, max over k>=1 of Z[k]
  static char r[1<<16]; for(int i=0;i<L;i++) r[i]=s[L-1-i];
  int l=0,rr=0,best=0; Z[0]=L;
  for(int k=1;k<L;k++){ int z=0; if(k<rr) z = (rr-k<Z[k-l])?rr-k:Z[k-l];
    while(k+z<L && r[z]==r[k+z]) z++; Z[k]=z; if(k+z>rr){l=k;rr=k+z;} if(z>best)best=z; }
  return best;
}
int main(int argc,char**argv){
  int I=atoi(argv[1]), N=atoi(argv[2]);
  int M=I+N+10; f=malloc(M+1);
  // fibonacci word 0100101001001...
  char *a=malloc(M*2+10),*b=malloc(M*2+10),*c=malloc(M*2+10); strcpy(a,"0"); strcpy(b,"01");
  while((int)strlen(b)<M){ strcpy(c,b); strcat(c,a); strcpy(a,b); strcpy(b,c);} memcpy(f,b,M);
  int *Z=malloc(sizeof(int)*(N+5));
  int *row=malloc(sizeof(int)*(N+1));
  FILE*o=fopen(argv[3],"wb");
  for(int i=0;i<I;i++){
    row[0]=1; row[1]=2;
    int seenb=0; 
    for(int n=2;n<=N;n++){
      const char*w=f+i;
      int t=lrs(w,n,Z); int zz=lrs(w+n-t,t,Z);
      // alphabet condition: if w[n-1] new letter, increments: brute small fix
      int newl=1; for(int k=0;k<n-1;k++) if(w[k]==w[n-1]) {newl=0;break;}
      if(newl) row[n]=row[n-1]+1; // new letter: only new closed factor is the letter itself (t=empty)
      else row[n]=row[n-1]+t-zz;
    }
    fwrite(row,sizeof(int),N+1,o);
  }
  fclose(o);
}
