#include <cstdio>
#include <iostream>
#include "capd/capdlib.h"
using namespace capd; using namespace std;
int main(int argc,char**argv){
  IMap f("var:x0,x1,x2,x3,x4;fun:(x1-x3)*x4-x0+8,(x2-x4)*x0-x1+8,(x3-x0)*x1-x2+8,(x4-x1)*x2-x3+8,(x0-x2)*x3-x4+8;");
  int order=atoi(argv[1]); double tol=atof(argv[2]); double sf=atof(argv[3]); double step=atof(argv[4]);
  IOdeSolver s(f,order); if(tol>0){s.setAbsoluteTolerance(tol);s.setRelativeTolerance(tol);} if(step>0){s.setStep(interval(step));s.turnOffStepControl();}
  ICoordinateSection sec(5,0,interval(2.)); IPoincareMap pm(s,sec,poincare::MinusPlus,sf);
  IVector x(5); x[0]=2; x[1]=3.0487823315588942; x[2]=8.3217931819761546; x[3]=-0.32792182473318726; x[4]=2.8449962957563661;
  if(argc>5) for(int i=1;i<5;i++) x[i]+=interval(-atof(argv[5]),atof(argv[5]));
  C0HOTripletonSet cs(x); interval rt; IVector y=pm(cs,rt,2);
  double w=0; for(int i=0;i<5;i++) w=std::max(w,y[i].rightBound()-y[i].leftBound()); printf("order %d tol %g sf %g step %g: width %.3e rt width %.3e\n",order,tol,sf,step,w,rt.rightBound()-rt.leftBound());
}
