// Heuristic + exact search for two-defective adaptive quantitative group testing.
// State: disjoint union of complete bipartite graphs K_{n_i,m_i} (n_i>=m_i>=1),
// unit edges (1:1) stripped and counted (Lemma 2.2 of arXiv 2609.38489).
// A cut chooses (a_i,b_i) per component; children:
//   o2 = U K_{a,b},  o0 = U K_{n-a,m-b},  o1 = U (K_{a,m-b} + K_{n-a,b}).
#include <cstdio>
#include <cstring>
#include <cmath>
#include <cassert>
#include <vector>
#include <string>
#include <algorithm>
#include <unordered_map>
#include <unordered_set>
#include <functional>
#include <chrono>
#include <iostream>
#include <sstream>
using namespace std;
typedef long long ll;
struct Cm { int n, m; };
static inline bool cmpC(const Cm&x,const Cm&y){ return x.n!=y.n? x.n>y.n : x.m>y.m; }
struct St { vector<Cm> c; ll u=0; };

ll P3[16];
vector<ll> PN[16]; // prefix sums of N(k), size 2^k+1
int TAB[11][700]; // TAB[k][m] = n(k,m) exact for k<=8 (0 = none); -1 unknown
int MAXM[11];

void initN(){
  P3[0]=1; for(int i=1;i<16;i++) P3[i]=P3[i-1]*3;
  for(int k=0;k<=11;k++){
    vector<ll> v;
    if(k==0) v={1};
    else {
      v.push_back(1LL<<k);
      for(int j=1;j<=k;j++){ ll s=0; ll bin=1; // V_k(j)=sum_{i>=j} C(k,i)
        vector<ll> C(k+1); C[0]=1; for(int i=1;i<=k;i++) C[i]=C[i-1]*(k-i+1)/i;
        for(int i=j;i<=k;i++) s+=C[i]; (void)bin;
        for(ll r=0;r<(1LL<<(j-1));r++) v.push_back(s);
      }
    }
    sort(v.rbegin(),v.rend());
    PN[k].assign(v.size()+1,0); for(size_t i=0;i<v.size();i++) PN[k][i+1]=PN[k][i]+v[i];
    assert(PN[k].back()==P3[k]);
  }
}
static inline ll pn(int k, ll t){ if(t>=(ll)PN[k].size()) return P3[k]; return PN[k][t]; }

// ---- canonical form
St canon(const vector<Cm>& in, ll u0=0){
  St s; s.u=u0;
  for(auto x: in){ int n=x.n,m=x.m; if(n<m) swap(n,m); if(m<=0) continue; if(n==1&&m==1){s.u++;continue;} s.c.push_back({n,m}); }
  sort(s.c.begin(),s.c.end(),cmpC); return s;
}
vector<Cm> parseState(const string& s){ vector<Cm> v; stringstream ss(s); string tok; while(getline(ss,tok,',')){ int a,b; if(sscanf(tok.c_str(),"%d:%d",&a,&b)==2) v.push_back({a,b}); } return v; }
ll mass(const vector<Cm>& c){ ll s=0; for(auto&x:c) s+=(ll)x.n*x.m; return s; }
string key(const vector<Cm>& c){ string k; k.reserve(c.size()*4); for(auto&x:c){ k.push_back((char)(x.n&255)); k.push_back((char)(x.n>>8)); k.push_back((char)(x.m&255)); k.push_back((char)(x.m>>8)); } return k; }
string show(const vector<Cm>& c, ll u=0){ string s; for(size_t i=0;i<c.size();i++){ if(i) s+=","; s+=to_string(c[i].n)+":"+to_string(c[i].m);} if(u){ if(!c.empty()) s+=","; s+="1:1x"+to_string(u);} if(s.empty()) s="0:0"; return s; }

// majorization check: Phi (m copies of n per comp, plus u ones) <=_w N(k)
bool majOK(const vector<Cm>& c, ll u, int k){
  // comps sorted by n desc already
  ll t=0, P=0;
  for(auto&x:c){ ll t0=t; t+=x.m; P+= (ll)x.n*x.m; // check endpoints of run
    if(P>pn(k,t)) return false; (void)t0; }
  t+=u; P+=u; if(P>pn(k,t)) return false;
  return true;
}
// max ratio over run endpoints
double majRatio(const vector<Cm>& c, ll u, int k){
  ll t=0,P=0; double r=0;
  for(auto&x:c){ t+=x.m; P+=(ll)x.n*x.m; r=max(r,(double)P/pn(k,t)); }
  t+=u; P+=u; r=max(r,(double)P/pn(k,t)); return r;
}
// star forest embedding into distinct N(k) rows (sufficient)
bool starEmbed(const vector<Cm>& c, ll u, int k){
  for(auto&x:c) if(x.m!=1) return false;
  // widths desc vs N(k) desc
  ll i=0; for(auto&x:c){ if(i>=(ll)PN[k].size()-1) return false; if(x.n> PN[k][i+1]-PN[k][i]) return false; i++; }
  // units: remaining rows each >=1; need count
  if(i+u > (ll)PN[k].size()-1) return false;
  return true;
}

