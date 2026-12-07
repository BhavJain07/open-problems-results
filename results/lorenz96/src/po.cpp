// Nonrigorous: Newton for periodic points of the Poincare map P on {x0=c, x0'>0}.
// usage: po c secfile maxk tolclose  -> prints k, y(4), period T, DP^k (16)
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <vector>
#include <cstring>
const int N=5; double F=8, C;
void f(const double*x,double*d){for(int i=0;i<N;i++){d[i]=(x[(i+1)%N]-x[(i+3)%N])*x[(i+4)%N]-x[i]+F;}}
void jf(const double*x,const double*v,double*d){for(int i=0;i<N;i++){int ip=(i+1)%N,im2=(i+3)%N,im1=(i+4)%N;
 d[i]=(v[ip]-v[im2])*x[im1]+(x[ip]-x[im2])*v[im1]-v[i];}}
const int M=N*(N+1);
void rhs(const double*s,double*d){f(s,d);for(int j=0;j<N;j++)jf(s,s+N+j*N,d+N+j*N);}
void rk4(double*z,double h){double k[4][M],y[M];double c[4]={0,.5,.5,1};
 for(int s=0;s<4;s++){for(int i=0;i<M;i++)y[i]=z[i]+(s?c[s]*h*k[s-1][i]:0);rhs(y,k[s]);}
 for(int i=0;i<M;i++)z[i]+=h/6*(k[0][i]+2*k[1][i]+2*k[2][i]+k[3][i]);}
// one return: z has state+Phi (Phi columns stored as tangent vectors j), returns time
double ret(double*z){double h=0.002,t=0;double zo[M];
 // leave section
 for(int s=0;s<20;s++){rk4(z,h);t+=h;}
 while(1){memcpy(zo,z,sizeof zo);rk4(z,h);t+=h;
  if(zo[0]<C&&z[0]>=C){memcpy(z,zo,sizeof zo);t-=h;double d[N];
   for(int it=0;it<8;it++){f(z,d);double dt=(C-z[0])/d[0];rk4(z,dt);t+=dt;}
   return t;}}}
// P^k with DP^k (4x4) in coords y=(x1..x4)
double Pk(const double*y,int k,double*yo,double*D){double z[M]={0};z[0]=C;for(int i=0;i<4;i++)z[1+i]=y[i];
 double A[N][N];for(int i=0;i<N;i++)for(int j=0;j<N;j++)A[i][j]=(i==j);double T=0;
 for(int r=0;r<k;r++){for(int j=0;j<N;j++)for(int i=0;i<N;i++)z[N+j*N+i]=(i==j);
  T+=ret(z);double d[N];f(z,d);double Ph[N][N];for(int i=0;i<N;i++)for(int j=0;j<N;j++)Ph[i][j]=z[N+j*N+i];
  // projection: dx' - f * (row0)/f0
  double Q[N][N];for(int i=0;i<N;i++)for(int j=0;j<N;j++)Q[i][j]=Ph[i][j]-d[i]*Ph[0][j]/d[0];
  double B[N][N];for(int i=0;i<N;i++)for(int j=0;j<N;j++){B[i][j]=0;for(int l=0;l<N;l++)B[i][j]+=Q[i][l]*A[l][j];}
  memcpy(A,B,sizeof A);}
 for(int i=0;i<4;i++)yo[i]=z[1+i];for(int i=0;i<4;i++)for(int j=0;j<4;j++)D[i*4+j]=A[i+1][j+1];return T;}
bool solve4(double*A,double*b){ // gaussian elim in place, A 4x4, b->x
 for(int c=0;c<4;c++){int p=c;for(int r=c+1;r<4;r++)if(fabs(A[r*4+c])>fabs(A[p*4+c]))p=r;
  if(fabs(A[p*4+c])<1e-14)return false;for(int j=0;j<4;j++){double t=A[c*4+j];A[c*4+j]=A[p*4+j];A[p*4+j]=t;}double t=b[c];b[c]=b[p];b[p]=t;
  for(int r=c+1;r<4;r++){double m=A[r*4+c]/A[c*4+c];for(int j=c;j<4;j++)A[r*4+j]-=m*A[c*4+j];b[r]-=m*b[c];}}
 for(int c=3;c>=0;c--){for(int j=c+1;j<4;j++)b[c]-=A[c*4+j]*b[j];b[c]/=A[c*4+c];}return true;}
int main(int argc,char**argv){C=atof(argv[1]);FILE*fp=fopen(argv[2],"r");int maxk=atoi(argv[3]);double tol=atof(argv[4]);
 std::vector<std::vector<double>> S;double a[6];while(fscanf(fp,"%lf %lf %lf %lf %lf %lf",a,a+1,a+2,a+3,a+4,a+5)==6)S.push_back({a[1],a[2],a[3],a[4]});
 std::vector<std::vector<double>> found;
 for(int k=1;k<=maxk;k++){int cnt=0;
  for(size_t n=0;n+k<S.size()&&n<20000;n++){double d=0;for(int i=0;i<4;i++)d+=pow(S[n][i]-S[n+k][i],2);if(sqrt(d)>tol)continue;
   double y[4];for(int i=0;i<4;i++)y[i]=S[n][i];bool ok=false;double T;double D[16];
   for(int it=0;it<30;it++){double yo[4];T=Pk(y,k,yo,D);double r[4],J[16];double nr=0;
    for(int i=0;i<4;i++){r[i]=y[i]-yo[i];nr+=r[i]*r[i];}
    if(sqrt(nr)<1e-11){ok=true;break;}
    for(int i=0;i<16;i++)J[i]=D[i]-(i%5==0);if(!solve4(J,r))break;double st=0;for(int i=0;i<4;i++){y[i]+=r[i];st+=r[i]*r[i];}if(st>1)break;}
   if(!ok)continue;
   // dedup: check against found orbits (any point of orbit)
   bool dup=false;for(auto&g:found){if((int)g[0]!=k)continue;double z[4];for(int i=0;i<4;i++)z[i]=y[i];double DD[16];
     for(int r=0;r<k&&!dup;r++){double dd=0;for(int i=0;i<4;i++)dd+=pow(z[i]-g[1+i],2);if(dd<1e-12)dup=true;double zz[4];Pk(z,1,zz,DD);memcpy(z,zz,sizeof z);}}
   // also check divisor periods
   for(int kk=1;kk<k&&!dup;kk++)if(k%kk==0){double z[4],DD[16];Pk(y,kk,z,DD);double dd=0;for(int i=0;i<4;i++)dd+=pow(z[i]-y[i],2);if(dd<1e-14)dup=true;}
   if(dup)continue;std::vector<double> g={(double)k,y[0],y[1],y[2],y[3],T};for(int i=0;i<16;i++)g.push_back(D[i]);found.push_back(g);cnt++;
   printf("%d %.15g %.15g %.15g %.15g %.12g",k,y[0],y[1],y[2],y[3],T);for(int i=0;i<16;i++)printf(" %.10g",D[i]);printf("\n");fflush(stdout);
   if(cnt>=15)break;}}
}
