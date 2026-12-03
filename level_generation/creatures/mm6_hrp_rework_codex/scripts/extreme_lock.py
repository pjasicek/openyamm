"""Protect the complete source fan on both sides of any large posed collapse error."""
from pathlib import Path
import numpy as np,sys,json
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
src=(P/'scripts/lod_checks.py').read_text();exec(src[:src.index("src=P/'work/before_rework")])
a=Raw(P/'work/before_rework/mm6_hrp.glb');b=Raw(P/'work/reduced.glb');m=Model(Glb(P/'work/before_rework/mm6_hrp.glb'))
def get(g,k):
    primitives=g.doc['meshes'][0]['primitives'];g.doc['meshes'][0]['primitives']=[primitives[k]]
    t=arrays(g,0);g.doc['meshes'][0]['primitives']=primitives;return t
r=json.loads((P/'work/geometry-trial.json').read_text());worst=max(r,key=lambda q:q['max_mm'])
for k,name in [(0,'body'),(2,'wings')]:
    orig=get(a,k);red=get(b,k);keep=np.load(P/f'work/lock_{name}.npy');old=keep.sum()
    for role,t in [(None,0),(worst['role'],worst['t']),('Attack',1.181),('Dead',0),('Hit',.54)]:
        pal=m.world(m.sample(role,t) if role else {})[m.joints]@m.inverse_binds
        aa,bb=skin(orig,pal),skin(red,pal);bad=[]
        for x,tr,y,to,rest in [(aa,orig[1],bb,red[1],orig[0]),(bb,red[1],aa,orig[1],red[0])]:
            samples=np.r_[x,x[tr].mean(1)]
            err=distances(samples,y,to)
            if err.max()>.025:
                sel=np.flatnonzero(err>.025)
                pts=np.r_[rest,rest[tr].mean(1)][sel];bad.extend(pts)
                ids=sel[sel>=len(x)]-len(x)
                if len(ids):bad.extend(rest[tr[ids]].reshape(-1,3))
                print(name,role,float(err.max()*1000),len(sel),pts[0].round(3),flush=True)
        if bad:
            keep|=(cKDTree(np.array(bad)).query(orig[0])[0]<.055)[orig[1]].any(1)
    np.save(P/f'work/lock_{name}.npy',keep)
    print(name,'new locked faces',keep.sum()-old,flush=True)