// single-component knowledge: 1 yes, 0 no, -1 unknown
int K9pos(int n,int m){ return (n<=112&&m<=80); }
int single(int n,int m,int k){
  if(n<m) swap(n,m);
  if(m==0) return 1; if(n==1&&m==1) return 1;
  if(k<0) return 0;
  if((ll)n*m>P3[k]) return 0;
  if(k<=8){ if(m>MAXM[k]) return 0; return TAB[k][m]>=n; }
  if(m<=6 && TAB[k][m]>0) return TAB[k][m]>=n;
  if(k==9){
    if(m>=95) return 0; if(m>=81&&m<=92&&n+m>=193) return 0; if(m==93&&n>=97) return 0; if(m==94&&n>=96) return 0;
    if(K9pos(n,m)) return 1;
    return -1;
  }
  if(k>=11) return -1;
  return -1;
}
// estimated frontier n(k,m) for heuristic ratios
double estN(int k,int m){
  if(k<=8){ if(m>MAXM[k]) return 0.9*m; return TAB[k][m]; }
  if(m<=6 && TAB[k][m]>0) return TAB[k][m];
  // scale from k-1 by sqrt(3)
  double s=sqrt(3.0); double mm=m/s; int lo=(int)floor(mm); double fr=mm-lo;
  double a=estN(k-1,max(lo,1)), b=estN(k-1,lo+1);
  double v=s*((1-fr)*a+fr*b);
  v=max(v,(double)m*0.0);
  return v;
}


// ---- memo
struct Ent { signed char yes=99, no=-1; int failEff[12]={0}; };
unordered_map<string,Ent> memo;
struct Cut { vector<Cm> a; }; // a[i] = (a_i,b_i) for comp i
// recorded positive cuts for certificate: key+k -> cut (on canonical comps)
unordered_map<string, vector<Cm>> poscut; // key "k|state"
string pk(const vector<Cm>&c,int k){ return to_string(k)+"|"+key(c); }


unordered_set<unsigned long long> negCache[12];
unsigned long long hkey(const string& s){ unsigned long long h=1469598103934665603ULL; for(unsigned char c: s){ h^=c; h*=1099511628211ULL; } return h; }
bool negHit(const vector<Cm>& c,int k){ for(int j=k;j<=11;j++){ if(negCache[j].empty()) continue; if(negCache[j].count(hkey(key(c)))) return true; } return false; }
void loadVerdicts(const char* f){
  FILE* F=fopen(f,"r"); if(!F){ printf("no verdict file\n"); return; }
  static char buf[1<<16]; long ny=0,nn=0;
  while(fgets(buf,sizeof buf,F)){
    char y; char st[1<<14]; int k; char cut[1<<14];
    if(sscanf(buf,"%c %s %d %s",&y,st,&k,cut)<3) continue;
    vector<Cm> comps=parseState(st);
    if(y=='N'){ St S=canon(comps); if(mass(S.c)+S.u<=P3[k]) { negCache[k].insert(hkey(key(S.c))); nn++; } }
    else {
      string cs(cut); string cl; // strip decorations like ":NOTFAST-ADDED"
      { stringstream ss(cs); string tok; bool first=true; while(getline(ss,tok,',')){ int a,b; if(sscanf(tok.c_str(),"%d:%d",&a,&b)!=2) { a=-1;b=-1; } if(!first) cl+=","; first=false; cl+=to_string(a)+":"+to_string(b);} }
      vector<Cm> cv=parseState(cl);
      if(cv.size()!=comps.size()) continue;
      vector<pair<Cm,Cm>> pr;
      for(size_t i=0;i<comps.size();i++){ Cm c=comps[i],a=cv[i]; if(c.n<c.m){swap(c.n,c.m);swap(a.n,a.m);} if(c.m==0||(c.n==1&&c.m==1)) continue; pr.push_back({c,a}); }
      sort(pr.begin(),pr.end(),[](const pair<Cm,Cm>&x,const pair<Cm,Cm>&y){ return cmpC(x.first,y.first); });
      vector<Cm> R,A; for(auto&q:pr){R.push_back(q.first);A.push_back(q.second);}
      string K=pk(R,k); if(!poscut.count(K)) { poscut[K]=A; auto&e=memo[key(R)]; if(e.yes>k) e.yes=k; ny++; }
    }
  }
  fclose(F); printf("verdicts loaded: yes %ld no %ld\n",ny,nn); fflush(stdout);
}


