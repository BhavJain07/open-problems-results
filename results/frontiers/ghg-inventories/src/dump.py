import sys
sys.path.insert(0, './lean-frontiers/ghg-inventories/src')
import xlsx
wb = xlsx.Workbook(sys.argv[1])
names = sys.argv[2:] or list(wb.sheets)
for nm in names:
    d = wb.read(nm)
    print('=== ', nm)
    rows = sorted(set(r for r, c in d))
    for r in rows:
        print(r, ' | '.join(xlsx.num2col(c) + ':' + d[(r, c)][1][:24].replace('\n', ' ') for c in sorted(cc for rr, cc in d if rr == r)))
