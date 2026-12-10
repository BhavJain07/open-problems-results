import sys; sys.path.insert(0,'/tmp/audit_scripts'); from ev import C
N=0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52971
c=C(); b1=1
b10=c.sq(b1); b100=c.sq(b10); b101=c.mul(b1,b100); b111=c.mul(b101,b10); b1001=c.mul(b111,b10)
b1011=c.mul(b1001,b10); b1101=c.mul(b1011,b10); b10110=c.sq(b1011); b10111=c.mul(b10110,b1)
b11001=c.mul(b10111,b10); b11011=c.mul(b11001,b10); b110001=c.mul(b11011,b10110)
x6=c.sm(b11001,1,b1101); x12=c.sm(x6,6,x6); x24=c.sm(x12,12,x12); x48=c.sm(x24,24,x24); x96=c.sm(x48,48,x48); acc=c.sm(x96,96,x96)
T=[(6,b110001),(5,b11011),(7,b1101),(7,b11011),(9,b111),(4,b1101),(9,b11011),(4,b1001),(6,b11011),(4,b1011),(3,b111),(5,b1011),(10,b1101),(10,b11011),(6,b11001),(6,b1001),(7,b1011),(7,b101),(5,b111),(4,b111),(3,b101),(4,b111),(6,b11001),(5,b11011),(10,b11001),(5,b1101),(5,b1011),(7,b11001),(1,b1),(6,b101),(5,b101),(7,b10111),(4,b1)]
for k,b in T: acc=c.sm(acc,k,b)
c.rep(acc,N)