int useNeg=1; ll nodes=0; int EXH=3; double timeLimit=1e18; chrono::steady_clock::time_point T0;
int beamAt[12]={0,0,0,0,30,20,12,8,6,5,4,3};
bool timeUp(){ return chrono::duration<double>(chrono::steady_clock::now()-T0).count()>timeLimit; }

int solveS(const vector<Cm>& c, ll u, int k, int eff);

struct Children { St g2,g0,g1; };
Children applyCut(const vector<Cm>& c, const vector<Cm>& ab, ll u){
  vector<Cm> v2,v0,v1;
  for(size_t i=0;i<c.size();i++){ int n=c[i].n,m=c[i].m,a=ab[i].n,b=ab[i].m;
    v2.push_back({a,b}); v0.push_back({n-a,m-b}); v1.push_back({a,m-b}); v1.push_back({n-a,b}); }
  Children ch; ch.g2=canon(v2); ch.g0=canon(v0); ch.g1=canon(v1);
  (void)u; return ch;
}
// quick checks: 0 no, 1 yes, -1 unknown
int quick(const vector<Cm>& c, ll u, int k){
  ll M=mass(c);
  if(M+u>P3[k]) return 0;
  if(c.empty()) return 1;
  if(k==0) return 0;
  if(!majOK(c,u,k)) return 0;
  for(auto&x:c){ int s=single(x.n,x.m,k); if(s==0) return 0; }
  if(c.size()==1){ int s=single(c[0].n,c[0].m,k); if(s>=0) return s; }
  if(starEmbed(c,u,k)) return 1;
  auto it=memo.find(key(c)); if(it!=memo.end()){ if(it->second.yes<=k) return 1; if(it->second.no>=k) return 0; }
  if(useNeg && negHit(c,k)) return 0;
  return -1;
}
int hmode=1; double thExp=0.6, srW=0.8;
double hscore(const vector<Cm>& c, ll u, int k){
  if(c.empty()) return (double)u/P3[k];
  double r=(double)(mass(c)+u)/P3[k];
  r=max(r, majRatio(c,u,k));
  double sr=0; for(auto&x:c){ double e=estN(k,x.m); double q= e>0? x.n/e : 9; sr=max(sr,q); }
  if(hmode==0){ double comb = max(r*1.0, sr); if(c.size()>1) comb = max(comb, 0.55*sr + 0.6*r); return comb; }
  // effective number of components (mass weighted), capacity model theta(c)
  double S1=0,S2=0; for(auto&x:c){ double mu=(double)x.n*x.m; S1+=mu; S2+=mu*mu; } S1+=u; S2+=(double)u;
  double ce = S2>0? S1*S1/S2 : 1; double th = 1.0 - 0.54/pow(ce,thExp);
  double rr=(double)(mass(c)+u)/P3[k];
  return max(max(srW*sr, rr/th), majRatio(c,u,k));
}

