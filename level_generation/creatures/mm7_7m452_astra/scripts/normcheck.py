import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
for src in ('rig','bill'):
    for path in sorted(w.glob(src+'_*.npz')):
        if 'LOD' not in path.name and 'shadow' not in path.name or 'uv' in path.name:continue
        g=np.load(path)
        v,f=g['v'],g['f']
        n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        area=np.zeros_like(v)
        for t in f.T:np.add.at(area,t,n)
        bad=np.flatnonzero(np.linalg.norm(area,axis=1)<4e-11)
        assert not len(bad),path
        print(path.name,len(bad),np.unique(g['mats'][g['mat'][np.isin(f,bad).any(1)]],return_counts=True))
