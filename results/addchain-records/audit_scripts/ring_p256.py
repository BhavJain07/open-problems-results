import sys; sys.path.insert(0,'/tmp/audit_scripts'); from ev import C
n=0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc63254f+2
c=C(); b1=1
b10=c.sq(b1); b100=c.sq(b10); b101=c.mul(b100,b1); b111=c.mul(b101,b10)
b1000=c.sq(b100); b10000=c.sq(b1000); b100000=c.sq(b10000)
b100111=c.mul(b111,b100000); b101011=c.mul(b100,b100111); b101111=c.mul(b100,b101011)
b1001111=c.mul(b100000,b101111); b86=c.sq(b101011); b1011011=c.mul(b101,b86); b92=c.mul(b1,b1011011)
b1100011=c.mul(b111,b92); b10111111=c.mul(b92,b1100011); b11011111=c.mul(b100000,b10111111)
ff=c.mul(b100000,b11011111); ffff=c.sm(ff,8,ff); f8=c.sm(ffff,16,ffff)
acc=c.sm(f8,64,f8); acc=c.sm(acc,32,f8)
for k,b in [(6,b101111),(5,b111),(10,b11011111),(4,b101),(8,b1011011),(7,b100111),(9,b101111),(5,b111),(3,b101),(11,b1001111),(5,b111),(4,b111),(5,b111),(8,b101011),(12,b10111111),(10,b1100011),(3,b1),(5,b101),(8,b1001111)]:
    acc=c.sm(acc,k,b)
c.rep(acc,n-2)
