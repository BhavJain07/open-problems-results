/* libmis: ctypes helper. find_indep(n, adj[n*n], target, out): if target>0 returns a
   size>=target independent set if one exists (else alpha); target<=0 returns alpha. */
#include "ds.h"
int find_indep(int n, const unsigned char *A, int target, int *out){
  graph g; g.n=n;
  for(int i=0;i<n;i++){ bs_clear(&g.adj[i]); for(int j=0;j<n;j++) if(A[i*n+j]) bs_set(&g.adj[i],j); }
  int a=mis_of(&g,bs_full(n),target);
  for(int i=0;i<a;i++) out[i]=mis_sol[i];
  return a;
}
/* same but restricted to vertex subset mask[n] */
int find_indep_in(int n, const unsigned char *A, const unsigned char *mask, int target, int *out){
  graph g; g.n=n; bs P; bs_clear(&P);
  for(int i=0;i<n;i++){ bs_clear(&g.adj[i]); if(mask[i]) bs_set(&P,i); for(int j=0;j<n;j++) if(A[i*n+j]) bs_set(&g.adj[i],j); }
  int a=mis_of(&g,P,target);
  for(int i=0;i<a;i++) out[i]=mis_sol[i];
  return a;
}
