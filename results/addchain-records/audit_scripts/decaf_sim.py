q=2**446-13818066809895115352007386748515426880336692474882178609894547503885
e=q-2; SB=446; W=3
S=M=0; pre=[0]*8; pre[0]=1; pre[7]=2; S+=1  # a^2 via montmul(a,a): count as squaring
for i in range(1,8): pre[i]=pre[i-1]+pre[7]; M+=1
out=0; residue=trailing=started=0
for i in range(SB-1,-W-1,-1):
    if started: out*=2; S+=1
    bit=(e>>i)&1 if i>=0 else 0
    residue=(residue<<1)|bit
    if residue>>W: trailing=residue; residue=0
    if trailing>0 and (trailing&((1<<W)-1))==0:
        if started: out+=pre[trailing>>(W+1)]; M+=1
        else: out=pre[trailing>>(W+1)]; started=1
        trailing=0
    trailing<<=1
print('value ok' if out==e else 'MISMATCH', 'S=%d M=%d total=%d'%(S,M,S+M))
