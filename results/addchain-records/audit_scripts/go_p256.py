import sys; sys.path.insert(0,'/tmp/audit_scripts'); from ev import C
N=0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc63254f
c=C(); _1=1; x=c.sq(_1); _11=c.mul(x,_1); _101=c.mul(x,_11); _111=c.mul(x,_101); x=c.sq(_101); _1111=c.mul(_101,x)
t=c.sq(x); _10101=c.mul(t,_1); x=c.sq(_10101); _101111=c.mul(_101,x); x=c.mul(_10101,x); t=c.sm(x,2,_11); x=c.sm(t,8,t); t=c.sm(x,16,x)
x=c.sm(t,64,t); x=c.sm(x,32,t)
S=[6,5,4,5,5,4,3,3,5,9,6,2,5,6,5,4,5,5,3,10,2,5,5,3,7,6]
M=[_101111,_111,_11,_1111,_10101,_101,_101,_101,_111,_101111,_1111,_1,_1,_1111,_111,_111,_111,_101,_11,_101111,_11,_11,_11,_1,_10101,_1111]
for s,m in zip(S,M): x=c.sm(x,s,m)
c.rep(x,N)
