/* vtfilter: read graph6 lines of VERTEX-TRANSITIVE graphs; for each triangle-free,
   maximal triangle-free graph compute alpha (via vertex 0) and test edge-criticality
   for t = alpha+1 (edges at vertex 0 suffice by transitivity). Print hits.
   usage: vtfilter [tmin tmax]   (only report/criticality-test hits with tmin<=t<=tmax) */
#include "ds.h"
int main(int argc,char**argv){
  int tmin=3,tmax=99; if(argc>=3){tmin=atoi(argv[1]);tmax=atoi(argv[2]);}
  static char line[100000]; long long ng=0,ntf=0,nmax=0,nds=0;
  long long hist[64]={0};
  while(fgets(line,sizeof line,stdin)){
    char *p=line; if(*p=='>' ) continue; size_t L=strlen(p); while(L&&(p[L-1]=='\n'||p[L-1]=='\r')) p[--L]=0;
    if(!L) continue; ng++;
    int n=p[0]-63; if(n>MAXN||n<1) {fprintf(stderr,"skip n\n");continue;}
    graph g; g.n=n; for(int i=0;i<n;i++) bs_clear(&g.adj[i]);
    int bit=0; const char*q=p+1;
    for(int j=1;j<n;j++) for(int i=0;i<j;i++){
      int c=q[bit/6]-63; if((c>>(5-bit%6))&1){ bs_set(&g.adj[i],j); bs_set(&g.adj[j],i);} bit++; }
    int a,b;
    if(!triangle_free(&g,&a,&b)) continue; ntf++;
    if(bs_count(&g.adj[0])==0) continue;
    if(!max_tf(&g,&a,&b)) continue; nmax++;
    bs P=bs_full(n); P=bs_andnot(P,g.adj[0]); bs_reset(&P,0);
    int al=1+mis_of(&g,P,0); int t=al+1; if(t<64) hist[t]++;
    if(t<tmin||t>tmax) continue;
    int ok=1; for(int v=1;v<n&&ok;v++) if(bs_get(&g.adj[0],v)) ok=edge_critical(&g,0,v,t,NULL);
    if(ok){ nds++; printf("DS t=%d n=%d deg=%d %s\n",t,n,bs_count(&g.adj[0]),p); fflush(stdout);}
  }
  fprintf(stderr,"graphs=%lld trianglefree=%lld maximalTF=%lld ds=%lld | maximalTF by t=alpha+1:",ng,ntf,nmax,nds);
  for(int t=0;t<64;t++) if(hist[t]) fprintf(stderr," t%d:%lld",t,hist[t]);
  fprintf(stderr,"\n");
  return 0;
}
