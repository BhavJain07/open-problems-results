/* Audit: naive certificate checker. For every orientation s of the m inverse pairs,
   require some killer triple (a,b,c) such that NO vertex y outside {e,a,b,c} beats all of e,a,b,c,
   with y->x iff y^{-1}x in D. Pure table lookups, no bitsets, no Gray code. */
#include <stdio.h>
#include <stdlib.h>
static int n,M[128][128],inv[128],E,m,rep[64],K[4000][3],nk;
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); if(fscanf(f,"%d",&n)!=1) return 1;
  for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(fscanf(f,"%d",&M[i][j])!=1) return 1;
  E=-1; for(int i=0;i<n;i++){int ok=1; for(int j=0;j<n;j++) if(M[i][j]!=j||M[j][i]!=j) ok=0; if(ok) E=i;}
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(M[i][j]==E) inv[i]=j;
  m=0; for(int i=0;i<n;i++) if(i!=E && i<inv[i]) rep[m++]=i;
  FILE*g=fopen(argv[2],"r"); char w[64]; int a,b,c;
  while(fscanf(g,"%63s",w)==1){ if(fscanf(g,"%d %d %d",&a,&b,&c)!=3) break;
    if(a==b||b==c||a==c||a==E||b==E||c==E||a<0||b<0||c<0||a>=n||b>=n||c>=n){printf("BAD triple\n");return 1;}
    K[nk][0]=a;K[nk][1]=b;K[nk][2]=c;nk++; }
  printf("n=%d m=%d killers=%d\n",n,m,nk);
  char D[128]; long long bad=0;
  for(unsigned long long s=0;s<(1ULL<<m);s++){
    for(int i=0;i<n;i++) D[i]=0;
    for(int i=0;i<m;i++){ int g2=rep[i]; if((s>>i)&1) D[g2]=1; else D[inv[g2]]=1; }
    int killed=0;
    for(int k=0;k<nk && !killed;k++){
      int X[4]={E,K[k][0],K[k][1],K[k][2]}; int dom=0;
      for(int y=0;y<n && !dom;y++){
        if(y==X[0]||y==X[1]||y==X[2]||y==X[3]) continue;
        int all=1; for(int t=0;t<4;t++) if(!D[M[inv[y]][X[t]]]){all=0;break;}
        if(all) dom=1; }
      if(!dom) killed=1; }
    if(!killed){ bad++; if(bad<5) printf("NOT KILLED s=%llu\n",s); }
  }
  printf("%s unkilled=%lld\n", bad? "FAIL":"OK", bad);
  return 0;
}
