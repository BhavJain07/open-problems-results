/*
 * brute.c -- symmetry-free reference search (for cross-checking g3/g4).
 * Normalises only row 0 and column 0 to zero (always sound), fills the
 * remaining entries column by column, and after each column checks
 * Fossorier's condition directly: for every k in 2..g/2-1 and all
 * sequences rows r_1..r_k, cols c_1..c_k with r_t != r_{t+1},
 * c_t != c_{t+1} (cyclically), sum_t e[r_t][c_t] - e[r_t][c_{t+1}] != 0 mod p.
 * Only sequences containing the newest column are checked.
 * Usage: brute J L p girth [count]
 */
#include <stdio.h>
#include <stdlib.h>
static int J,L,P,G,COUNT; static int E[8][64]; static long long nsol=0;
static int R[8],C[8];
static int K, last;
static int rec(int t,int hasLast){ /* choose R[t],C[t] */
    if(t==K){
        if(!hasLast) return 0;
        if(R[K-1]==R[0]||C[K-1]==C[0]) return 0;
        long s=0; for(int i=0;i<K;i++) s+=E[R[i]][C[i]]-E[R[i]][C[(i+1)%K]];
        s%=P; if(s<0) s+=P; return s==0;
    }
    for(int r=0;r<J;r++){ if(t>0&&r==R[t-1]) continue; R[t]=r;
        for(int c=0;c<=last;c++){ if(t>0&&c==C[t-1]) continue; C[t]=c;
            if(rec(t+1,hasLast||c==last)) return 1; } }
    return 0;
}
static int bad(int col){ last=col; for(K=2;2*K<G;K++) if(rec(0,0)) return 1; return 0; }
static int fill(int col,int row){
    if(col==L){ nsol++; if(nsol==1){ printf("SAT p=%d\n",P); for(int i=0;i<J;i++){for(int j=0;j<L;j++)printf(" %d",E[i][j]);printf("\n");} } return !COUNT; }
    if(row==J){ if(bad(col)) return 0; return fill(col+1,1); }
    for(int v=0;v<P;v++){ E[row][col]=v; if(fill(col,row+1)) return 1; }
    return 0;
}
int main(int c,char**v){ J=atoi(v[1]);L=atoi(v[2]);P=atoi(v[3]);G=atoi(v[4]);COUNT=c>5;
    for(int i=0;i<J;i++)E[i][0]=0; for(int j=0;j<L;j++)E[0][j]=0;
    /* column 0 is all zero: check it trivially, start at column 1 */
    int r=fill(1,1);
    if(COUNT) printf("COUNT p=%d normalized_solutions=%lld\n",P,nsol);
    else if(!r) printf("UNSAT p=%d\n",P);
    return 0; }
