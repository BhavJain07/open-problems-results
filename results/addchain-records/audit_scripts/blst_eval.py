import re,sys
src=re.sub(r"/\*.*?\*/","",open(sys.argv[1]).read(),flags=re.S)
for blk in re.split(r'#define ',src)[1:]:
    name=blk.split('(')[0]; env={}; S=M=0
    m=re.search(r'vec_copy\((t\[\d+\]), inp',blk); env[m[1]]=1
    for op,args in re.findall(r'\b(sqr_n_mul|sqr|mul|vec_copy)\(([^;]*?)\);',blk):
        a=[x.strip() for x in args.split(',')]
        if op=='vec_copy': continue
        if op=='sqr': env[a[0]]=2*env[a[1]]; S+=1
        elif op=='mul': env[a[0]]=env[a[1]]+env[a[2]]; M+=1
        else: env[a[0]]=(env[a[1]]<<int(a[2]))+env[a[3]]; S+=int(a[2]); M+=1
    out=re.findall(r'(?:sqr_n_mul|mul|sqr)\((out|t\[\d+\])',blk)[-1]
    print(name, hex(env[out]), 'S=%d M=%d total=%d'%(S,M,S+M))