// enumerate cuts
struct Cand { vector<Cm> ab; double sc; Children ch; };
void enumCuts(const vector<Cm>& c, ll u, int k, vector<Cand>& out, size_t cap, bool exhaustive){
  int j=k-1; ll capM=P3[j];
  size_t C=c.size();
  // per-component options
  vector<vector<Cm>> opts(C);
  for(size_t i=0;i<C;i++){ int n=c[i].n,m=c[i].m;
    for(int a=0;a<=n;a++) for(int b=0;b<=m;b++){
      if((ll)a*b>capM || (ll)(n-a)*(m-b)>capM || (ll)a*(m-b)+(ll)(n-a)*b>capM) continue;
      if(single(a,b,j)==0||single(n-a,m-b,j)==0||single(a,m-b,j)==0||single(n-a,b,j)==0) continue;
      if(n==m && b>a) continue; // square symmetry
      opts[i].push_back({a,b});
    }
    if(opts[i].empty()) return;
  }
  // equal components: enforce nondecreasing option index
  vector<int> idx(C,0); vector<ll> m2(C+1,0),m0(C+1,0),m1(C+1,0);
  size_t visited=0; size_t visitCap = exhaustive? (size_t)4e9 : cap*400;
  // DFS
  function<void(size_t,int)> rec = [&](size_t i,int minIdx){
    if(visited>visitCap) return;
    if((visited&1023)==0 && timeUp()) { visited=visitCap+1; return; }
    if(i==C){ visited++;
      vector<Cm> ab(C); for(size_t t=0;t<C;t++) ab[t]=opts[t][idx[t]];
      Children ch=applyCut(c,ab,u);
      // unit placement: units can be placed anywhere (lemma 2.2), so only total mass matters: check later
      int q2=quick(ch.g2.c,0,j), q0=quick(ch.g0.c,0,j), q1=quick(ch.g1.c,0,j);
      if(q2==0||q0==0||q1==0) return;
      ll tot = mass(ch.g2.c)+ch.g2.u + mass(ch.g0.c)+ch.g0.u + mass(ch.g1.c)+ch.g1.u;
      (void)tot;
      Cand cd; cd.ab=ab; cd.ch=ch;
      cd.sc = max(max(hscore(ch.g2.c,ch.g2.u,j),hscore(ch.g0.c,ch.g0.u,j)),hscore(ch.g1.c,ch.g1.u,j));
      out.push_back(cd);
      if(!exhaustive && out.size()>cap*4){ // keep best cap
        nth_element(out.begin(),out.begin()+cap,out.end(),[](const Cand&x,const Cand&y){return x.sc<y.sc;});
        out.resize(cap);
      }
      return;
    }
    int st = (i>0 && c[i].n==c[i-1].n && c[i].m==c[i-1].m)? minIdx:0;
    for(int t=st;t<(int)opts[i].size();t++){
      Cm o=opts[i][t]; int n=c[i].n,m=c[i].m;
      ll a2=m2[i]+(ll)o.n*o.m, a0=m0[i]+(ll)(n-o.n)*(m-o.m), a1=m1[i]+(ll)o.n*(m-o.m)+(ll)(n-o.n)*o.m;
      if(a2>capM||a0>capM||a1>capM) continue;
      m2[i+1]=a2;m0[i+1]=a0;m1[i+1]=a1; idx[i]=t;
      rec(i+1,t);
      if(visited>visitCap) return;
    }
  };
  rec(0,0);
  (void)u;
}


