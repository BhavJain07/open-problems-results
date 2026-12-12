import re, sys, html
x = open(sys.argv[1], encoding='utf-8').read()
# split by appendix DIV9
parts = re.split(r'(?=<DIV9 )', x)
for p in parts:
    m = re.search(r'<HEAD>Appendix ([A-Z]) to Part 50', p)
    if not m: continue
    t = re.sub(r'<(P|HEAD|HD1|HD2|HD3|FP|TR|ROW)[^>]*>', '\n', p)
    t = re.sub(r'<(ENT|TD|TH)[^>]*>', ' | ', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    open(sys.argv[2] + '/app_' + m.group(1) + '.txt', 'w').write(t)
    print(m.group(1), len(t))
