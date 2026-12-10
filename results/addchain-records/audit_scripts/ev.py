# tiny exponent tracker: values are exponents; counts S and M
class C:
    def __init__(s): s.S=0; s.M=0
    def sq(s,a,k=1): s.S+=k; return a<<k
    def mul(s,a,b): s.M+=1; return a+b
    def sm(s,a,k,b): return s.mul(s.sq(a,k),b)
    def rep(s,v,N): 
        print("value ok" if v==N else "VALUE MISMATCH %x"%v, "S=%d M=%d total=%d"%(s.S,s.M,s.S+s.M))