int BEAMW=60; int OPTCAP=400; int useMajBeam=1;
double childScore(const St& ch,int j){ int q=quick(ch.c,0,j); if(q==1) return 0.0; if(q==0) return 99; if(mass(ch.c)+ch.u>P3[j]) return 99; return hscore(ch.c,ch.u,j); }
void enumBeam(const vector<Cm>& c, int k, vector<Cand>& out, size_t B){
  int j=k-1; ll capM=P3[j]; size_t C=c.size();
  vector<vector<Cm>> opts(C);
  for(size_t i=0;i<C;i++){ int n=c[i].n,m=c[i].m;
    vector<pair<double,Cm>> o;
    for(int a=0;a<=n;a++) for(int b=0;b<=m;b++){
      if((ll)a*b>capM || (ll)(n-a)*(m-b)>capM || (ll)a*(m-b)+(ll)(n-a)*b>capM) continue;
      if(single(a,b,j)==0||single(n-a,m-b,j)==0||single(a,m-b,j)==0||single(n-a,b,j)==0) continue;
      if(n==m && b>a) continue;
      // local score: piece masses relative to capacity, balanced
      double x2=(double)a*b, x0=(double)(n-a)*(m-b), x1=(double)a*(m-b)+(double)(n-a)*b;
      double sc=max(max(x2,x0),x1*0.8)/(double)(n*(ll)m);
      o.push_back({sc,{a,b}});
    }
    if(o.empty()) return;
    sort(o.begin(),o.end(),[](const pair<double,Cm>&x,const pair<double,Cm>&y){return x.first<y.first;});
    if((int)o.size()>OPTCAP) o.resize(OPTCAP);
    for(auto&q:o) opts[i].push_back(q.second);
  }
  struct Part { vector<Cm> ab; ll m2,m0,m1; double sc; };
  vector<Part> beam(1); beam[0].m2=beam[0].m0=beam[0].m1=0; beam[0].sc=0;
  // remaining mass for normalisation
  for(size_t i=0;i<C;i++){
    vector<Part> nb; nb.reserve(beam.size()*opts[i].size());
    int n=c[i].n,m=c[i].m;
    for(auto& P: beam) for(auto& o: opts[i]){
      ll a2=P.m2+(ll)o.n*o.m, a0=P.m0+(ll)(n-o.n)*(m-o.m), a1=P.m1+(ll)o.n*(m-o.m)+(ll)(n-o.n)*o.m;
      if(a2>capM||a0>capM||a1>capM) continue;
      Part q; q.ab=P.ab; q.ab.push_back(o); q.m2=a2;q.m0=a0;q.m1=a1;
      q.sc=max(max((double)a2,(double)a0),(double)a1)/capM + 1e-3*((double)a2+a0+a1)/capM;
      if(useMajBeam){ // partial majorization ratios of the three partial children
        vector<Cm> v2,v0,v1; for(size_t t=0;t<=i;t++){ const Cm& o2 = (t==i)? o : P.ab[t]; int nn=c[t].n, mm=c[t].m;
          v2.push_back({o2.n,o2.m}); v0.push_back({nn-o2.n,mm-o2.m}); v1.push_back({o2.n,mm-o2.m}); v1.push_back({nn-o2.n,o2.m}); }
        St s2=canon(v2), s0=canon(v0), s1=canon(v1);
        double r=max(max(majRatio(s2.c,s2.u,j),majRatio(s0.c,s0.u,j)),majRatio(s1.c,s1.u,j));
        if(r>1.0) continue;
        double sr=0; for(St* z: {&s2,&s0,&s1}) for(auto&x: z->c){ int sg=single(x.n,x.m,j); if(sg==0){ sr=99; break;} if(sg==1) continue; double e=estN(j,x.m); sr=max(sr, e>0? x.n/e:9); }
        if(sr>=99) continue;
        if(hmode==0) q.sc = max(q.sc, max(r, 0.9*sr));
        else { double h2=childScore(s2,j), h0=childScore(s0,j), h1=childScore(s1,j); if(h2>=99||h0>=99||h1>=99) continue; q.sc = max(max(h2,h0),h1) + 0.01*(h2+h0+h1); }
      }
      nb.push_back(q);
    }
    size_t W = (i+1==C)? (size_t)max<size_t>(B*8,(size_t)BEAMW) : (size_t)BEAMW;
    if(nb.size()>W){ nth_element(nb.begin(),nb.begin()+W,nb.end(),[](const Part&x,const Part&y){return x.sc<y.sc;}); nb.resize(W); }
    beam.swap(nb); if(beam.empty()) return;
  }
  unordered_set<string> seen;
  for(auto& P: beam){
    Children ch=applyCut(c,P.ab,0);
    double s2=childScore(ch.g2,j), s0=childScore(ch.g0,j), s1=childScore(ch.g1,j);
    if(s2>=99||s0>=99||s1>=99) continue;
    string dk=key(ch.g1.c)+"|"+(key(ch.g2.c)<key(ch.g0.c)? key(ch.g2.c)+"|"+key(ch.g0.c) : key(ch.g0.c)+"|"+key(ch.g2.c));
    if(!seen.insert(dk).second) continue;
    Cand cd; cd.ab=P.ab; cd.ch=ch; cd.sc=max(max(s2,s0),s1)+0.01*(s2+s0+s1);
    out.push_back(cd);
  }
}

// units: total units u must be distributed; by Lemma 2.2 solvable(R + u) iff solvable(R) && mass(R)+u<=3^k.
// So solveS works on R and checks u by mass.
int solveR(const vector<Cm>& c, int k, int eff);
int solveS(const vector<Cm>& c, ll u, int k, int eff){
  if(mass(c)+u>P3[k]) return 0;
  return solveR(c,k,eff);
}
int solveR(const vector<Cm>& c, int k, int eff){
  nodes++;
  int q=quick(c,0,k); if(q>=0) { if(q==1 && !c.empty()){ auto&e=memo[key(c)]; if(e.yes>k) e.yes=k; } return q; }
  string K=key(c); Ent& e0=memo[K];
  if(e0.failEff[k]>=eff) return -1;
  if(timeUp()) return -1;
  bool exh = (k<=EXH);
  int j=k-1;
  vector<Cand> cands;
  size_t B = exh? 0 : (size_t)max(1, beamAt[k]*eff);
  if(exh) enumCuts(c,0,k,cands,0,true); else enumBeam(c,k,cands,B);
  sort(cands.begin(),cands.end(),[](const Cand&x,const Cand&y){return x.sc<y.sc;});
  if(!exh && cands.size()>B) cands.resize(B);
  bool anyUnknown=false;
  for(auto& cd: cands){
    // order children hardest first
    St* ch[3]={&cd.ch.g2,&cd.ch.g0,&cd.ch.g1};
    sort(ch,ch+3,[&](St*a,St*b){ return hscore(a->c,a->u,j)>hscore(b->c,b->u,j); });
    bool ok=true; bool unk=false;
    for(int t=0;t<3;t++){ int r=solveS(ch[t]->c,ch[t]->u,j,eff); if(r!=1){ ok=false; if(r<0) unk=true; break; } }
    if(ok){ Ent& e=memo[K]; if(e.yes>k) e.yes=k; poscut[pk(c,k)]=cd.ab; return 1; }
    if(unk) anyUnknown=true;
    if(timeUp()) return -1;
  }
  Ent& e=memo[K];
  if(exh && !anyUnknown){ if(e.no<k) e.no=k; return 0; }
  if(!timeUp() && e.failEff[k]<eff) e.failEff[k]=eff;
  return -1;
}


