import re,sys,html
def parse(fn):
    s=open(fn).read()
    rows={}
    for tr in re.findall(r'<tr><th align="left"><i>t</i>&#160;=&#160;(\d+)</th>(.*?)</tr>',s,re.S):
        t=int(tr[0]); cells=re.findall(r'<td[^>]*>(.*?)</td>',tr[1],re.S)
        rows[t]=[html.unescape(re.sub('<[^>]*>','',c)).strip() for c in cells]
    return rows
if __name__=='__main__':
    for fn in sys.argv[1:]:
        r=parse(fn); print(fn)
        for t in sorted(r):
            if t<=8: print(t, r[t][:22])
