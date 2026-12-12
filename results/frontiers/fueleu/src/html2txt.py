"""Convert an EUR-Lex/Cellar XHTML file to plain text, one block per line; tables as tab-separated rows."""
import sys, html.parser
class P(html.parser.HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.buf=[]; s.skip=0; s.cell=[]; s.row=None
    def flush(s):
        t=' '.join(''.join(s.buf).split())
        if t: s.out.append(t)
        s.buf=[]
    def handle_starttag(s,tag,a):
        if tag in('style','script'): s.skip+=1
        if tag=='tr': s.flush(); s.row=[]
        elif tag in('td','th'): s.buf=[]
        elif tag in('p','div','br','h1','h2','h3','li') and s.row is None: s.flush()
        elif tag in('p','br') and s.row is not None: s.buf.append(' ')
        if tag=='sub': s.buf.append('_')
        if tag=='sup': s.buf.append('^')
    def handle_endtag(s,tag):
        if tag in('style','script'): s.skip-=1
        if tag in('td','th') and s.row is not None:
            s.row.append(' '.join(''.join(s.buf).split())); s.buf=[]
        elif tag=='tr' and s.row is not None:
            s.out.append('\t'.join(s.row)); s.row=None; s.buf=[]
        elif tag in('p','div','h1','h2','h3','li') and s.row is None: s.flush()
    def handle_data(s,d):
        if not s.skip: s.buf.append(d)
p=P(); p.feed(open(sys.argv[1],encoding='utf-8').read()); p.flush()
print('\n'.join(p.out))
