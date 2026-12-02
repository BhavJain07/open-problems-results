// Profile method with realization search (argument: paper/paper.tex, Section on the profile method).
// For each graph G in the list (gamma_r(G)=k) and m=2: K=2k-1 centres. For every multiset A of
// centre G-coordinates satisfying the fibre condition, compute the greatest closed set T of Good
// profiles, then search over choices of the profile z_i of each b_i (unique zero in coordinate i,
// symmetric: z_i[j]=z_j[i]). If some component satisfies all conditions with unique zeros, the
// component itself (profiles joined when |p-q|_inf<=1) is a graph H; we verify directly that
// D={(a_i,z_i)} r-dominates G x H and that every vertex of H has eccentricity > r (gamma_r(H)>=2):
// that would be a COUNTEREXAMPLE. Otherwise the result is PROVEN for that G (all H).
// usage: profile2 r listfile [index] [maxA]
#include "core.h"
static int R,K,CAP,NP,M=2; static int A[64]; static graph *GG; static int pw[16];
static char *goodv; static int nbuf[60000];
static int dig(int p,int i){return (p/pw[i])%(CAP+1);}
static int neighbours(int p,int*out){ int cnt=1; out[0]=p;
  for(int i=0;i<K;i++){ int d=dig(p,i); int c0=cnt; for(int t=0;t<c0;t++){ if(d>0) out[cnt++]=out[t]-pw[i]; if(d<CAP) out[cnt++]=out[t]+pw[i]; } } return cnt; }
static int *NBS=NULL, *NBC=NULL, NBMAX; // precomputed neighbour lists
static void build_nb(void){ NBMAX=1; for(int i=0;i<K;i++) NBMAX*=3; free(NBS); free(NBC);
  NBS=malloc((size_t)NP*NBMAX*sizeof(int)); NBC=malloc(NP*sizeof(int));
  for(int p=0;p<NP;p++){ NBC[p]=neighbours(p,NBS+(size_t)p*NBMAX); } }
// worklist greatest fixed point: remove p if some coordinate i with 1<=p_i<=R has no alive
// neighbour q with q_i = p_i-1.
static void gfp(char*al){
  static int *sup=NULL, *wl=NULL; static int cap_sz=0; if(cap_sz<NP*K){ free(sup); free(wl); sup=malloc((size_t)NP*K*sizeof(int)); wl=malloc((size_t)NP*sizeof(int)); cap_sz=NP*K; }
  int wn=0;
  for(int p=0;p<NP;p++){ if(!al[p]) continue; int*nb=NBS+(size_t)p*NBMAX; int bad=0;
    for(int i=0;i<K;i++){ int pi=dig(p,i); int c=0; if(pi>=1&&pi<=R){ for(int t=0;t<NBC[p];t++){int q=nb[t]; if(al[q]&&dig(q,i)==pi-1) c++;} if(!c) bad=1; } sup[(size_t)p*K+i]=c; }
    if(bad) wl[wn++]=p; }
  for(int t=0;t<wn;t++) al[wl[t]]=0;
  while(wn){ int q=wl[--wn]; int*nb=NBS+(size_t)q*NBMAX;
    for(int t=0;t<NBC[q];t++){ int p=nb[t]; if(!al[p]) continue;
      for(int i=0;i<K;i++){ int pi=dig(p,i); if(pi>=1&&pi<=R&&dig(q,i)==pi-1){ if(--sup[(size_t)p*K+i]==0){ al[p]=0; wl[wn++]=p; break; } } } } } }
static long nodes, nfull, nfail[3]; static int verified_ce; static int *comp; static int stk[400000];
static int verify(char*al,int c,int*z){ // H = profiles with comp==c
  static int id[400000]; int hn=0; static int verts[400000];
  for(int p=0;p<NP;p++) if(al[p]&&comp[p]==c){ id[p]=hn; verts[hn++]=p; } else id[p]=-1;
  // BFS distances from each z_i
  static int dist[64][4096]; if(hn>4096) return 0;
  for(int i=0;i<K;i++){ for(int v=0;v<hn;v++) dist[i][v]=-1; int s=id[z[i]]; dist[i][s]=0; int h=0,t=0; static int q[4096]; q[t++]=s;
    while(h<t){int u=q[h++]; int nn=neighbours(verts[u],nbuf); for(int k=0;k<nn;k++){int w=id[nbuf[k]]; if(w>=0&&dist[i][w]<0){dist[i][w]=dist[i][u]+1;q[t++]=w;}}} }
  for(int v=0;v<hn;v++) for(int i=0;i<K;i++){ int dd=dist[i][v]; if(dd>CAP) dd=CAP; if(dd!=dig(verts[v],i)) return 0; }
  // cover check
  for(int g=0;g<GG->n;g++) for(int v=0;v<hn;v++){ int ok=0; for(int i=0;i<K;i++) if(GG->d[A[i]][g]+dist[i][v]<=R){ok=1;break;} if(!ok) return 0; }
  // eccentricity > R for all vertices (gamma_r(H)>=2): BFS from each vertex
  for(int s=0;s<hn;s++){ static int d2[4096],q[4096]; for(int v=0;v<hn;v++) d2[v]=-1; d2[s]=0; int h=0,t=0,far=0; q[t++]=s;
    while(h<t){int u=q[h++]; if(d2[u]>R){far=1;break;} int nn=neighbours(verts[u],nbuf); for(int k=0;k<nn;k++){int w=id[nbuf[k]]; if(w>=0&&d2[w]<0){d2[w]=d2[u]+1;q[t++]=w;}}}
    if(!far) return 2; }
  if(M>2){ printf("CANDIDATE (gamma_r(H)>=%d not checked) H has %d vertices\n",M,hn); return 3; }
  printf("COUNTEREXAMPLE H has %d vertices; centres:",hn); for(int i=0;i<K;i++) printf(" (g%d,p%d)",A[i],z[i]); printf("\n");
  return 1; }
