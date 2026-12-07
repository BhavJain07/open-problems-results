def canon(p):
    m={}; out=[]
    for c in p:
        if c not in m: m[c]=chr(65+len(m))
        out.append(m[c])
    return "".join(out)
def rcanon(p): return min(canon(p),canon(p[::-1]))
