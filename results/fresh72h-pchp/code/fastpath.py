import ctypes, os
_lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'libfastpath.so'))
def find_pchp(n, col):
    arr = (ctypes.c_int * (n*n))(*[col[i][j] for i in range(n) for j in range(n)])
    out = (ctypes.c_int * (4*n))()
    r = _lib.find_pchp(n, arr, out)
    if r == 1: return [(out[2*t], out[2*t+1]) for t in range(2*n-1)]
    if r == 0: return None
    raise RuntimeError('node limit')
