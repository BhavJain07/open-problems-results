// Enumerate doubled patterns with v variables and multiplicity profile (all 2, or all 2 plus one 3),
// canonical (variables named in order of first occurrence). Discard pattern p if
//  (R1) some set S of <=3 variables has a nice restriction (every X in S has two occurrences
//       with only S-variables strictly between them), or
//  (R2) some proper factor of p is a doubled pattern with fewer variables than p.
// (R3: proper factor that is a doubled pattern with v variables -- reported separately.)
// Print survivors.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int v, L, three; int p[64]; int cnt[16]; long long total=0, surv=0;
int nice_restr(int S){ // S bitmask
  for(int X=0;X<v;X++) if(S>>X&1){
    int ok=0; int last=-1;
    for(int i=0;i<L;i++){
      if(p[i]==X){ if(last>=0){ // check between last and i
          int good=1; for(int j=last+1;j<i;j++) if(!(S>>p[j]&1)){good=0;break;}
          if(good){ok=1;break;} }
        last=i; }
    }
    if(!ok) return 0;
  }
  return 1;
}
int factor_doubled(int *nv){ // smallest #vars of a proper factor that is doubled; 0 if none
  int best=0;
  for(int a=0;a<L;a++){ int c[16]={0}; 
    for(int b=a;b<L;b++){ c[p[b]]++; if(b-a+1==L) break;
      int ok=1,n=0; for(int X=0;X<v;X++){ if(c[X]==1){ok=0;break;} if(c[X]) n++; }
      if(ok && n>0){ if(!best||n<best) best=n; }
    }
  }
  return best;
}
void out(void){
  total++;
  for(int S=1;S<(1<<v);S++){ if(__builtin_popcount(S)>3) continue; if(nice_restr(S)) return; }
  int fd=factor_doubled(NULL);
  if(fd && fd<v) return;
  surv++;
  for(int i=0;i<L;i++) putchar('A'+p[i]);
  printf(fd==v?" R3\n":"\n");
}
int maxk[16];
void rec(int pos,int used){
  if(pos==L){ for(int X=0;X<v;X++) if(cnt[X]!=maxk[X]) return; out(); return; }
  for(int X=0;X<=used && X<v;X++){
    if(cnt[X]>=maxk[X]) continue;
    p[pos]=X; cnt[X]++; rec(pos+1, X==used?used+1:used); cnt[X]--;
  }
}
int main(int argc,char**argv){
  v=atoi(argv[1]); three=atoi(argv[2]); // three: -1 none, else index (in first-occurrence order) of the variable with multiplicity 3
  for(int X=0;X<v;X++) maxk[X]=2;
  if(three>=0) maxk[three]=3;
  L=2*v+(three>=0);
  rec(0,0);
  fprintf(stderr,"v=%d three=%d total=%lld survivors=%lld\n",v,three,total,surv);
}
