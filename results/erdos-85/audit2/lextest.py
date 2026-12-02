# exhaustive test of gen46's lex_le encoding (copied verbatim) for length 1..5
import itertools
from pysat.formula import IDPool
from pysat.solvers import Solver
for L in range(1,6):
    for X in itertools.product([0,1],repeat=L):
        for Y in itertools.product([0,1],repeat=L):
            pool=IDPool(); cl=[]
            xs=[pool.id(('a',i)) for i in range(L)]; ys=[pool.id(('b',i)) for i in range(L)]
            def lex_le(X, Y):
                e = pool.id(('lx', len(cl))); cl.append([e])
                for i in range(len(X)):
                    cl.append([-e, -X[i], Y[i]])
                    if i + 1 < len(X):
                        e2 = pool.id(('lx', len(cl), i))
                        cl.append([-e, X[i], Y[i], e2]); cl.append([-e, -X[i], -Y[i], e2]); e = e2
            lex_le(xs,ys)
            with Solver(bootstrap_with=cl) as s:
                r=s.solve(assumptions=[v if b else -v for v,b in zip(xs+ys,X+Y)])
            assert r==(X<=Y),(X,Y)
print('lex_le exhaustive OK')
