import re,sys
src=open(sys.argv[1]).read(); fn=sys.argv[2]
body=src[src.index(fn+'(const scalar_field_t'):]; body=body[:body.index('\n}\n')]
body=re.sub(r'/\*.*?\*/','',body,flags=re.S)
env={}; S=M=0
for op,args in re.findall(r'\b(sc_mont|sc_montsqrn|sc_montsqr|sc_montmul)\(sc, ([^;]*)\);',body):
    a=[x.strip() for x in args.split(',')]
    if op=='sc_mont': env[a[0]]=1
    elif op=='sc_montsqr': env[a[0]]=2*env[a[1]]; S+=1
    elif op=='sc_montsqrn': env[a[0]]=env[a[1]]<<int(eval(a[2])); S+=int(eval(a[2]))
    else: env[a[0]]=env[a[1]]+env[a[2]]; M+=1
print(fn,hex(env['z']),'S=%d M=%d total=%d'%(S,M,S+M))
