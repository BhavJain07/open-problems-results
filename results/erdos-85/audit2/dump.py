import sys; sys.path.insert(0,'.')
from gen_general import build
n,k=int(sys.argv[1]),int(sys.argv[2]); sym=sys.argv[3]=='sym'
cl,pool,info=build(n,k,sym=sym)
with open(sys.argv[4],'w') as f:
    f.write('p cnf %d %d\n'%(pool.top,len(cl)))
    for c in cl: f.write(' '.join(map(str,c))+' 0\n')
import pickle; pickle.dump(info['xvars'],open(sys.argv[4]+'.xv','wb'))
