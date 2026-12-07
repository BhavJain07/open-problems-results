/*
 * g3.c -- exhaustive search for 3 x L fully connected QC-LDPC exponent
 * matrices of girth >= 8 or >= 10 at circulant size p.
 *
 * Model.  Normalise row 0 and column 0 to zero.  Column j is then the point
 * P_j = (x_j, y_j) in Z_p^2 (rows 1, 2), with z_j = y_j - x_j (row 2 - row 1).
 *
 *  girth >= 6 : x's distinct, y's distinct, z's distinct            (4-cycles)
 *  girth >= 8 : additionally, for distinct columns i,j,k: x_i != y_j - z_k,
 *               i.e. the vertical line through one point, the horizontal
 *               line through a second and the slope-1 line through a third
 *               are never concurrent                               (6-cycles)
 *  girth >= 10: additionally, the 3 L (L-1) ordered differences
 *               x_i - x_j, y_i - y_j, z_i - z_j (i != j) are pairwise
 *               distinct (8-cycles; the three row pairs share rows, so
 *               all three difference sets must be disjoint and each Sidon).
 *
 * Symmetry (sound, see RESULT.md):  translation of all points (choice of the
 * reference column), the 6 row permutations (act on (x,y,z) as signed
 * permutations), scaling by units u of Z_p, and column permutations.
 *  Branch U: some difference in some projection is a unit.  Permute rows so
 *     it is an x-difference x_k - x_j, translate P_j to the origin, scale by
 *     its inverse.  Then the point P_k has x = 1.  Sort columns 1..L-1 by x
 *     (as integers in 1..p-1): column 1 has x = 1.
 *  Branch N: (only for composite p) all differences in all projections are
 *     non-units; we relax to "all coordinates of columns 1..L-1 are
 *     non-units", columns sorted by x.
 *
 * Usage: g3 L p girth [all]
 *   prints SAT + matrix and exits at the first solution, or UNSAT + node count.
 *   with 'all', counts all canonical solutions (not iso-reduced).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define NW 4               /* 256-bit sets: p <= 256 */
typedef struct { uint64_t w[NW]; } bs;

static int P, L, G, ALL;
static long long nodes = 0, nsol = 0;
static bs MASK;

static inline void bs_clear(bs *a){ memset(a,0,sizeof *a); }
static inline void bs_set(bs *a,int i){ a->w[i>>6] |= 1ULL<<(i&63); }
static inline int  bs_get(const bs *a,int i){ return (a->w[i>>6]>>(i&63))&1; }
static inline void bs_or(bs *a,const bs *b){ for(int i=0;i<NW;i++) a->w[i]|=b->w[i]; }
/* rotate set by s: {v+s mod P} */
static void bs_rot(bs *r,const bs *a,int s){
    bs t; bs_clear(&t);
    s%=P; if(s<0) s+=P;
    if(s==0){ *r=*a; return; }
    /* shift-left by s then wrap the bits >= P */
    bs hi; bs_clear(&hi);
    int ws=s>>6, bsft=s&63;
    for(int i=NW-1;i>=0;i--){
        uint64_t v=0;
        if(i-ws>=0){ v = a->w[i-ws]<<bsft; if(bsft && i-ws-1>=0) v |= a->w[i-ws-1]>>(64-bsft); }
        t.w[i]=v;
    }
    /* bits of a at positions >= P-s wrap to v+s-P = position - (P-s) */
    int sh=P-s; int ws2=sh>>6, b2=sh&63;
    for(int i=0;i<NW;i++){
        uint64_t v=0;
        if(i+ws2<NW){ v = a->w[i+ws2]>>b2; if(b2 && i+ws2+1<NW) v |= a->w[i+ws2+1]<<(64-b2); }
        hi.w[i]=v;
    }
    for(int i=0;i<NW;i++) r->w[i]=(t.w[i]|hi.w[i])&MASK.w[i];
}
static inline int md(int a){ a%=P; return a<0?a+P:a; }

static int X[64],Y[64],Z[64];
static bs FX,FY,FZ,U;   /* forbidden coordinates; used differences */
static int unitbranch;
static bs NONUNIT_FORB; /* units, forbidden in branch N */

