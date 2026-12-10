"""Convert Brian Smith's Haskell addition-chain notation (from his HTML page) into acc text.

Usage: python3 -I haskell_chain2acc.py page.html outdir
Writes <outdir>/<functionName>.acc for each 'fooExponent double add one =' block.
"""
import re, sys, html


def page_text(path):
    s = open(path).read()
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<style.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(s)


def conv_body(body):
    body = body.replace('`andThen`', ' ')
    ops = []
    for m in re.finditer(r'nth\s+double\s+(\(\s*[\d\s+]+\)|\d+)|add\s+([A-Za-z_][\w]*)', body):
        if m.group(1):
            ops.append(('d', eval(m.group(1))))
        else:
            ops.append(('a', m.group(2)))
    # final argument = last identifier in body not consumed by an op
    rest = re.sub(r'nth\s+double\s+(\(\s*[\d\s+]+\)|\d+)|add\s+[A-Za-z_][\w]*', ' ', body)
    names = re.findall(r'[A-Za-z_]\w*', rest)
    assert len(names) == 1, (body, names)
    e, last_add, simple = names[0], False, True
    for kind, v in ops:
        if kind == 'd':
            if v == 0:
                continue
            if last_add:
                e = f'({e})'
            if v == 1 and simple:
                e = f'2*{e}'
            else:
                e = f'{e} << {v}'
            last_add = False; simple = False
        else:
            e = f'{e} + {v}'; last_add = True; simple = False
    return e


def convert(block):
    lines = []
    let, inn = block.split('\n  in', 1)
    let = let.split('let', 1)[1]
    for m in re.finditer(r'^\s*([A-Za-z_]\w*)\s*=(.*?)(?=^\s*[A-Za-z_]\w*\s*=|\Z)', let, flags=re.S | re.M):
        name, body = m.group(1), m.group(2)
        if name in ('x1', '_1') and body.strip() == 'one':
            continue
        lines.append(f'{name} = {conv_body(body)}')
    ret = conv_body(inn)
    text = '\n'.join(lines) + f'\nreturn {ret}\n'
    text = re.sub(r'\bx1\b', '1', text)
    text = re.sub(r'(?<![\w])_1(?![\w])', '1', text)
    return text


if __name__ == '__main__':
    s = page_text(sys.argv[1])
    for m in re.finditer(r'\n(\w+Exponent) double add one =\n(.*?)\n-{10,}', s, flags=re.S):
        out = f'{sys.argv[2]}/{m.group(1)}.acc'
        open(out, 'w').write(convert(m.group(2)))
        print(out)
