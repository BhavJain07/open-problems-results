// Nonrigorous exploration: Lyapunov spectrum, Poincare section data.
#include <cstdio>
#include <cmath>
#include <cstdlib>
const int N=5; double F=8;
void f(const double*x,double*d){for(int i=0;i<N;i++){d[i]=(x[(i+1)%N]-x[(i+3)%N])*x[(i+4)%N]-x[i]+F;}}
void jf(const double*x,const double*v,double*d){for(int i=0;i<N;i++){int ip=(i+1)%N,im2=(i+3)%N,im1=(i+4)%N;
 d[i]=(v[ip]-v[im2])*x[im1]+(x[ip]-x[im2])*v[im1]-v[i];}}
void rk4(double*x,double h){double k1[N],k2[N],k3[N],k4[N],y[N];f(x,k1);for(int i=0;i<N;i++)y[i]=x[i]+h/2*k1[i];f(y,k2);
 for(int i=0;i<N;i++)y[i]=x[i]+h/2*k2[i];f(y,k3);for(int i=0;i<N;i++)y[i]=x[i]+h*k3[i];f(y,k4);for(int i=0;i<N;i++)x[i]+=h/6*(k1[i]+2*k2[i]+2*k3[i]+k4[i]);}
void rk4t(double*x,double V[N][N],double h){
 const int M=N*(N+1); double z[M],k[4][M],y[M];
 for(int i=0;i<N;i++)z[i]=x[i];for(int j=0;j<N;j++)for(int i=0;i<N;i++)z[N+j*N+i]=V[j][i];
 auto rhs=[&](const double*s,double*d){f(s,d);for(int j=0;j<N;j++)jf(s,s+N+j*N,d+N+j*N);};
 double c[4]={0,.5,.5,1};
 for(int s=0;s<4;s++){for(int i=0;i<M;i++)y[i]=z[i]+(s?c[s]*h*k[s-1][i]:0);rhs(y,k[s]);}
 for(int i=0;i<M;i++)z[i]+=h/6*(k[0][i]+2*k[1][i]+2*k[2][i]+k[3][i]);
 for(int i=0;i<N;i++)x[i]=z[i];for(int j=0;j<N;j++)for(int i=0;i<N;i++)V[j][i]=z[N+j*N+i];}
int main(int argc,char**argv){
 int mode=atoi(argv[1]); if(argc>2)F=atof(argv[2]);
 double x[N]={F+0.01,F,F,F,F}; double h=0.005;
 for(int s=0;s<200000;s++)rk4(x,h);
 if(mode==0){ double V[N][N]={{0}};for(int i=0;i<N;i++)V[i][i]=1; double S[N]={0}; double T=5000;
  for(long s=0;s<T/h;s++){rk4t(x,V,h); if(s%20==0){
   for(int j=0;j<N;j++){for(int k=0;k<j;k++){double d=0;for(int i=0;i<N;i++)d+=V[j][i]*V[k][i];for(int i=0;i<N;i++)V[j][i]-=d*V[k][i];}
    double n=0;for(int i=0;i<N;i++)n+=V[j][i]*V[j][i];n=sqrt(n);S[j]+=log(n);for(int i=0;i<N;i++)V[j][i]/=n;}}}
  for(int j=0;j<N;j++)printf("%g ",S[j]/T);printf("\n");
  double mn[N],mx[N];for(int i=0;i<N;i++){mn[i]=1e9;mx[i]=-1e9;}
  for(int s=0;s<400000;s++){rk4(x,h);for(int i=0;i<N;i++){if(x[i]<mn[i])mn[i]=x[i];if(x[i]>mx[i])mx[i]=x[i];}}
  for(int i=0;i<N;i++)printf("[%g,%g] ",mn[i],mx[i]);printf("\n");}
 if(mode==1){ double c=atof(argv[3]); int ncross=atoi(argv[4]); double t=0,tl=0;
  for(int n=0;n<ncross;){double xo[N];for(int i=0;i<N;i++)xo[i]=x[i];rk4(x,h);t+=h;
   if(xo[0]<c&&x[0]>=c){ double y[N];for(int i=0;i<N;i++)y[i]=xo[i];double d[N];double tt=t-h;
     for(int it=0;it<6;it++){f(y,d);double dt=(c-y[0])/d[0];rk4(y,dt);tt+=dt;}
     printf("%.12f %.12f %.12f %.12f %.12f %.8f\n",y[0],y[1],y[2],y[3],y[4],tt-tl);tl=tt;n++;}}}
}
