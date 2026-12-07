import sys
def fix(m,start,N):
    w=start
    while len(w)<N: w="".join(m[c] for c in w)
    return w[:N]
N=int(sys.argv[2])
if sys.argv[1]=="vtm": print(fix({'2':'210','1':'20','0':'1'},'2',N))
if sys.argv[1]=="dej": print(fix({'a':'abcacbcabcbabcacbca','b':'bcabacabcacbcabacab','c':'cabcbabcabacabcbabc'},'a',N))
if sys.argv[1]=="leech": print(fix({'0':'0121021201210','1':'1202102012021','2':'2010210120102'},'0',N))
