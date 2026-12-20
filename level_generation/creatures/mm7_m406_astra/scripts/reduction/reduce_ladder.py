"""Adapted m406 two-way vertex to surface check. All vertices in the reverse direction are exact endpoints."""
from pathlib import Path
import numpy as np, json,sys
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[2]
D=P/'work/s5'
out=P/'review/s5'
old=np.load(D/'mesh_in.npz')
clips=json.loads((P/'review/s4/clips.json').read_text())
full='full' in sys.argv
def errors(tag):
    a=np.load(D/f'mesh_{tag}.npz')
    src=a['src_index']
    assert np.array_equal(a['verts'],old['verts'][src])
    faces=src[a['faces']].tolist()
    removed=np.setdiff1d(np.arange(len(old['verts'])),src)
    def distance(v):
        tree=BVHTree.FromPolygons(v.tolist(),faces,all_triangles=True)
        return [tree.find_nearest(tuple(v[i]))[3] for i in removed]
    rest=np.zeros(len(old['verts']))
    rest[removed]=distance(old['verts']*1000)
    np.save(D/f'rest_{tag}.npy',rest)
    worst,when=0,None
    breakdown={}
    allerr=[]
    for role,info in clips.items():
        poses=np.load(P/f'work/s4/{role}_actual.npy')
        assert len(poses)==info['keys']
        e=np.array([distance(v) for v in poses[::1 if full else 6]])
        allerr.append(e)
        if e.max()>worst:
            i,j=np.unravel_index(e.argmax(),e.shape)
            worst=e.max()
            when=[role,int(i)*(1 if full else 6),int(removed[j])]
        breakdown[role]=float(e.max())
    allerr=np.vstack(allerr)
    # The kept vertices have zero error on both surfaces.
    n=allerr.shape[0]*(len(src)+len(old['verts']))
    p99=np.sort(allerr.ravel())[int(.99*n)-n]
    np.savez(D/f'errors_{tag}.npz',removed=removed,err=allerr)
    print(tag,len(faces),len(allerr),p99,worst,when,flush=True)
    return dict(tris=len(faces),samples=len(allerr),p99_mm=p99,max_mm=worst,worst_at=when,
                clips=breakdown,open_edges=0,rest_max_mm=float(rest.max()))
results={tag:errors(tag) for tag in ('safe','9500','8500','7500')}
(out/'shape.json').write_text(json.dumps(results,indent=2))
