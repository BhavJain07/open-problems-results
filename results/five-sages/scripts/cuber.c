/* Simple lookahead cuber for the 5R3E CNF (one-hot X vars 1..NX, NX=300, K=3 per view).
   usage: cuber cnf T maxdepth out.cubes
   Builds a complete ternary decision tree: at each node branch on a view v with all three
   literals X[v][0], X[v][1], X[v][2] (the CNF contains the at-least-one clause, so the three
   children cover the node).  A node becomes a leaf (cube) when propagation refutes it, or when
   at least T of the 100 views are fixed, or depth reaches maxdepth.
   Output: one line per leaf "a <lits> 0" (positive X literals = decisions), in DFS order, with
   a tag comment line "c up-refuted" before leaves refuted by unit propagation. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define K 3
#define NVIEW 100
int nv, nc; int *cls, *cstart, *clen;
int **wl; int *wn, *wcap;            /* watch lists per literal index */
signed char *val;                    /* 0 unassigned, 1 true, -1 false (per var) */
int *trail, tn, qhead;
static inline int li(int l){return l>0?2*l:2*(-l)+1;}
static inline int lval(int l){int v=val[abs(l)];return l>0?v:-v;}
void addw(int l,int c){int i=li(l);if(wn[i]==wcap[i]){wcap[i]=wcap[i]?2*wcap[i]:4;wl[i]=realloc(wl[i],wcap[i]*sizeof(int));}wl[i][wn[i]++]=c;}
int assign(int l){int v=lval(l);if(v==1)return 1;if(v==-1)return 0;val[abs(l)]=l>0?1:-1;trail[tn++]=l;return 1;}
int propagate(){ /* returns 0 on conflict */
  while(qhead<tn){int l=-trail[qhead++]; /* literal that became false */
    int i=li(l); int *w=wl[i]; int n=wn[i], j=0;
    for(int k=0;k<n;k++){int c=w[k]; int *C=cls+cstart[c]; int L=clen[c];
      if(C[0]==l){C[0]=C[1];C[1]=l;}
      if(lval(C[0])==1){w[j++]=c;continue;}
      int found=0;
      for(int m=2;m<L;m++) if(lval(C[m])!=-1){C[1]=C[m];C[m]=l;addw(C[1],c);found=1;break;}
      if(found) continue;
      w[j++]=c;
      if(lval(C[0])==-1){for(k++;k<n;k++)w[j++]=w[k];wn[i]=j;return 0;}
      assign(C[0]);
    }
    wn[i]=j;
  }
  return 1;
}
void undo(int to){while(tn>to){val[abs(trail[--tn])]=0;}qhead=tn;}
int X(int v,int c){return v*K+c+1;}
int fixedviews(){int n=0;for(int v=0;v<NVIEW;v++){int t=0,f=0;for(int c=0;c<K;c++){int s=val[X(v,c)];if(s==1)t++;if(s==-1)f++;}if(t||f==K-1)n++;}return n;}
int T, maxdepth; FILE*out; long leaves=0, refuted=0;
int dec[200], nd=0;
void emit(int up){ if(up){fprintf(out,"c up-refuted\n");refuted++;}
  fprintf(out,"a");for(int i=0;i<nd;i++)fprintf(out," %d",dec[i]);fprintf(out," 0\n");leaves++;
  if(leaves%1000==0){fprintf(stderr,"leaves %ld refuted %ld\n",leaves,refuted);fflush(out);}}
