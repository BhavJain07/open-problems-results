import re,sys
src=open(sys.argv[1]).read(); fn=sys.argv[2]
body=src[src.index('fn '+fn+'('):]; body=body[body.index('{')+1:]
depth=1;i=0
while depth: 
    depth+= {'{':1,'}':-1}.get(body[i],0); i+=1
body=body[:i-1]
env={'x':1}; S=M=0; last=None
def ev(e):
    global S,M
    e=e.strip().lstrip('*').strip()
    m=re.fullmatch(r'sqr_n\((\w+),\s*(\d+)\)',e)
    if m: S+=int(m[2]); return env[m[1]]<<int(m[2])
    m=re.fullmatch(r'(\w+)\.square\(\)',e)
    if m: S+=1; return 2*env[m[1]]
    m=re.fullmatch(r'\*?(\w+)\s*\*\s*\*?(\w+)',e)
    if m: M+=1; return env[m[1]]+env[m[2]]
    m=re.fullmatch(r'\*?(\w+)',e)
    if m: return env[m[1]]
    raise SystemExit('unparsed '+e)
for st in body.split(';'):
    st=st.strip()
    if not st: continue
    m=re.fullmatch(r'let (?:mut )?(\w+)\s*=\s*(.*)',st,re.S)
    if m: env[m[1]]=ev(m[2]); last=m[1]; continue
    m=re.fullmatch(r'(\w+)\s*=\s*(.*)',st,re.S)
    if m: env[m[1]]=ev(m[2]); last=m[1]; continue
    m=re.fullmatch(r'(\w+)\s*\*=\s*(.*)',st,re.S)
    if m: env[m[1]]+=ev(m[2]); M+=1; last=m[1]; continue
    # trailing expression
    v=ev(st); print(fn,hex(v),'S=%d M=%d total=%d'%(S,M,S+M)); break
