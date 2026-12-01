"""Problem 9.2 search: S subset of B x {0..h-1} with every vertical line met (n_S(e3)=8),
line-all-even, not coplanar.  Bases B from a file (one per line, 'x,y x,y ...')."""
import sys, time
sys.path.insert(0, __import__('os').path.dirname(__file__))
import ae3
bfile, hs = sys.argv[1], [int(h) for h in sys.argv[2].split(',')]
for li, line in enumerate(open(bfile)):
    B = [tuple(map(int, t.split(','))) for t in line.split()]
    for h in hs:
        U = [(x, y, z) for (x, y) in B for z in range(h)]
        U2, orb, norb, cl, xo, nv = ae3.build(U, [ae3.I3], 'lae', verbose=False)
        extra = [sorted({orb[(x, y, z)] for z in range(h)}) for (x, y) in B]
        t0 = time.time()
        sols = ae3.solve(U2, orb, norb, cl, xo, extra_clauses=extra, spanning=True, verbose=False)
        print(f"base {li} h={h} {'FOUND' if sols else 'none'} {time.time()-t0:.1f}s", flush=True)
        if sols:
            print("SOLUTION", li, h, sols[0], flush=True)
