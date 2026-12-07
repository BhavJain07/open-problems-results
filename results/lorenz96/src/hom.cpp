// Nonrigorous: scan fundamental domain of W^u(p) for P^k, detect returns near p (homoclinic crossings).
// stdin: C k ; p ; Einv ; e_u ; u0 lam n J eps
#include <cstdio>
#include <cmath>
#include <cstring>
#include <vector>
const int N=5; double F=8,C;
void f(const double*x,double*d){for(int i=0;i<N;i++){d[i]=(x[(i+1)%N]-x[(i+3)%N])*x[(i+4)%N]-x[i]+F;}}
void rk4(double*x,double h){double k1[N],k2[N],k3[N],k4[N],y[N];f(x,k1);for(int i=0;i<N;i++)y[i]=x[i]+h/2*k1[i];f(y,k2);
 for(int i=0;i<N;i++)y[i]=x[i]+h/2*k2[i];f(y,k3);for(int i=0;i<N;i++)y[i]=x[i]+h*k3[i];f(y,k4);for(int i=0;i<N;i++)x[i]+=h/6*(k1[i]+2*k2[i]+2*k3[i]+k4[i]);}
double ret(double*z){double h=0.004,t=0;double zo[N];
 for(int s=0;s<10;s++){rk4(z,h);t+=h;}
 while(1){memcpy(zo,z,sizeof zo);rk4(z,h);t+=h;
  if(zo[0]<C&&z[0]>=C){memcpy(z,zo,sizeof zo);t-=h;double d[N];
   for(int it=0;it<5;it++){f(z,d);double dt=(C-z[0])/d[0];rk4(z,dt);t+=dt;}return t;}}}
int main(){int k;scanf("%lf %d",&C,&k);double p[4],Ei[16],eu[4],u0,lam,eps;int n,J;
 for(int i=0;i<4;i++)scanf("%lf",p+i);for(int i=0;i<16;i++)scanf("%lf",Ei+i);for(int i=0;i<4;i++)scanf("%lf",eu+i);scanf("%lf %lf %d %d %lf",&u0,&lam,&n,&J,&eps);
 for(int sg=-1;sg<=1;sg+=2){std::vector<std::vector<double>> prev;
 for(int a=0;a<=n;a++){double u=sg*u0*exp(log(lam)*a/n);double z[N];z[0]=C;for(int i=0;i<4;i++)z[1+i]=p[i]+u*eu[i];
  std::vector<double> cur;
  for(int j=1;j<=J;j++){for(int r=0;r<k;r++)ret(z);double q[4];for(int i=0;i<4;i++){q[i]=0;for(int l=0;l<4;l++)q[i]+=Ei[i*4+l]*(z[1+l]-p[l]);}
   double sn=fmax(fabs(q[1]),fmax(fabs(q[2]),fabs(q[3])));cur.push_back(q[0]);cur.push_back(sn);}
  if(a>0)for(int j=0;j<J;j++){double u1=prev[0][2*j],u2=cur[2*j];
    if(u1*u2<=0&&fabs(u1)<eps&&fabs(u2)<eps&&prev[0][2*j+1]<eps)printf("cross sg=%d a=%d u=%.12g j=%d s=%.4g du=%.4g %.4g\n",sg,a,u,j+1,cur[2*j+1],u1,u2);}
  prev.assign(1,cur);}}
}
