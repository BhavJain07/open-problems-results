// search occurrences of pattern p up to ~ (each later occurrence of a variable may be its image or reversed image)
// in word w (from file), all variable image lengths in [1,LMAX]. usage: psearch wordfile LMAX pattern...
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char *w; static int N, LMAX; static char pat[64]; static int m;
static int st[26], len[26]; // start (in w) of first-occurrence image, length; len=0 unassigned
static int eqf(int a,int b,int l){ return memcmp(w+a,w+b,l)==0; }
static int eqr(int a,int b,int l){ for(int t=0;t<l;t++) if(w[a+t]!=w[b+l-1-t]) return 0; return 1; }
static int found_i;
static int dfs(int k,int pos){
  if(k==m) return 1;
  int X=pat[k]-'A';
  if(len[X]){ int l=len[X]; if(pos+l>N) return 0;
    if(eqf(st[X],pos,l)||eqr(st[X],pos,l)) return dfs(k+1,pos+l); return 0; }
  for(int l=1;l<=LMAX && pos+l<=N;l++){ len[X]=l; st[X]=pos; if(dfs(k+1,pos+l)){ return 1;} }
  len[X]=0; return 0;
}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); w=malloc(1<<24); N=fread(w,1,1<<24,f); while(N&&(w[N-1]=='\n'))N--; fclose(f);
  LMAX=atoi(argv[2]);
  for(int a=3;a<argc;a++){
    strcpy(pat,argv[a]); m=strlen(pat); int hit=-1;
    for(int i=0;i<N && hit<0;i++){ memset(len,0,sizeof len); if(dfs(0,i)) hit=i; }
    if(hit>=0){ printf("%s OCCURS at %d:",pat,hit); memset(len,0,sizeof len); dfs(0,hit);
      for(int X=0;X<26;X++) if(len[X]) printf(" %c=%.*s",'A'+X,len[X],w+st[X]); printf("\n"); }
    else printf("%s avoided (N=%d,LMAX=%d)\n",pat,N,LMAX);
  }
}