void loadTab(const char* f){
  memset(TAB,-1,sizeof TAB); for(int k=0;k<=10;k++) MAXM[k]=0;
  for(int k=0;k<=8;k++) for(int m=0;m<700;m++) TAB[k][m]=0;
  TAB[0][1]=1; MAXM[0]=1; // K_{1,1} trivially
  FILE* F=fopen(f,"r"); int k,m,n; while(fscanf(F,"%d %d %d",&k,&m,&n)==3){ TAB[k][m]=n; if(k<=8) MAXM[k]=max(MAXM[k],m); } fclose(F);
  for(int k=9;k<=10;k++) for(int m=0;m<700;m++) if(TAB[k][m]==-1) TAB[k][m]=0;
}

// print certificate tree (DFS) for a solved state; returns false if missing
bool printTree(FILE* out, const vector<Cm>& c, ll u, int k, int depth, unordered_set<string>& done){
  string ind(depth*2,' ');
  int q=quick(c,u,k);
  if(c.empty()){ fprintf(out,"%s%s @%d [units]\n",ind.c_str(),show(c,u).c_str(),k); return true; }
  string PK=pk(c,k);
  auto it=poscut.find(PK);
  if(it==poscut.end()){
    fprintf(out,"%s%s @%d [%s]\n",ind.c_str(),show(c,u).c_str(),k, q==1? (starEmbed(c,u,k)?"embedded":"lookup"):"MISSING");
    return q==1;
  }
  if(done.count(PK)){ fprintf(out,"%s%s @%d [see above]\n",ind.c_str(),show(c,u).c_str(),k); return true; }
  done.insert(PK);
  fprintf(out,"%s%s @%d --[%s]-->\n",ind.c_str(),show(c,u).c_str(),k,show(it->second).c_str());
  Children ch=applyCut(c,it->second,0);
  bool ok=true;
  ok&=printTree(out,ch.g2.c,ch.g2.u,k-1,depth+1,done);
  ok&=printTree(out,ch.g1.c,ch.g1.u,k-1,depth+1,done);
  ok&=printTree(out,ch.g0.c,ch.g0.u,k-1,depth+1,done);
  return ok;
}


