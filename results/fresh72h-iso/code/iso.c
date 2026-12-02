// For each graph6 graph (cubic, triangle-free), compute iota1(G); if iota1 == n/4, test
// vertex-criticality: iota1(G-v) == iota1(G)-1 for all v. Print equality graphs & any non-critical.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned int u32;
static int n; static u32 adj[32];
static int isolating(u32 alive, u32 S){ // S subset alive; residual = alive minus N[S] (within alive)
  u32 cov=S; for(int v=0;v<n;v++) if(S>>v&1) cov|=adj[v];
  u32 R=alive&~cov;
  for(int v=0;v<n;v++) if(R>>v&1){ if(__builtin_popcount(adj[v]&R)>1) return 0; }
  return 1;
}
static int comb_rec(u32 alive,int start,int left,u32 S){
  if(left==0) return isolating(alive,S);
  for(int v=start;v<n;v++) if(alive>>v&1){ if(comb_rec(alive,v+1,left-1,S|(1u<<v))) return 1; }
  return 0;
}
static int iota(u32 alive){ for(int s=0;;s++) if(comb_rec(alive,0,s,0)) return s; }
static int parse(char*s){
  int len=strlen(s); while(len&&(s[len-1]=='\n'||s[len-1]=='\r')) s[--len]=0;
  n=s[0]-63; memset(adj,0,sizeof adj);
  int k=0; int p=1; int bit=5; 
  for(int j=1;j<n;j++) for(int i=0;i<j;i++){
    int x=(s[p]-63)>>bit &1; if(bit==0){bit=5;p++;} else bit--;
    if(x){adj[i]|=1u<<j; adj[j]|=1u<<i;}
  }
  return n;
}
static int bipartite(){ int col[32]; for(int i=0;i<n;i++)col[i]=-1; 
  for(int s=0;s<n;s++) if(col[s]<0){ col[s]=0; int st[64],sp=0; st[sp++]=s; while(sp){int v=st[--sp]; for(int w=0;w<n;w++) if(adj[v]>>w&1){ if(col[w]<0){col[w]=1-col[v]; st[sp++]=w;} else if(col[w]==col[v]) return 0; }}}
  return 1; }
int main(){ char buf[256]; long cnt=0, eqc=0;
  while(fgets(buf,sizeof buf,stdin)){ parse(buf); cnt++;
    if(n%4) continue;
    u32 all=(n==32)?0xffffffffu:((1u<<n)-1);
    int t=iota(all);
    if(t*4!=n) continue;
    eqc++;
    int crit=1; int bad=-1, badval=0;
    for(int v=0;v<n;v++){ int tv=iota(all&~(1u<<v)); if(tv!=t-1){crit=0;bad=v;badval=tv;break;} }
    printf("%s iota=%d bip=%d critical=%d%s", buf, t, bipartite(), crit, crit?"\n":"");
    if(!crit) printf(" v=%d iota(G-v)=%d\n",bad,badval);
    fflush(stdout);
  }
  fprintf(stderr,"graphs %ld equality %ld\n",cnt,eqc); return 0; }
