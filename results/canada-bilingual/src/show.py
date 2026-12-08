"""python3 -I src/show.py CODE path/like/162/10.1  -> whole EN and FR text of that provision"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xml.etree.ElementTree as ET
import align as A
code, path = sys.argv[1], sys.argv[2].split('/')
fr_code = code.replace('SOR-', 'SOR-')
for lang, d in (('en', 'eng'), ('fr', 'fra')):
    root = ET.parse(f'data/{d}/{code}.xml').getroot()
    A.LANG['cur'] = lang
    node = A.sections(root).get(path[0])
    for k in path[1:]:
        if node is None: break
        node = A.children_units(node).get(k)
    print(f'=== {lang.upper()} {"/".join(path)}')
    print(A.whole_text(node)[:int(sys.argv[3]) if len(sys.argv) > 3 else 3000] if node is not None else 'NOT FOUND')
