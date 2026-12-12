"""Minimal xlsx reader (stdlib only). Usage: xlsx.py file.xlsx [sheet_index] -> TSV on stdout."""
import zipfile, re, html, sys
def col2n(c):
    n=0
    for ch in c: n=n*26+ord(ch)-64
    return n-1
def read(path, idx=None):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        s=z.read('xl/sharedStrings.xml').decode()
        ss=[html.unescape(re.sub(r'<[^>]+>','',i)) for i in re.findall(r'<si>(.*?)</si>',s,re.S)]
    wb=z.read('xl/workbook.xml').decode()
    names=re.findall(r'<sheet [^>]*name="([^"]+)"',wb)
    sheets=sorted([n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml',n)],key=lambda n:int(re.findall(r'\d+',n)[0]))
    if idx is None:
        return names
    x=z.read(sheets[idx]).decode()
    rows=[]
    for r in re.findall(r'<row[^>]*>(.*?)</row>',x,re.S):
        row={}
        for m in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)',r,re.S):
            ref,attrs,body=m.groups()
            v=None
            if body:
                vm=re.search(r'<v>(.*?)</v>',body,re.S)
                if 't="s"' in attrs and vm: v=ss[int(vm.group(1))]
                elif 't="inlineStr"' in attrs: v=html.unescape(re.sub(r'<[^>]+>','',body))
                elif vm: v=vm.group(1)
            row[col2n(ref)]=v
        if row:
            mx=max(row); rows.append([row.get(i) or '' for i in range(mx+1)])
    return rows
if __name__=='__main__':
    if len(sys.argv)==2: print(read(sys.argv[1]))
    else:
        for r in read(sys.argv[1],int(sys.argv[2])): print('\t'.join(str(c) for c in r))
