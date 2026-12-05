/* dupcheck.c: read gen8 streams (files given as args; 32-byte header + uint64 codes), load all codes,
   sort, and report total, distinct and duplicate counts. Checks that a stratum's parts are disjoint and duplicate-free. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int cmp(const void*a,const void*b){uint64_t x=*(uint64_t*)a,y=*(uint64_t*)b;return x<y?-1:x>y;}
int main(int argc,char**argv){ size_t cap=100000000,n=0; uint64_t*v=malloc(cap*8);
  for(int i=1;i<argc;i++){ FILE*f=fopen(argv[i],"rb"); char h[32]; if(fread(h,1,32,f)!=32){fprintf(stderr,"bad %s\n",argv[i]);return 1;}
    size_t before=n; while(1){ if(n==cap){cap*=2;v=realloc(v,cap*8);} size_t r=fread(v+n,8,cap-n,f); if(!r)break; n+=r; }
    fclose(f); fprintf(stderr,"%s: %zu codes\n",argv[i],n-before); }
  qsort(v,n,8,cmp); size_t d=0; for(size_t i=1;i<n;i++) if(v[i]==v[i-1]) d++;
  printf("total=%zu distinct=%zu duplicates=%zu\n",n,n-d,d); return d?3:0; }
