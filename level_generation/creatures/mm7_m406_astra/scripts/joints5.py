"""Separate pre-existing joint folds from intersections involving any changed triangle."""
from sets5 import *
from contacts import fn
from study import roles,groups
from collections import Counter
m=np.load(D/'mesh_safe.npz')
tri=np.ascontiguousarray(m['src_index'][m['faces']],'i')
changed=(tri!=T[m['sel']]).any(1)
original=np.ascontiguousarray(T,'i')
h=np.empty((10000,2),'i')
def pairs(q,t):
    n=fn(len(t),q.ctypes.data,t.ctypes.data,len(t),len(t),h.ctypes.data,len(h))
    assert n>=0
    return h[:n]
counts={}
for role in roles:
    row=dict(before=0,after=0)
    found=Counter()
    for v in posed(role):
        q=np.ascontiguousarray(v,'d')
        row['before']+=len(pairs(q,original))
        current=pairs(q,tri)
        row['after']+=len(current)
        for i,j in current[changed[current].any(1)]:
            found['/'.join(groups[tri[[i,j],0]])]+=1
    row['changed']=dict(found)
    counts[role]=row
    print(role,row,flush=True)
(out/'folds.json').write_text(json.dumps(counts,indent=2))
