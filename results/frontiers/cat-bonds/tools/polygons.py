"""Polygon-validity audit of the coordinate lists printed in the public offering documents.

Run: python3 -I tools/polygons.py   (from the cat-bonds directory)
Writes results/polygons.json and prints a report.
"""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import P, Q, self_intersections, edges, line_intersection, shoelace2, winding_number, \
    on_boundary, inside_closed, winding_number_parity, proper_crossing
from fractions import Fraction as F

# --- Clauses quoted verbatim from the documents (see data/docs) -------------------------------
DOCS = {
 'MX24_ATL': dict(
   doc='IBRD CAR Mexico 2024, Prospectus Supplement dated April 3, 2024 (ft2024-XS2799645788.pdf), PT-19',
   clause='"Atlantic Covered Area" means the region formed by the coordinates in latitude (+ for north, - for '
          'south) and longitude (+ for east, - for west) within the area delineated by the following latitudes / '
          'longitudes: (i) +30o/-98o, (ii) +30o/-86o, (iii) +19o/-98o, (iv) +15o/-91o and (v) +15o/-86o',
   pts=[(30, -98), (30, -86), (19, -98), (15, -91), (15, -86)]),
 'MX24_PAC': dict(
   doc='IBRD CAR Mexico 2024 Class D, Final Terms dated May 1, 2024 (ft2024-XS2809694198.pdf), p.15',
   clause='"Covered Area" means the region formed by the coordinates ... within the area delineated by the '
          'following latitudes / longitudes: (i) +33o/-118o, (ii) +33o/-112o, (iii) +14o/-118o , (iv) '
          '+10o/-87.5o, (v) +19o/-102o , and (vi) +16.25o/-94o.',
   pts=[(33, -118), (33, -112), (14, -118), (10, '-87.5'), (19, -102), ('16.25', -94)]),
 'MX24_EQ': dict(
   doc='IBRD CAR Mexico 2024, Prospectus Supplement dated April 3, 2024, PT-17',
   clause='"Earthquake Covered Area" means the area delineated by the following latitudes and longitudes (and '
          'shown by the graphic below), which is within the regions of the United Mexican States, Guatemala, '
          'Belize, El Salvador, Nicaragua, Honduras, California, Arizona, New Mexico and Texas (36o, -120.5o), '
          '(36o, -112o), (27o, -96o), (27o, -84o), (11o,-84o), (11o, -120.5o).',
   pts=[(36, '-120.5'), (36, -112), (27, -96), (27, -84), (11, -84), (11, '-120.5')]),
 'CL23': dict(
   doc='IBRD CAR Chile 2023, HKEX listing document 2023032800239.pdf, PT-13',
   clause='"Covered Area" means the area delineated by latitudes -44.0o and -16.0o and by longitudes -76.0o and '
          '-68.0o, which is within the region of Chile, Peru, Bolivia, and Argentina.',
   pts=[(-16, -76), (-16, -68), (-44, -68), (-44, -76)]),
}

# Named places used as witnesses (coordinates from standard gazetteers; the place->country fact is
# geographic, not proved).  Each is chosen well inside the named jurisdiction.
WITNESS = {
  'Searchlight, Nevada, USA': ('35.465', '-114.919'),
  'Boulder City, Nevada, USA': ('35.979', '-114.832'),
  'Sandino, Pinar del Rio, Cuba': ('22.081', '-84.209'),
  'Cabo San Antonio, Cuba': ('21.866', '-84.952'),
  'La Cruz, Guanacaste, Costa Rica': ('11.073', '-85.630'),
  'Los Chiles, Alajuela, Costa Rica': ('11.033', '-84.714'),
}


def poly(key):
    return [P(a, b) for a, b in DOCS[key]['pts']]


def simple_orderings(pts):
    """All cyclic orders (up to rotation/reflection) of the vertex set that give a simple polygon."""
    first, rest = pts[0], pts[1:]
    seen, out = set(), []
    for perm in itertools.permutations(rest):
        cyc = (first,) + perm
        key = min(cyc[1:], cyc[:0:-1])  # reflection canonical
        if (cyc[1], cyc[-1]) > (cyc[-1], cyc[1]):
            continue
        if self_intersections(list(cyc)) == []:
            out.append(list(cyc))
    return out


def fmt(p):
    return f'({float(p[0]):.4f}, {float(p[1]):.4f})'


def main():
    res = {}
    for key in DOCS:
        pg = poly(key)
        si = self_intersections(pg)
        r = dict(doc=DOCS[key]['doc'], listed=[(str(a), str(b)) for a, b in pg], self_intersections=[])
        for i, j in si:
            (a, b), (c, d) = edges(pg)[i], edges(pg)[j]
            x, _ = line_intersection(a, b, c, d)
            r['self_intersections'].append(dict(edge_i=i, edge_j=j, point=(str(x[0]), str(x[1]))))
        so = simple_orderings(pg)
        r['simple_orderings'] = [[(str(a), str(b)) for a, b in o] for o in so]
        r['simple_ordering_areas_deg2'] = [str(abs(shoelace2(o)) / 2) for o in so]
        res[key] = r
        print(f'== {key}: listed order self-intersecting edge pairs: {si}')
        for s in r['self_intersections']:
            print('   crossing at', s['point'], '=', fmt(tuple(map(F, s['point']))))
        print(f'   simple orderings of the same vertex set: {len(so)}')
        for o, ar in zip(so, r['simple_ordering_areas_deg2']):
            print('     ', [tuple(map(float, v)) for v in o], 'area', float(F(ar)))
    # Witness points for the Mexico earthquake covered area vs its textual description.
    eq = poly('MX24_EQ')
    res['MX24_EQ']['witnesses'] = {}
    for name, (la, lo) in WITNESS.items():
        p = P(la, lo)
        ins = inside_closed(eq, p)
        res['MX24_EQ']['witnesses'][name] = ins
        print(f'   MX24_EQ contains {name} {la},{lo}: {ins}')
    # Listed-order Atlantic / Pacific polygon: what the even-odd and nonzero rules give vs the intended region.
    for key, probe in [('MX24_ATL', [('17.5', '-88.5'), ('21', '-87'), ('18.5', '-94'), ('25', '-90')]),
                       ('MX24_PAC', [('20', '-106'), ('15', '-100'), ('25', '-112'), ('12', '-95')])]:
        pg = poly(key)
        res[key]['probes'] = {}
        for la, lo in probe:
            p = P(la, lo)
            wn = winding_number(pg, p)
            eo = winding_number_parity(pg, p)
            res[key]['probes'][f'{la},{lo}'] = dict(winding=wn, evenodd=eo)
            print(f'   {key} probe ({la},{lo}): winding={wn} evenodd={eo}')
    os.makedirs('results', exist_ok=True)
    json.dump(res, open('results/polygons.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
