# Interpret a gnark-crypto element_exp.go function: tracks exponents, counts S/M.
import re,sys
src=open(sys.argv[1]).read(); fn=sys.argv[2]
body=src[src.index('func (z *Element) '+fn+'('):]
body=body[:body.index('\n}\n')]
env={'x':1}; S=M=0
lines=[l.strip() for l in body.split('\n')]
i=0
def arg(a): a=a.strip().lstrip('&'); return env[a]
def stmt(l):
    global S,M
    m=re.match(r'(\w+)\.Square\(([^)]*)\)$',l)
    if m: env[m[1]]=2*arg(m[2]); S+=1; return
    m=re.match(r'(\w+)\.Mul\(([^,]*),([^)]*)\)$',l)
    if m: env[m[1]]=arg(m[2])+arg(m[3]); M+=1; return
    m=re.match(r'(\w+)\.Set\(([^)]*)\)$',l)
    if m: env[m[1]]=arg(m[2]); return
    if l and not l.startswith('//') and not l.startswith('var') and l not in ('}','return z') : raise Exception('unparsed: '+l)
while i<len(lines):
    l=lines[i]
    m=re.match(r'for (?:range (\d+)|\w+ := 0; \w+ < (\d+); \w+\+\+) \{',l)
    if m:
        n=int(m[1] or m[2]); inner=[]
        i+=1
        while lines[i]!='}': inner.append(lines[i]); i+=1
        for _ in range(n):
            for s in inner: stmt(s)
    elif l.startswith('func'): pass
    else: stmt(l)
    i+=1
print(fn, hex(env['z']), 'S=%d M=%d total=%d'%(S,M,S+M))