// ---------------- hint tree (author's K_{192,136} tree) and threading ----------------
unordered_map<string, vector<Cm>> hint; // pk(R,k) -> cut aligned to canonical R
void loadHints(const char* f){
  FILE* F=fopen(f,"r"); if(!F){ printf("no hint file\n"); return; }
  char buf[1<<16]; int cnt=0;
  while(fgets(buf,sizeof buf,F)){
    string L(buf); if(L.find("-->")==string::npos) continue;
    size_t p0=L.find_first_not_of(' '); size_t at=L.find(" @"); size_t lb=L.find("--[",at); size_t rb=L.find("]-->",lb);
    string st=L.substr(p0,at-p0); int k=atoi(L.c_str()+at+2); string cs=L.substr(lb+3,rb-lb-3);
    vector<Cm> comps=parseState(st), cut=parseState(cs);
    if(comps.size()!=cut.size()){ printf("bad line %s",buf); continue; }
    vector<pair<Cm,Cm>> pr;
    for(size_t i=0;i<comps.size();i++){ Cm c=comps[i], a=cut[i]; if(c.n<c.m){ swap(c.n,c.m); swap(a.n,a.m);} if(c.n==1&&c.m==1) continue; if(c.m==0) continue; pr.push_back({c,a}); }
    sort(pr.begin(),pr.end(),[](const pair<Cm,Cm>&x,const pair<Cm,Cm>&y){ return cmpC(x.first,y.first); });
    vector<Cm> R,A; for(auto&q:pr){R.push_back(q.first);A.push_back(q.second);}
    string K=pk(R,k); hint[K]=A; poscut[K]=A; auto&e=memo[key(R)]; if(e.yes>k) e.yes=k; cnt++;
  }
  fclose(F); printf("loaded %d hint nodes (%zu distinct)\n",cnt,hint.size());
}
// verify a recorded cut at a node is legal & children are recorded/quick (used to validate hints lazily)
unordered_map<string,int> thMemo; long long thNodes=0; int thFallbackEff=1; int thFallbackK=4; int thPert=1; int thPertMinK=2; int thPrintDepth=3;
int thread(const vector<Cm>& R, int k, int depth);
int childOK(const St& ch, int k, int depth){
  if(mass(ch.c)+ch.u>P3[k]) return 0;
  int q=quick(ch.c,0,k); if(q>=0) return q;
  if(hint.count(pk(ch.c,k))) return 1;
  return thread(ch.c,k,depth+1);
}
int tryCut(const vector<Cm>& R, const vector<Cm>& ab, int k, int depth){
  for(size_t i=0;i<R.size();i++){ if(ab[i].n<0||ab[i].m<0||ab[i].n>R[i].n||ab[i].m>R[i].m) return 0; }
  Children ch=applyCut(R,ab,0);
  St* c3[3]={&ch.g2,&ch.g0,&ch.g1};
  // quick reject first
  for(int t=0;t<3;t++){ if(mass(c3[t]->c)+c3[t]->u>P3[k-1]) return 0; if(quick(c3[t]->c,0,k-1)==0) return 0; }
  bool unk=false;
  for(int t=0;t<3;t++){ int r=childOK(*c3[t],k-1,depth); if(r==0) return 0; if(r<0){unk=true; return -1;} }
  (void)unk; return 1;
}
int thread(const vector<Cm>& R, int k, int depth){
  thNodes++;
  int q=quick(R,0,k); if(q>=0) return q;
  string K=pk(R,k);
  if(hint.count(K)) return 1;
  auto it=thMemo.find(K); if(it!=thMemo.end()) return it->second;
  if(timeUp()) return -1;
  thMemo[K]=-1; // in progress / unknown
  int res=0; bool anyUnk=false;
  // candidate cuts from decrementing one shore of one component
  vector<vector<Cm>> cands, pert;
  for(size_t i=0;i<R.size();i++){
    if(i>0 && R[i].n==R[i-1].n && R[i].m==R[i-1].m) continue;
    for(int s=0;s<2;s++){
      if(s==1 && R[i].n==R[i].m) continue;
      Cm d=R[i]; if(s==0) d.n--; else d.m--;
      vector<Cm> rest; for(size_t t=0;t<R.size();t++) if(t!=i) rest.push_back(R[t]);
      vector<Cm> S=rest; bool dNon = (d.n>0&&d.m>0&&!(d.n==1&&d.m==1));
      if(dNon) S.push_back(d);
      St Sc=canon(S); auto h=hint.find(pk(Sc.c,k)); if(h==hint.end()) continue;
      // map cut: match each comp of R (except i) to a slot of Sc.c
      const vector<Cm>& A=h->second; vector<bool> used(Sc.c.size(),false);
      vector<Cm> ab(R.size(),{-1,-1});
      // first place d
      int dslot=-1; bool dswap=false;
      if(dNon){ Cm dd=d; if(dd.n<dd.m){swap(dd.n,dd.m); dswap=true;}
        for(size_t t=0;t<Sc.c.size();t++) if(!used[t]&&Sc.c[t].n==dd.n&&Sc.c[t].m==dd.m){ dslot=t; used[t]=true; break; } }
      bool okmap=true;
      for(size_t t=0;t<R.size();t++){ if(t==i) continue; int sl=-1; for(size_t z=0;z<Sc.c.size();z++) if(!used[z]&&Sc.c[z].n==R[t].n&&Sc.c[z].m==R[t].m){sl=z;break;}
        if(sl<0){ okmap=false; break;} used[sl]=true; ab[t]=A[sl]; }
      if(!okmap) continue;
      if(dslot>=0){ Cm a=A[dslot]; if(dswap) swap(a.n,a.m); // a aligned to d orientation (d.n,d.m)
        // extend: the decremented shore gets the new vertex either outside or inside the test
        vector<Cm> e1=ab, e2=ab; e1[i]=a; e2[i]=a; if(s==0) e2[i].n++; else e2[i].m++;
        cands.push_back(e1); cands.push_back(e2);
        if(k>=thPertMinK) for(auto base: {e1,e2}) for(size_t t=0;t<R.size();t++) for(int crd=0;crd<2;crd++) for(int dl: {-1,1,-2,2}){
          vector<Cm> e=base; if(crd==0) e[t].n+=dl; else e[t].m+=dl; if(e[t].n<0||e[t].m<0||e[t].n>R[t].n||e[t].m>R[t].m) continue; pert.push_back(e); }
      } else {
        for(int a=0;a<=R[i].n;a++) for(int b=0;b<=R[i].m;b++){ vector<Cm> e=ab; e[i]={a,b}; cands.push_back(e);} }
    }
  }
  if(thPert) for(auto&e:pert) cands.push_back(e);
  for(auto& ab: cands){ int r=tryCut(R,ab,k,depth); if(r==1){ poscut[K]=ab; res=1; break; } if(r<0) anyUnk=true; if(timeUp()) break; }
  if(res!=1 && k<=thFallbackK){ // fallback: general search
    int r=solveR(R,k,thFallbackEff); if(r==1){ res=1; } else if(r<0) anyUnk=true; }
  if(res!=1 && anyUnk) res=-1; if(res!=1 && cands.empty() && k>thFallbackK) res=-1;
  thMemo[K]=res;
  if(depth<=thPrintDepth || (res!=1 && depth<=thPrintDepth+3)) { printf("%*s[d%d] %s @%d -> %d (cands %zu)\n",depth*2,"",depth,show(R).c_str(),k,res,cands.size()); fflush(stdout);}
  return res;
}

