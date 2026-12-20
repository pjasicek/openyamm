from fit import *
import ctypes as C
from collections import Counter
fn=C.CDLL(str(W/'pairs.so')).pairs
fn.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int]
def hits(v,t=T):
    v=np.ascontiguousarray(v,'d')
    t=np.ascontiguousarray(t,'i')
    result=np.zeros((10000,2),'i')
    n=fn(len(t),v.ctypes.data,t.ctypes.data,len(T),len(t),result.ctypes.data,len(result))
    assert n>=0
    return result[:n]
if __name__=='__main__':
    for name in ['high','closed','cut','stride','lookLup','lookRdown']:
        v=np.load(W/f'fit_{name}.npz')['v']
        h=hits(v)
        print(name,len(h),Counter((str(tags[a]),str(tags[b])) for a,b in h))
        for a,b in h[:2]:
            print(a,b,T[a],T[b],v[T[a]].mean(0).round(),v[T[b]].mean(0).round())
