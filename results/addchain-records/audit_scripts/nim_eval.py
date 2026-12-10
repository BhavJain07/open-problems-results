import re,sys
src=open(sys.argv[1]).read()
body=src[src.index('{.addchain.} ='):]
env={'a':1}; S=M=0
for l in body.split('\n'):
    l=l.split('#')[0].strip()
    if not l or '{.noInit.}' in l or l=='var' or l.startswith('{.'): continue
    m=re.match(r'(\w+)\s*\.square\((\w+)\)$',l)
    if m: env[m[1]]=2*env[m[2]]; S+=1; continue
    m=re.match(r'(\w+)\s*\.square\(\)$',l)
    if m: env[m[1]]*=2; S+=1; continue
    m=re.match(r'(\w+)\s*\.prod\((\w+),\s*(\w+)\)$',l)
    if m: env[m[1]]=env[m[2]]+env[m[3]]; M+=1; continue
    m=re.match(r'(\w+)\.square_repeated\((\d+)\)$',l)
    if m: env[m[1]]<<=int(m[2]); S+=int(m[2]); continue
    m=re.match(r'(\w+)\s*\*=\s*(\w+)$',l)
    if m: env[m[1]]+=env[m[2]]; M+=1; continue
    m=re.match(r'(\w+)\s*=\s*(\w+)$',l)
    if m: env[m[1]]=env[m[2]]; continue
    raise SystemExit('unparsed: '+l)
print(sys.argv[1], hex(env['r']), 'S=%d M=%d total=%d'%(S,M,S+M))