int main(int argc,char**argv){
  initN(); loadTab(argc>1?argv[1]:"data/frontier_exact.txt");
  // commands from stdin: "solve <state> <k> <eff> <EXH> <timelimit>"
  string cmd;
  while(cin>>cmd){
    if(cmd=="solve"){ string s; int k,eff; double tl; cin>>s>>k>>eff>>EXH>>tl; timeLimit=tl; T0=chrono::steady_clock::now(); nodes=0;
      St st=canon(parseState(s)); int r=solveS(st.c,st.u,k,eff);
      double el=chrono::duration<double>(chrono::steady_clock::now()-T0).count();
      printf("RESULT %s @%d eff=%d EXH=%d -> %s  nodes=%lld memo=%zu time=%.1fs\n",s.c_str(),k,eff,EXH, r==1?"YES":r==0?"NO":"UNKNOWN",nodes,memo.size(),el); fflush(stdout);
    } else if(cmd=="print"){ string s,f; int k; cin>>s>>k>>f; St st=canon(parseState(s)); FILE* o=fopen(f.c_str(),"w"); unordered_set<string> d; bool ok=printTree(o,st.c,st.u,k,0,d); fclose(o); printf("PRINT %s ok=%d\n",f.c_str(),ok); }
    else if(cmd=="hints"){ string f; cin>>f; loadHints(f.c_str()); }
    else if(cmd=="thread"){ string s; int k; double tl; cin>>s>>k>>thFallbackK>>thFallbackEff>>EXH>>tl; timeLimit=tl; T0=chrono::steady_clock::now(); thNodes=0;
      St st=canon(parseState(s)); int r=(mass(st.c)+st.u>P3[k])?0:thread(st.c,k,0);
      double el=chrono::duration<double>(chrono::steady_clock::now()-T0).count();
      printf("THREAD %s @%d -> %s thNodes=%lld time=%.1fs\n",s.c_str(),k,r==1?"YES":r==0?"NO":"UNKNOWN",thNodes,el); fflush(stdout); }
    else if(cmd=="thopt"){ cin>>thPert>>thPertMinK>>thPrintDepth; }
    else if(cmd=="verdicts"){ string f; cin>>f; loadVerdicts(f.c_str()); }
    else if(cmd=="bw"){ cin>>BEAMW>>OPTCAP; }
    else if(cmd=="cands"){ string st; int k,B; cin>>st>>k>>B; St S=canon(parseState(st)); vector<Cand> cs; enumBeam(S.c,k,cs,B); sort(cs.begin(),cs.end(),[](const Cand&x,const Cand&y){return x.sc<y.sc;});
      printf("state %s: %zu cands\n",show(S.c).c_str(),cs.size()); for(size_t i=0;i<cs.size()&&i<(size_t)B;i++){ auto&cd=cs[i]; printf("  %.3f [%s] g2=%s(%.2f) g0=%s(%.2f) g1=%s(%.2f)\n",cd.sc,show(cd.ab).c_str(),show(cd.ch.g2.c,cd.ch.g2.u).c_str(),childScore(cd.ch.g2,k-1),show(cd.ch.g0.c,cd.ch.g0.u).c_str(),childScore(cd.ch.g0,k-1),show(cd.ch.g1.c,cd.ch.g1.u).c_str(),childScore(cd.ch.g1,k-1)); } }
    else if(cmd=="hm"){ cin>>hmode>>thExp>>srW; }
    else if(cmd=="beam"){ for(int i=0;i<12;i++) cin>>beamAt[i]; }
  }
}