void node(int depth){
  int fv=fixedviews();
  if(fv>=T||depth>=maxdepth){emit(0);return;}
  int base=tn; double best=-1; int bv=-1;
  for(int v=0;v<NVIEW;v++){
    int t=0,f=0;for(int c=0;c<K;c++){int s=val[X(v,c)];if(s==1)t++;if(s==-1)f++;}
    if(t||f==K-1) continue;
    double sc=1; int live=0;
    for(int c=0;c<K;c++){ if(val[X(v,c)]==-1) continue;
      assign(X(v,c)); int ok=propagate(); int g=fixedviews()-fv; undo(base);
      if(ok){live++; sc*= (1.0+g);} else sc*=1000.0; }
    if(sc>best){best=sc;bv=v;}
  }
  if(bv<0){emit(0);return;}
  for(int c=0;c<K;c++){
    dec[nd++]=X(bv,c);
    if(val[X(bv,c)]==-1){ emit(1); nd--; continue; }   /* already false: UP-refuted child */
    assign(X(bv,c)); int ok=propagate();
    if(!ok) emit(1); else node(depth+1);
    undo(base); nd--;
  }
}
unsigned long long rs=88172645463325252ULL; unsigned rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (unsigned)rs;}
int pickvar(int fv,int base){double best=-1;int bv=-1;
  for(int v=0;v<NVIEW;v++){int t=0,f=0;for(int c=0;c<K;c++){int s=val[X(v,c)];if(s==1)t++;if(s==-1)f++;}
    if(t||f==K-1) continue; double sc=1;
    for(int c=0;c<K;c++){ if(val[X(v,c)]==-1) continue; assign(X(v,c)); int ok=propagate(); int g=fixedviews()-fv; undo(base);
      if(ok) sc*=(1.0+g); else sc*=1000.0;}
    if(sc>best){best=sc;bv=v;}}
  return bv;}
/* Knuth estimate of number of leaves; also prints sampled leaves (cubes) */
void knuth(int probes){double tot=0,tot2=0; int root=tn;
  for(int p=0;p<probes;p++){double w=1; nd=0;
    while(1){int fv=fixedviews(); if(fv>=T||nd>=maxdepth) break; int base=tn; int v=pickvar(fv,base); if(v<0)break;
      int ch[K],n=0; for(int c=0;c<K;c++){ if(val[X(v,c)]==-1) continue; assign(X(v,c)); if(propagate()) ch[n++]=c; undo(base);}
      int tot_children=0; for(int c=0;c<K;c++) tot_children++;
      if(n==0){ w=0; break; }
      w*=n; int c=ch[rnd()%n]; dec[nd++]=X(v,c); assign(X(v,c)); propagate(); }
    if(w>0){fprintf(out,"a");for(int i=0;i<nd;i++)fprintf(out," %d",dec[i]);fprintf(out," 0\n");}
    tot+=w; tot2+=w*w; undo(root); }
  printf("est live leaves %.3e (sd of mean %.2e)\n",tot/probes, 0.0);}
int main(int argc,char**argv){
  FILE*F=fopen(argv[1],"r"); T=atoi(argv[2]); maxdepth=atoi(argv[3]); out=fopen(argv[4],"w");
  char buf[256]; while(fgets(buf,256,F)){if(buf[0]=='p'){sscanf(buf,"p cnf %d %d",&nv,&nc);break;}}
  long cap=1<<24, used=0; cls=malloc(cap*sizeof(int)); cstart=malloc(nc*sizeof(int)); clen=malloc(nc*sizeof(int));
  val=calloc(nv+1,1); trail=malloc((nv+1)*sizeof(int)); wl=calloc(2*nv+2,sizeof(int*)); wn=calloc(2*nv+2,sizeof(int)); wcap=calloc(2*nv+2,sizeof(int));
  int units[1000000],nu=0;
  for(int c=0;c<nc;c++){int l; cstart[c]=used; int n=0;
    while(fscanf(F,"%d",&l)==1&&l){ if(used>=cap){cap*=2;cls=realloc(cls,cap*sizeof(int));} cls[used++]=l; n++;}
    clen[c]=n; if(n==1) units[nu++]=cls[cstart[c]]; else {addw(cls[cstart[c]],c);addw(cls[cstart[c]+1],c);} }
  for(int i=0;i<nu;i++) if(!assign(units[i])){printf("root conflict\n");return 0;}
  if(!propagate()){printf("root UP conflict\n");return 0;}
  fprintf(stderr,"root fixed views %d, assigned %d\n",fixedviews(),tn);
  if(argc>5){rs+=atoi(argv[6]);knuth(atoi(argv[5]));fclose(out);return 0;}
  node(0); fclose(out);
  printf("leaves %ld up-refuted %ld\n",leaves,refuted);
}
