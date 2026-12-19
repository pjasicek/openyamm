"""Sample the nearest point of the bind surface, with one sample pattern per triangle."""
from pathlib import Path
import numpy as np,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
w=p/'work'
q=np.load(w/'bound.npz')
bake='bake' in sys.argv
for key in ('body','head','wand'):
    a=np.load(w/f'{key}_uv.npz')
    uv=a['uv']*[1,-1]+[0,1]
    if key=='wand':
        r=np.load(w/'wand.npz')
        v,t=r['v'],r['tri']
    else:
        v,t=q['v']*1000,q['tri'][a['which']]
    tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
    b=v[t]
    inv=np.linalg.pinv(b[:,1:]-b[:,:1])
    for l in [2,3]:
        cuts=dict(np.load(w/f'cuts{l}.npz'))
        f=cuts[key] if key in cuts else np.vstack([v for k,v in cuts.items() if k not in ('wand','head')])
        if 'library' in sys.argv:
            lib=np.load(w/f'library{l}.npz')
            region=lib['regions']
            sel=~np.isin(region,['head','wand']) if key=='body' else region==key
            f=lib['faces'][sel]
        weights=np.array([[1/3]*3]+[[i/6,j/6,1-(i+j)/6] for i in range(7) for j in range(7-i) if (i,j)!=(2,2)])
        if bake:
            plan=np.load(w/f'{key}{l}_plan.npz')
            f=f[plan['patch']]
            if not len(f):continue
            n=int(plan['size'])
            weights=np.array([[1-(i+j)/n,i/n,j/n] for i in range(n+1) for j in range(n+1-i)])
        points=weights@v[f]
        flat=points.reshape(-1,3)
        idx=np.empty(len(flat),int)
        nearest=np.empty_like(flat)
        for k,pos in enumerate(flat):
            pt,_,idx[k],_=tree.find_nearest(pos)
            nearest[k]=pt
        bary=np.einsum('ij,ijk->ik',nearest-b[idx,0],inv[idx])
        lookup=uv[idx,0]+np.einsum('ij,ijk->ik',bary,uv[idx,1:]-uv[idx,:1])
        suffix='bake' if bake else 'proj'
        np.savez(w/f'{key}{l}_{suffix}.npz',f=f,weights=weights,idx=idx.reshape(points.shape[:2]),uv=lookup.reshape(*points.shape[:2],2))