static int INV[512];
static int CANON=1, PROG=0;
static int gcd(int a,int b){ while(b){int t=a%b;a=b;b=t;} return a; }

static void print_sol(void){
    printf("SAT p=%d L=%d girth>=%d branch=%c\n",P,L,G,unitbranch?'U':'N');
    printf("row0:"); for(int j=0;j<L;j++) printf(" %d",0); printf("\n");
    printf("row1:"); for(int j=0;j<L;j++) printf(" %d",X[j]); printf("\n");
    printf("row2:"); for(int j=0;j<L;j++) printf(" %d",Y[j]); printf("\n");
    fflush(stdout);
}

static int place(int k); /* k = number of points placed (incl. reference) */

/* Orbit pruning (branch U only).  For a pair (P_i,P_j) and a row permutation
 * pi, the difference vector d=(0,dx,dy) maps to d'=(d[pi1]-d[pi0], d[pi2]-d[pi0]);
 * if d'_x is a unit, translating P_i to the origin and scaling by 1/d'_x gives
 * another branch-U representative of the same solution whose point with x=1
 * has y = d'_y/d'_x.  We keep only representatives with minimal Y[1]. */
static const int PERM[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
static int pair_beats(int xi,int yi,int xj,int yj,int y1){
    int d[3]={0,md(xj-xi),md(yj-yi)};
    for(int q=0;q<6;q++){
        int dx=md(d[PERM[q][1]]-d[PERM[q][0]]), dy=md(d[PERM[q][2]]-d[PERM[q][0]]);
        if(!INV[dx]) continue;
        int yy=(int)((long)dy*INV[dx]%P);
        if(yy<y1) return 1;
    }
    return 0;
}
/* try to add point (x,y) as column k; returns 1 if search should stop */
static int try_point(int k,int x,int y){
    int z=md(y-x);
    /* girth 10: new differences must be fresh and mutually distinct */
    int nd=0; int d[6*64];
    if(G>=10){
        for(int j=0;j<k;j++){
            int a=md(x-X[j]), b=md(y-Y[j]), c=md(z-Z[j]);
            d[nd++]=a; d[nd++]=md(-a); d[nd++]=b; d[nd++]=md(-b); d[nd++]=c; d[nd++]=md(-c);
        }
        bs seen=U;   /* U already contains 0 (and p/2 for even p) */
        for(int i=0;i<nd;i++){
            if(bs_get(&seen,d[i])) return 0;
            bs_set(&seen,d[i]);
        }
    }
    if(CANON && unitbranch){
        int y1 = (k==1)? y : Y[1];
        for(int j=0;j<k;j++){
            if(pair_beats(X[j],Y[j],x,y,y1)) return 0;
            if(pair_beats(x,y,X[j],Y[j],y1)) return 0;
        }
    }
    bs sFX=FX,sFY=FY,sFZ=FZ,sU=U;
    X[k]=x;Y[k]=y;Z[k]=z;
    bs_set(&FX,x); bs_set(&FY,y); bs_set(&FZ,z);
    for(int j=0;j<k;j++){
        /* forbidden for future R: x_R = y_P - z_Q ; y_R = x_P + z_Q ; z_R = y_Q - x_P */
        bs_set(&FX,md(y-Z[j])); bs_set(&FX,md(Y[j]-z));
        bs_set(&FY,md(x+Z[j])); bs_set(&FY,md(X[j]+z));
        bs_set(&FZ,md(Y[j]-x)); bs_set(&FZ,md(y-X[j]));
    }
    if(G>=10) for(int i=0;i<nd;i++) bs_set(&U,d[i]);
    int stop=place(k+1);
    FX=sFX;FY=sFY;FZ=sFZ;U=sU;
    return stop;
}

static int place(int k){
    nodes++;
    if(k==L){
        nsol++;
        if(!ALL || nsol==1 || getenv("PRINTALL")) print_sol();
        return !ALL;
    }
    /* forbidden sets for the new point's coordinates */
    bs AX=FX, AY=FY, AZ=FZ;
    if(G>=10){
        bs t;
        for(int j=0;j<k;j++){
            bs_rot(&t,&U,X[j]); bs_or(&AX,&t);
            bs_rot(&t,&U,Y[j]); bs_or(&AY,&t);
            bs_rot(&t,&U,Z[j]); bs_or(&AZ,&t);
        }
    }
    if(!unitbranch){ bs_or(&AX,&NONUNIT_FORB); bs_or(&AY,&NONUNIT_FORB); bs_or(&AZ,&NONUNIT_FORB); }
    int xlo = X[k-1]+1;
    if(k==1 && unitbranch){ if(bs_get(&AX,1)) return 0; }
    /* lookahead: need L-k distinct admissible x values >= xlo */
    int need=L-k, avail=0;
    for(int x=xlo;x<P;x++) if(!bs_get(&AX,x)) avail++;
    if(avail<need) return 0;
    int xhi = (k==1 && unitbranch)? 1 : P-1;
    /* viable-x lookahead: every future column needs an x > X[k-1] for which
       some y is admissible now (admissible sets only shrink deeper down). */
    /* admissible y for each x, by scanning the (short) list of y not in AY */
    static unsigned char YL[64][256][256]; static int NY[64][256];
    int oky[256], nok=0;
    for(int y=0;y<P;y++) if(!bs_get(&AY,y)) oky[nok++]=y;
    int vx[256], nvx=0;
    for(int x=xlo;x<P;x++){
        if(bs_get(&AX,x)) continue;
        int c=0;
        for(int q=0;q<nok;q++){ int y=oky[q]; int z=y-x; if(z<0) z+=P; if(!bs_get(&AZ,z)) YL[k][x][c++]=(unsigned char)y; }
        NY[k][x]=c; if(c) vx[nvx++]=x;
    }
    if(nvx<need) return 0;
    for(int q=0;q<nvx;q++){
        int x=vx[q]; if(x>xhi) break;
        if(nvx-q-1<need-1) break;
        for(int c=0;c<NY[k][x];c++){
            if(k==1 && PROG) fprintf(stderr,"progress y1=%d/%d nodes=%lld\n",YL[k][x][c],P,nodes);
            if(try_point(k,x,YL[k][x][c])) return 1;
        }
    }
    return 0;
}

int main(int argc,char**argv){
    if(argc<4){ fprintf(stderr,"usage: g3 L p girth [all]\n"); return 2; }
    L=atoi(argv[1]); P=atoi(argv[2]); G=atoi(argv[3]); ALL=(argc>4);
    if(P>64*NW || L>60){ fprintf(stderr,"too big\n"); return 2; }
    bs_clear(&MASK); for(int i=0;i<P;i++) bs_set(&MASK,i);
    bs_clear(&NONUNIT_FORB);
    for(int v=1;v<P;v++) if(gcd(v,P)==1) bs_set(&NONUNIT_FORB,v);
    for(int v=1;v<P;v++) if(gcd(v,P)==1) for(int w=1;w<P;w++) if((long)v*w%P==1) INV[v]=w;
    if(getenv("NOCANON")) CANON=0;
    if(getenv("PROGRESS")) PROG=1;
    int composite=0; for(int v=2;v<P;v++) if(P%v==0) composite=1;
    int found=0;
    for(unitbranch=1; unitbranch>=0; unitbranch--){
        if(!unitbranch && !composite) break;
        if(!unitbranch && G>=10){
            /* branch N needs 3L(L-1) distinct nonzero non-unit differences */
            int nonunits=0; for(int v=1;v<P;v++) if(gcd(v,P)!=1) nonunits++;
            if(nonunits < 3*L*(L-1)){ fprintf(stderr,"branch N empty by counting (%d < %d)\n",nonunits,3*L*(L-1)); break; }
        }
        bs_clear(&FX);bs_clear(&FY);bs_clear(&FZ);bs_clear(&U);
        X[0]=Y[0]=Z[0]=0; bs_set(&FX,0); bs_set(&FY,0); bs_set(&FZ,0);
        if(G>=10){ bs_set(&U,0); if(P%2==0) bs_set(&U,P/2); }
        if(place(1) && !ALL){ found=1; break; }
    }
    if(ALL) printf("COUNT p=%d L=%d girth>=%d canonical_solutions=%lld nodes=%lld\n",P,L,G,nsol,nodes);
    else if(!found) printf("UNSAT p=%d L=%d girth>=%d nodes=%lld\n",P,L,G,nodes);
    else printf("nodes=%lld\n",nodes);
    return 0;
}
