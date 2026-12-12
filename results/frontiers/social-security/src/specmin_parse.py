import re, json, sys
t=open(sys.argv[1]).read().replace('\n',' ')
t=re.sub(r'\s+',' ',t)
start=t.find('1. June 1979')
t=t[start:]
secs=re.split(r'(?<![\d.])(\d{1,2})\. ((?:January|June|July|December|Jan|Jul|Dec)[a-z]* \d{4} ?-? ?[A-Za-z]* ?\d{0,4})',t)
table={}  # label -> {n:value}
for i in range(1,len(secs),3):
    body=secs[i+2]
    hdr=re.findall(r'(JANUARY|JAN|JUNE|JUN|JULY|JUL|DECEMBER|DEC)\.?\s*(\d{4})\s*(PIA|MAX)',body.upper())
    labels=[f'{m}-{y}-{k}' for m,y,k in hdr]
    if not labels: continue
    # rows
    toks=[x.strip() for x in body.split('|')]
    k=len(labels); j=0
    # skip header tokens
    while j<len(toks) and not re.fullmatch(r'11',toks[j]): j+=1
    while j<len(toks):
        if re.fullmatch(r'1[1-9]|2\d|30',toks[j]) and j+k<len(toks)+1:
            n=int(toks[j]); vals=toks[j+1:j+1+k]
            for lab,v in zip(labels,vals): table.setdefault(lab,{})[n]=v
            j+=1+k
        else: j+=1
json.dump(table,open(sys.argv[2],'w'),indent=0)
for k in table: print(k,len(table[k]),table[k].get(11),table[k].get(30))
