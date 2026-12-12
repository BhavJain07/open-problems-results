import sys
SRC = './lean-frontiers/standards-audit/ussa1976/src'
for p in ('~/Library/Python/3.9/lib/python/site-packages', SRC):
    if p not in sys.path:
        sys.path.insert(0, p)
