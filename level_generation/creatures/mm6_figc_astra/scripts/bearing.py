"""Distances from the plate lining to the welded shirt, in millimetres."""
from fit_check import *
import ctypes
from multiprocessing import get_context
lib=ctypes.CDLL(str(out/'clearance.so')).gaps
lib.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
lib.restype=None
def distance(samples,tri):
    samples=np.ascontiguousarray(samples,np.float64)
    tri=np.ascontiguousarray(tri,np.float64)
    result=np.empty(len(samples))
    lib(len(samples),samples.ctypes.data,len(tri),tri.ctypes.data,result.ctypes.data)
    return result

def samples(v,t,n=4):
    weights=np.array([[i,j,n-i-j] for i in range(n+1) for j in range(n+1-i)])/n
    return (weights@v[t]).reshape(-1,3)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(V),len(V)))
_,shell=connected_components(graph,directed=False)
shirt=T[shell[T[:,0]]==shell[1772]]
assert shell[1772]==shell[2542]==shell[4516]
def fit(k):
    src=np.load(out/f'{k}_skin.npy',mmap_mode='r')
    # Keep every possible +X parity crossing and every face within the verified distance bound.
    margin=135
    results={}
    for s,(inner,rings,g,u,seam,*_) in enumerate(sides_data):
        neck=T[plate&np.isin(T,np.r_[g[0],u[0]]).all(1)]
        lining=T[plate&np.isin(T,u).all(1)]
        assert len(lining)==56 and len(neck)==18
        records=[]
        for i,v in enumerate(src):
            mail=v[shirt]
            lo,hi=v[np.r_[u.ravel(),g.ravel()]].min(0)-margin,v[np.r_[u.ravel(),g.ravel()]].max(0)+margin
            mail=mail[((mail.max(1)>=lo).all(1))&((mail.min(1)[:,1:]<=hi[1:]).all(1))]
            rim=distance(samples(v,neck,6),mail)
            underside=distance(samples(v,lining,6),mail)
            hem=distance(samples(v,T[plate&np.isin(T,u).any(1)&np.isin(T,g).any(1)]),mail)
            assert max(abs(d).max() for d in (rim,underside,hem))<margin
            records.append([rim.max(),underside.max(),min(0,rim.min(),underside.min(),hem.min())])
        rows=np.array(records)
        results['LR'[s]]=dict(neck=float(rows[:,0].max()),underside=float(rows[:,1].max()),
                              minimum=float(rows[:,2].min()),frames=len(rows),
                              worst=[int(rows[:,0].argmax()),int(rows[:,1].argmax()),int(rows[:,2].argmin())])
    print(k,[(round(v['neck'],2),round(v['underside'],2),round(v['minimum'],2)) for v in results.values()],flush=True)
    return results

if __name__=='__main__':
    with get_context('fork').Pool(5) as pool:
        report=dict(zip(roles,pool.map(fit,roles)))
    (P/'review/s8/clearance.json').write_text(json.dumps(report,indent=2))
    contacts=json.loads((P/'review/s8/fit.json').read_text())
    assert not any(d['contacts'] for d in contacts.values())
    assert all(np.isfinite([v["neck"],v["underside"],v["minimum"]]).all() for r in report.values() for v in r.values())
