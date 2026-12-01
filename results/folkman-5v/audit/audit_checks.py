#!/usr/bin/env python3
"""Independent audit checks (written from scratch; does not import project scripts).

1. Lemma 1 exhaustively on all labelled graphs with 5 and 6 vertices
   (5 suffices: K4-freeness and "every C4 has a chord" are hereditary, H has 5 vertices).
2. Random forests of triangles in the strict sense of Reiher-Rodl Def. 1.5
   (connector = empty, a single vertex, or an edge of an earlier triangle):
   union is K4-free, chordal, and H-free.
3. 5-vertex classification: for all 34 iso classes, compare
   (a) contains K4 or H; (b) not a subgraph of gem or B3; (c) has a K4 minor;
   (d) not a subgraph of any K4-free chordal graph on 5 vertices.
4. H is the once-subdivided K4.
"""
import itertools, random

H = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 4)]  # a=0 b=1 c=2 d=3 e=4


def adjsets(n, E):
    A = [set() for _ in range(n)]
    for u, v in E:
        A[u].add(v); A[v].add(u)
    return A


def has_k4(A, n):
    return any(all(y in A[x] for x, y in itertools.combinations(Q, 2))
               for Q in itertools.combinations(range(n), 4))


def has_unchorded_c4(A, n):
    for a, b, c, d in itertools.permutations(range(n), 4):
        if b in A[a] and c in A[b] and d in A[c] and a in A[d] and c not in A[a] and d not in A[b]:
            return True
    return False


def has_induced_cycle_ge4(A, n):
    # chordality test via perfect elimination: repeatedly remove simplicial vertices
    alive = set(range(n))
    while alive:
        for v in list(alive):
            N = A[v] & alive
            if all(y in A[x] for x, y in itertools.combinations(N, 2)):
                alive.remove(v); break
        else:
            return True
    return False


def contains(A, n, T, k=5):
    for f in itertools.permutations(range(n), k):
        if all(f[v] in A[f[u]] for u, v in T):
            return True
    return False


# ---- 1. Lemma 1 exhaustive
for n in (5, 6):
    pairs = list(itertools.combinations(range(n), 2))
    bad = 0; hyp = 0
    for mask in range(1 << len(pairs)):
        E = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
        A = adjsets(n, E)
        if has_k4(A, n) or has_unchorded_c4(A, n):
            continue
        hyp += 1
        if contains(A, n, H):
            bad += 1
    print(f"Lemma 1, all labelled graphs on {n} vertices: {hyp} satisfy hypothesis, {bad} contain H")

# ---- 2. random strict RR forests of triangles
random.seed(1)
viol = 0
for trial in range(400):
    tris = []; nv = 0; edges = set()
    for j in range(random.randint(1, 9)):
        kind = random.random() if tris else 0
        if kind < 0.2:      # disjoint
            T = (nv, nv + 1, nv + 2); nv += 3
        elif kind < 0.5:    # one old vertex
            x = random.randrange(nv); T = (x, nv, nv + 1); nv += 2
        else:               # an edge of an earlier triangle
            S = random.choice(tris); x, y = random.sample(S, 2); T = (x, y, nv); nv += 1
        tris.append(T)
        for u, v in itertools.combinations(T, 2):
            edges.add((min(u, v), max(u, v)))
    A = adjsets(nv, edges)
    # check every 5-subset (enough for H) and global K4/chordality
    if has_k4(A, nv) or has_induced_cycle_ge4(A, nv):
        viol += 1; continue
    for X in itertools.combinations(range(nv), 5):
        sub = adjsets(5, [(i, j) for i, j in itertools.combinations(range(5), 2) if X[j] in A[X[i]]])
        if contains(sub, 5, H):
            viol += 1; break
    if nv > 14:
        pass
print("random RR triangle forests: violations =", viol)

# ---- 3. classification
V = range(5); P = list(itertools.combinations(V, 2))


def canon(E):
    return min(tuple(sorted(tuple(sorted((p[u], p[v]))) for u, v in E)) for p in itertools.permutations(V))


classes = sorted({canon(E) for r in range(11) for E in itertools.combinations(P, r)}, key=lambda E: (len(E), E))
assert len(classes) == 34
K4 = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
gem = [(4, 0), (4, 1), (4, 2), (4, 3), (0, 1), (1, 2), (2, 3)]
B3 = [(0, 1)] + [(x, y) for x in (0, 1) for y in (2, 3, 4)]


def sub(E, F):
    return contains(adjsets(5, F), 5, E) if E else True


def k4_minor(E):
    A = adjsets(5, E)
    for lab in itertools.product(range(5), repeat=5):
        bags = [[v for v in V if lab[v] == i] for i in range(4)]
        if any(not b for b in bags):
            continue
        def conn(b):
            s = {b[0]}; st = [b[0]]
            while st:
                x = st.pop()
                for y in A[x]:
                    if y in b and y not in s:
                        s.add(y); st.append(y)
            return len(s) == len(b)
        if all(conn(b) for b in bags) and all(any(w in A[u] for u in bags[i] for w in bags[j])
                                              for i in range(4) for j in range(i + 1, 4)):
            return True
    return False


def in_k4free_chordal(E):
    rest = [p for p in P if p not in E]
    for r in range(len(rest) + 1):
        for X in itertools.combinations(rest, r):
            A = adjsets(5, list(E) + list(X))
            if not has_k4(A, 5) and not has_induced_cycle_ge4(A, 5):
                return True
    return False


agree = True; exist = 0
for E in classes:
    a = sub(K4, E) or sub(H, E)
    b = not (sub(E, gem) or sub(E, B3))
    c = k4_minor(E)
    d = not in_k4free_chordal(E)
    exist += a
    if not (a == b == c == d):
        agree = False; print("DISAGREE", E, a, b, c, d)
print(f"classification: {exist} of 34 classes contain K4 or H; criteria (a)-(d) agree: {agree}")

# ---- 4. H = K4 with edge 01 subdivided by vertex 4
sK4 = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (4, 1)]
print("H isomorphic to subdivided K4:", canon(sK4) == canon(H))
