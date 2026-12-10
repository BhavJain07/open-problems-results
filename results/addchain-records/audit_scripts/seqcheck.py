import sys
def check(path):
    a=[int(l.split()[0],0) for l in open(path) if l.strip() and not l.startswith('#')]
    assert a[0]==1
    seen=set([1]); S=M=0
    for v in a[1:]:
        if v%2==0 and v//2 in seen: S+=1
        elif any((v-u) in seen for u in seen): M+=1
        else: raise SystemExit('INVALID step %d in %s'%(v,path))
        seen.add(v)
    return a[-1],S,M
T={
 'p256n2':0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc63254f,
 'p384n2':0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52971,
 'l2':2**252+27742317777372353535851937790883648493-2,
}
p=0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab
q=21888242871839275222246405745257275088696311157297823662689037894645226208583
def ts(r):
  t=r-1
  while t%2==0: t//=2
  return (t-1)//2
T.update({'bls_p2':p-2,'bls_sqrt':(p+1)//4,'bls_isqrt':(p-3)//4,'bn_sqrt':(q+1)//4,'bn_isqrt':(q-3)//4,
 'bls_r_ts':ts(0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001),
 'bn_r_ts':ts(21888242871839275222246405745257275088548364400416034343698204186575808495617),
 'ed448_q2':2**446-13818066809895115352007386748515426880336692474882178609894547503885-2})
R={v:k for k,v in T.items()}
for f in sys.argv[1:]:
    last,S,M=check(f)
    print('%-45s target=%-10s S=%d M=%d len=%d'%(f.split('/')[-1],R.get(last,'UNKNOWN'),S,M,S+M))
