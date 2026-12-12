"""Line-aligned numeric comparison of language versions of the same act.
Numbers are normalised (decimal comma -> point, thin/nbsp/space thousands separators removed).
Reports every line whose multiset of numbers differs from the English line."""
import sys, re, collections
NUM = re.compile(r'(?<![\w])(\d{1,3}(?:[   ]\d{3})+|\d+)(?:[.,](\d+))?')
def nums(s):
    out = []
    for m in NUM.finditer(s):
        a = re.sub(r'[   ]', '', m.group(1)); b = m.group(2)
        out.append(a + ('.' + b if b else ''))
    return collections.Counter(out)
ref = open(sys.argv[1], encoding='utf-8').read().split('\n')
for f in sys.argv[2:]:
    oth = open(f, encoding='utf-8').read().split('\n')
    assert len(oth) == len(ref), (f, len(oth), len(ref))
    for k, (a, b) in enumerate(zip(ref, oth)):
        na, nb = nums(a), nums(b)
        if na != nb:
            print(f'{f.split("_")[-1][:3]} L{k+1}: EN-only {dict(na-nb)} other-only {dict(nb-na)}')
