# cubes: w=13 (B_0[4]) has its neighbour in each non-partner block at canonical position 0 or 2
import itertools, sys
n = 51; blocks = []; pos = 9
for sz in (5,5,5,5,5,5,6,6): blocks.append(list(range(pos, pos+sz))); pos += sz
idx = {p: i+1 for i, p in enumerate(itertools.combinations(range(n), 2))}
x = lambda i, j: idx[(min(i,j), max(i,j))]
w = 13; NB = [2,3,4,5,6,7]
for ch in itertools.product([0, 2], repeat=6):
    lits = []
    for b, c in zip(NB, ch):
        for k, y in enumerate(blocks[b]): lits.append(x(w, y) if k == c else -x(w, y))
    print(' '.join(map(str, lits)) + ' 0')
