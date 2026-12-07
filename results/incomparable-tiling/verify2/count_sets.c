/* prototype: count antichains of box types with volume sum = W*H*D */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#define MAXT 400
int W,H,D,NT; int ta[MAXT],tb[MAXT],tc[MAXT],tv[MAXT];
uint64_t cmpm[MAXT][7]; int NW;
static int fits(int a,int b,int c,int x,int y,int z){int p[6][3]={{a,b,c},{a,c,b},{b,a,c},{b,c,a},{c,a,b},{c,b,a}};for(int i=0;i<6;i++)if(p[i][0]<=x&&p[i][1]<=y&&p[i][2]<=z)return 1;return 0;}
long long leaves=0,nodes=0; int hist[64];
int depth=0;
void dfs(int start,long R,uint64_t*allow){
  nodes++;
  if(R==0){leaves++;hist[depth]++;return;}
  /* bound */
  long s=0; for(int j=start;j<NT;j++) if((allow[j>>6]>>(j&63))&1) s+=tv[j];
  if(s<R) return;
  for(int j=start;j<NT;j++){ if(!((allow[j>>6]>>(j&63))&1)) continue; if(tv[j]>R) continue;
    uint64_t na[7]; for(int w=0;w<NW;w++) na[w]=allow[w]&~cmpm[j][w];
    depth++; dfs(j+1,R-tv[j],na); depth--; }
}
int main(int argc,char**argv){W=atoi(argv[1]);H=atoi(argv[2]);D=atoi(argv[3]);
  int M=W>H?W:H; if(D>M)M=D; int sb[3]={W,H,D}; /* sort */
  for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)if(sb[j]<sb[i]){int t=sb[i];sb[i]=sb[j];sb[j]=t;}
  NT=0; for(int a=1;a<=M;a++)for(int b=a;b<=M;b++)for(int c=b;c<=M;c++){ if(!fits(a,b,c,W,H,D))continue; if(a==sb[0]&&b==sb[1]&&c==sb[2])continue; ta[NT]=a;tb[NT]=b;tc[NT]=c;tv[NT]=a*b*c;NT++;}
  /* sort by vol desc */
  for(int i=0;i<NT;i++)for(int j=i+1;j<NT;j++)if(tv[j]>tv[i]){int t;t=ta[i];ta[i]=ta[j];ta[j]=t;t=tb[i];tb[i]=tb[j];tb[j]=t;t=tc[i];tc[i]=tc[j];tc[j]=t;t=tv[i];tv[i]=tv[j];tv[j]=t;}
  NW=(NT+63)/64;
  for(int i=0;i<NT;i++)for(int j=0;j<NT;j++) if(fits(ta[i],tb[i],tc[i],ta[j],tb[j],tc[j])||fits(ta[j],tb[j],tc[j],ta[i],tb[i],tc[i])) cmpm[i][j>>6]|=1ULL<<(j&63);
  uint64_t all[7]={0}; for(int j=0;j<NT;j++) all[j>>6]|=1ULL<<(j&63);
  dfs(0,(long)W*H*D,all);
  printf("box %dx%dx%d types=%d nodes=%lld sets=%lld\n",W,H,D,NT,nodes,leaves);
  for(int k=0;k<64;k++) if(hist[k]) printf(" k=%d: %d\n",k,hist[k]);
}
