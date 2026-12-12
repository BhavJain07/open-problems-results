/* ds.h -- bitset graph routines for doubly saturated R(3,t) checks (n <= 128). */
#ifndef DS_H
#define DS_H
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef MAXN
#define MAXN 128
#endif
#define W ((MAXN+63)/64)
typedef struct { uint64_t w[W]; } bs;

static inline void bs_clear(bs *a){ memset(a,0,sizeof(bs)); }
static inline void bs_set(bs *a,int i){ a->w[i>>6] |= (1ULL<<(i&63)); }
static inline void bs_reset(bs *a,int i){ a->w[i>>6] &= ~(1ULL<<(i&63)); }
static inline int  bs_get(const bs *a,int i){ return (a->w[i>>6]>>(i&63))&1; }
static inline int  bs_count(const bs *a){ int c=0; for(int k=0;k<W;k++) c+=__builtin_popcountll(a->w[k]); return c; }
static inline int  bs_empty(const bs *a){ for(int k=0;k<W;k++) if(a->w[k]) return 0; return 1; }
static inline bs bs_and(bs a,bs b){ for(int k=0;k<W;k++) a.w[k]&=b.w[k]; return a; }
static inline bs bs_or(bs a,bs b){ for(int k=0;k<W;k++) a.w[k]|=b.w[k]; return a; }
static inline bs bs_andnot(bs a,bs b){ for(int k=0;k<W;k++) a.w[k]&=~b.w[k]; return a; }
static inline int bs_first(const bs *a){ for(int k=0;k<W;k++) if(a->w[k]) return k*64+__builtin_ctzll(a->w[k]); return -1; }
static inline bs bs_full(int n){ bs a; bs_clear(&a); for(int i=0;i<n;i++) bs_set(&a,i); return a; }

typedef struct {
  int n;
  bs adj[MAXN];
} graph;

/* ---- maximum independent set: Tomita-style colouring bound on the complement ---- */
/* In G, an independent set = clique of complement. Colour classes for the bound are
   cliques of G (pairwise adjacent sets), greedily built. */
static int mis_best;
static int mis_target;     /* stop as soon as best >= target (if target>0) */
static int mis_cur[MAXN], mis_sol[MAXN];
static long long mis_nodes;

static void mis_expand(const graph *g, int depth, bs P){
  int order[MAXN], col[MAXN], cnt=0;
  /* greedy partition of P into cliques of G */
  bs U = P; int c=0;
  while(!bs_empty(&U)){
    c++;
    bs Q = U;            /* candidates that are adjacent (in G) to all in current class */
    while(!bs_empty(&Q)){
      int v = bs_first(&Q);
      bs_reset(&Q,v); bs_reset(&U,v);
      Q = bs_and(Q, g->adj[v]);
      order[cnt]=v; col[cnt]=c; cnt++;
    }
  }
  for(int i=cnt-1;i>=0;i--){
    if(depth + col[i] <= mis_best) return;
    int v = order[i];
    mis_nodes++;
    mis_cur[depth]=v;
    bs NP = bs_andnot(P, g->adj[v]); bs_reset(&NP,v);
    if(bs_empty(&NP)){
      if(depth+1 > mis_best){ mis_best=depth+1; memcpy(mis_sol,mis_cur,sizeof(int)*(depth+1)); }
    } else mis_expand(g, depth+1, NP);
    if(mis_target>0 && mis_best>=mis_target) return;
    bs_reset(&P,v);
  }
}
/* alpha of G[P]; if target>0, may stop early once >= target */
static int mis_of(const graph *g, bs P, int target){
  mis_best=0; mis_target=target;
  if(bs_empty(&P)) return 0;
  mis_expand(g,0,P);
  return mis_best;
}

static int triangle_free(const graph *g, int *wu, int *wv){
  for(int u=0;u<g->n;u++) for(int v=u+1;v<g->n;v++) if(bs_get(&g->adj[u],v)){
    bs c=bs_and(g->adj[u],g->adj[v]); if(!bs_empty(&c)){ *wu=u;*wv=v; return 0; }
  }
  return 1;
}
static int max_tf(const graph *g, int *wu, int *wv){ /* every non-edge has a common neighbour */
  for(int u=0;u<g->n;u++) for(int v=u+1;v<g->n;v++) if(!bs_get(&g->adj[u],v)){
    bs c=bs_and(g->adj[u],g->adj[v]); if(bs_empty(&c)){ *wu=u;*wv=v; return 0; }
  }
  return 1;
}
/* deleting edge uv creates independent t-set iff alpha(G - N[u] - N[v]) >= t-2 */
static int edge_critical(const graph *g, int u, int v, int t, int *wit){
  bs C = bs_full(g->n);
  C = bs_andnot(C, g->adj[u]); C = bs_andnot(C, g->adj[v]);
  bs_reset(&C,u); bs_reset(&C,v);
  int a = mis_of(g,C,t-2);
  if(a>=t-2 && wit){ wit[0]=u; wit[1]=v; for(int i=0;i<t-2;i++) wit[2+i]=mis_sol[i]; }
  return a>=t-2;
}
#endif
