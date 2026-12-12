import re, glob, json, sys, os
from fractions import Fraction as F
D=sys.argv[1]
def rows(txt):
    # returns list of (year,max,avg,factor)
    out=[]
    for m in re.finditer(r'\|\s*(\d{4})\s*\|\s*\$?([\d,]+)\s*\|\s*\$?([\d,.]+)\s*\|[^|]*\|[^|]*\|\s*([\d]+\.\d+)\s*\|', txt):
        out.append((int(m.group(1)),int(m.group(2).replace(',','')),m.group(3),m.group(4)))
    return out
charts={}
t=open(D+'/0300605925.txt').read().replace('\n',' ')
parts=re.split(r'Eligibility Year (\d{4})',t)
for i in range(1,len(parts),2):
    charts[int(parts[i])]=rows(parts[i+1])
for f in sorted(glob.glob(D+'/03006059[2-4][0-9].txt')):
    n=int(os.path.basename(f)[7:10])
    if n<926: continue
    t=open(f).read().replace('\n',' ')
    m=re.search(r'Indexing Factors for (\d{4}) Eligibility',t)
    charts[int(m.group(1))]=rows(t)
json.dump({k:v for k,v in charts.items()},open(sys.argv[2],'w'))
for k in sorted(charts): print(k,len(charts[k]), charts[k][:1], charts[k][-1:])
