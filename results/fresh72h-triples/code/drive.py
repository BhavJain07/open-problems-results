import subprocess, sys
N=81
def formula(s,t):
    h=1
    while h<s: h*=3
    if t%h==0: return None
    m,r=divmod(t,h); c=max(0,r-h//3,2*r-h)
    return s*(t-r)+r*r-(h-s)*c
for s in range(4,27):
    for t in range(2,81):
        f=formula(s,t)
        if f is None: continue
        ub=min(t*t, s*t-s+1)
        if f==ub: continue
        out=subprocess.run(['./g4ls',str(s),str(t),sys.argv[1],sys.argv[2],'1'],capture_output=True,text=True).stdout.split()
        g=int(out[2])
        flag='  <<<< BEATS' if g>f else ''
        if g>f: print(s,t,'ls',g,'formula',f,'ub',ub,flag, out[3] if g>f else '', flush=True)
