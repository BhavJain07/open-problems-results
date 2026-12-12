import sys, xml.etree.ElementTree as ET
t = ET.parse(sys.argv[1]).getroot()
out = []
def text(e):
    return ''.join(e.itertext())
for e in t.iter():
    if e.tag in ('P','HD','FP','SECTNO','SUBJECT','GPOTABLE','ROW','TTITLE'):
        if e.tag=='ROW':
            out.append(' | '.join(' '.join(text(c).split()) for c in e))
        elif e.tag=='GPOTABLE':
            out.append('[TABLE]')
        else:
            out.append(' '.join(text(e).split()))
open(sys.argv[2],'w').write('\n'.join(out))
