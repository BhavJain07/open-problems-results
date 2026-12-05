import sys
sys.path.insert(0,'/tmp/ts_audit')
import mycert as m
n,a,s,codes=m.decode(sys.argv[1])
ts={}
for l in open(sys.argv[2]):
    p=l.split()
    if p and p[0].isdigit(): ts[int(p[0])]=p[1]
every=int(sys.argv[3])
mapv={'CRITC':'CERTIFIED-by-CritC','LFC':'CERTIFIED-by-LFC','RESIDUAL':'RESIDUAL','TWIN':'CERTIFIED-by-Cor5'}
mism=0; cnt={}; noiso=0; done=0
for i,c in enumerate(codes):
    if i%every and ts.get(i)!='CERTIFIED-by-LFC': continue
    done+=1
    r,info=m.certify(m.expand(c,n,a,s))
    cnt[r]=cnt.get(r,0)+1
    if r=='LFC' and info[1]==0: noiso+=1
    if mapv[r]!=ts.get(i): mism+=1; print('MISMATCH',i,c,r,ts.get(i))
print('checked',done,'of',len(codes),cnt,'mismatches',mism,'LFC-without-iso',noiso)
