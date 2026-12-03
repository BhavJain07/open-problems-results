# Independent parse of smallsemi data/info8.g.gz: diags, endpositions, IsSelfDualSemigroup, IsMonoidAsSemigroup
# (property lists are stored as first entry + differences; see READ_MOREDATA2TO8 in gap/small.gi).
import gzip, re, sys
src, outdir = sys.argv[1], sys.argv[2]
s = gzip.open(src, 'rt').read().replace('\n', '').replace(' ', '')
def getlist(name):
    m = re.search(r'(?<![A-Za-z0-9])' + name + r':=\[', s)
    i = m.end(); depth = 1; j = i
    while depth:
        if s[j] == '[': depth += 1
        elif s[j] == ']': depth -= 1
        j += 1
    return s[i:j-1]
diags = re.findall(r'\[([0-9,]+)\]', getlist('diags'))
ends = [int(x) for x in getlist('endpositions').split(',')]
print('diags', len(diags), 'endpositions', len(ends), 'last', ends[-1])
assert len(ends) == len(diags) + 1 and ends[0] == 0 and all(a < b for a, b in zip(ends, ends[1:]))
with open(outdir + '/idx8.txt', 'w') as f:
    for d, a, b in zip(diags, ends, ends[1:]):
        dd = d.split(','); assert len(dd) == 8 and dd[0] == '1'
        f.write('%s %d %d\n' % (''.join(dd), a, b))
for prop, fn in [('IsSelfDualSemigroup', 'sd_smallsemi.txt'), ('IsMonoidAsSemigroup', 'mon_smallsemi.txt')]:
    d = [int(x) for x in getlist(prop).split(',')]
    pos = []; c = 0
    for k, x in enumerate(d):
        c = x if k == 0 else c + x
        pos.append(c)
    assert all(a < b for a, b in zip(pos, pos[1:]))
    small = [p for p in pos if p <= ends[-1]]
    print(prop, 'total', len(pos), 'within data8 (<=%d)' % ends[-1], len(small))
    with open(outdir + '/' + fn, 'w') as f:
        f.write('\n'.join(str(p - 1) for p in small) + '\n')   # 0-based library index
