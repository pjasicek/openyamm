"""Indexed mesh contact checks, using positions sampled from the GLB by poses5."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
from collections import Counter
import json,sys
p=Path(__file__).resolve().parents[1]
w=p/'work'
job=w/'s5c'
out=p/'review/s5c'
s=json.loads((w/'sections.json').read_text())
fit=np.load(w/'s4b/surface.npz')
tri,g,v=fit['tri'],fit['tag'],fit['v']
spans=json.loads((job/'spans.json').read_text())

def ids(*tags):return np.unique(tri[np.isin(g,tags)])
arm=ids('Arm','Armlet','Bracer','Hand','Nail')
arm=np.union1d(arm,np.concatenate([np.ravel(r) for a in s['arms'] for r in a]))
trunk=ids('Skin','Bodice','Belt','Scroll','Leather edge','Neck')
trunk=trunk[v[trunk,2]>.9]
hair=ids('Hair')
cape=np.r_[np.ravel(s['Cloak']),np.ravel(s['rails'])]
leg=ids('Leg','Boot','Cuff','Heel','Sole','Stud')
def inspect(level):
    model=np.load(job/f'level{level}.npz')
    x=np.load(job/f'skin{level}.npy',mmap_mode='r')
    pts=model['v']
    cloth=np.load(w/f's5a/tri{level}.npy')[model['cloth_start'].item():]
    t=np.vstack([model['body'],model['head'],cloth])
    def select(group):return t[np.isin(t,group).all(1)]
    parts=dict(arm=select(arm),body=select(trunk),cape=select(cape),panel=select(s['Panel']),
               leg=select(leg),hair=select(hair))
    parts['hair']=parts['hair'][pts[parts['hair'],2].min(1)<1440]
    parts['jaw']=t[(t>=len(v)).all(1)&(pts[t,2].min(1)<1510)]
    armfaces=parts['arm']
    parts['left']=armfaces[v[armfaces,0].mean(1)>0]
    parts['right']=armfaces[v[armfaces,0].mean(1)<0]
    pairs=['left right','arm body','arm cape','arm panel','arm hair','leg cape','leg panel','hair cape','hair body','hair jaw']
    faces={k:f.tolist() for k,f in parts.items()}
    active=np.unique(parts['hair'])
    tips=[active[(v[active,0]*sign>0)&(pts[active,2]<1345)] for sign in (-1,1)]
    report={}
    for key,(a,b) in spans.items():
        worst=Counter()
        examples={}
        gaps=[]
        for i in range(a,b):
            coords=x[i].tolist()
            trees={name:BVHTree.FromPolygons(coords,faces[name],all_triangles=True) for name in parts}
            for pair in pairs:
                u,j=pair.split()
                for r,z in trees[u].overlap(trees[j]):
                    f,h=faces[u][r],faces[j][z]
                    if any(k in h for k in f):continue
                    worst[pair]+=1
                    if pair not in examples:examples[pair]=(i-a,f,h)
            gaps.append([min(trees['body'].find_nearest(coords[k])[3] for k in tip) for tip in tips])
        report[key]=dict(samples=b-a,pairs=dict(worst),witness=examples,
                         gap_min=np.min(gaps,0).tolist(),gap_max=np.max(gaps,0).tolist())
        if worst or key in ('Look','Standing'):
            print(level,key,dict(worst),np.round(np.max(gaps,0),1),flush=True)
            if worst:print(examples,flush=True)
    return report
levels=range(4)
data={level:inspect(level) for level in levels}
(out/'contacts.json').write_text(json.dumps(data,indent=2)+'\n')