static int search(char*al,int*z){ // returns 1 if counterexample verified
  nodes++; gfp(al);
  int *lc=malloc(NP*sizeof(int)); for(int p=0;p<NP;p++) lc[p]=-1; int nc=0;
  for(int s=0;s<NP;s++) if(al[s]&&lc[s]<0){ int sp=0; stk[sp++]=s; lc[s]=nc;
    while(sp){int p=stk[--sp]; int nn=neighbours(p,nbuf); for(int t=0;t<nn;t++){int q=nbuf[t]; if(al[q]&&lc[q]<0){lc[q]=nc;stk[sp++]=q;}}} nc++; }
  int result=0;
  for(int c=0;c<nc && !result;c++){
    uint32_t zero=0,cap=0; int zc[16]={0}, zp[16];
    for(int p=0;p<NP;p++) if(lc[p]==c) for(int i=0;i<K;i++){int d=dig(p,i); if(d==0){zero|=1u<<i; zc[i]++; zp[i]=p;} if(d==CAP) cap|=1u<<i;}
    if(zero!=(1u<<K)-1 || cap!=(1u<<K)-1) continue;
    if(M>2){ // condition (5) for index sets of size <= M-1
      int okall=1; for(uint32_t I=1;I<(1u<<K)&&okall;I++){ if(__builtin_popcount(I)>M-1||__builtin_popcount(I)<2) continue; int f=0;
        for(int p=0;p<NP&&!f;p++) if(lc[p]==c){ int all=1; for(int i=0;i<K;i++) if((I>>i&1)&&dig(p,i)!=CAP){all=0;break;} if(all) f=1; }
        if(!f) okall=0; }
      if(!okall) continue; }
    int multi=-1; for(int i=0;i<K;i++) if(zc[i]>1){multi=i;break;}
    if(multi<0){ int *sv=comp; comp=lc; int v=verify(al,c,zp); comp=sv; nfull++; nfail[v==0?0:(v==2?1:2)]++; if(v==1) result=1; if(v==3) result=1; continue; }
    int i=multi; int ncand=0; int *cand=malloc(NP*sizeof(int));
    for(int p=0;p<NP;p++) if(lc[p]==c&&dig(p,i)==0) cand[ncand++]=p;
    for(int t=0;t<ncand && !result;t++){ int zi=cand[t];
      char*al2=malloc(NP); for(int p=0;p<NP;p++) al2[p]=(al[p]&&lc[p]==c);
      for(int p=0;p<NP;p++) if(al2[p]){ if(dig(p,i)==0 && p!=zi) al2[p]=0;
        for(int j=0;j<K;j++) if(j!=i && dig(p,j)==0 && dig(p,i)!=dig(zi,j)) al2[p]=0; }
      int z2[16]; memcpy(z2,z,sizeof z2); z2[i]=zi;
      result=search(al2,z2); free(al2); }
    free(cand);
  }
  free(lc); return result; }
static long nA; static int ce;
static void rec_A(int idx,int start){ if(ce) return;
  if(idx==K){ for(int g=0;g<GG->n;g++){int c=0; for(int i=0;i<K;i++) if(GG->d[A[i]][g]<=R) c++; if(c<M) return;}
    nA++; char*al=malloc(NP);
    for(int p=0;p<NP;p++){ int ok=1; for(int g=0;g<GG->n&&ok;g++){int c=0; for(int i=0;i<K;i++){int pi=dig(p,i); if(pi<=R&&GG->d[A[i]][g]+pi<=R){c=1;break;}} if(!c) ok=0;} al[p]=ok; }
    int z[16]; for(int i=0;i<16;i++) z[i]=-1;
    if(search(al,z)){ ce=1; printf("  A ="); for(int i=0;i<K;i++) printf(" %d",A[i]); printf("\n"); }
    free(al); return; }
  for(int v=start;v<GG->n;v++){A[idx]=v; rec_A(idx+1,v); if(ce) return;} }
int main(int argc,char**argv){ R=atoi(argv[1]); FILE*f=fopen(argv[2],"r"); int only=argc>3?atoi(argv[3]):-1; CAP=R+1;
  int n,gm,rho,idx=0; uint32_t adj[32];
  while(fscanf(f,"%d %d %d",&n,&gm,&rho)==3){ for(int v=0;v<n;v++) fscanf(f,"%x",&adj[v]);
    if(only>=0&&idx!=only){idx++;continue;}
    graph g; memset(&g,0,sizeof g); g.n=n; for(int v=0;v<n;v++) g.adj[v]=adj[v]; g_dist(&g); GG=&g;
    M=getenv("M")?atoi(getenv("M")):2; K=M*gm-1+(getenv("KPLUS")?atoi(getenv("KPLUS")):0); pw[0]=1; for(int i=1;i<=K;i++) pw[i]=pw[i-1]*(CAP+1); NP=pw[K];
    if(NP>400000){printf("%d SKIP\n",idx); idx++; continue;}
    comp=realloc(comp,NP*sizeof(int)); build_nb(); nA=0; nodes=0; nfull=nfail[0]=nfail[1]=nfail[2]=0; ce=0; rec_A(0,0);
    printf("%d n=%d gamma=%d K=%d multisets=%ld search_nodes=%ld full_configs=%ld (distfail=%ld eccfail=%ld) %s\n",idx,n,gm,K,nA,nodes,nfull,nfail[0],nfail[1],ce?"COUNTEREXAMPLE":(nfull?"INCONCLUSIVE":"PROVEN")); fflush(stdout); idx++; }
}
