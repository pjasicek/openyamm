"""Evaluate and select the smallest wing-outline change meeting the down- and up-switch limits on both sides."""
from common import *
from surface import *
from switches import render,rgba,score
from glb import Glb as Raw
import itertools,os
from scipy.spatial import cKDTree
m=Model(Glb(P/'work/stage/roots/after/worlds/mm6/models/mm6_bat.glb'))
mesh=surfaces(m)
if '--keep' in sys.argv:mesh=surfaces(Model(Glb(OUT)))
field=np.load(P/'work/far-fit.npz');tree=cKDTree(field['position']);a=mesh[2]
dx=field['delta'][tree.query(a.xyz)[1]]
cases=[]
for t in [0,.24,.49]:
    pal=palette(m,'Fly',t);p1=mesh[1].skin(pal);box=[]
    for j,M in enumerate(pal):
        v=mesh[0].xyz[((mesh[0].j==j)&(mesh[0].w>0)).any(1)]
        corners=np.array(list(itertools.product(*zip(v.min(0),v.max(0)))))
        box.extend(corners@M[:3,:3].T+M[:3,3])
    lo,hi=np.min(box,axis=0),np.max(box,axis=0);mid=(lo+hi)*.5;diam=np.linalg.norm(hi-lo)
    for view in [[.78,.16,.75],[-.78,.16,.75],[-.25,-.85,.45]]:
        for size in [180,220]:
            args=(view,mid,diam,size,diam*(.5+700/size));covered,_,s=render(mesh[1],p1,*args)
            cases.append((pal,args,rgba(covered,[128,128,128],s),t,view,size))
records=[]
for gain in [0,-.8,-.4,-.2,.2,.4]:
    a.h=np.c_[a.xyz+dx*gain,np.ones(len(dx))]
    values=[]
    for pal,args,im,t,view,size in cases:
        c,_,s=render(a,a.skin(pal),*args);values.append(score(im,rgba(c,[128,128,128],s))[0])
    records.append(dict(gain=gain,max_down=max(values[::2]),max_up=max(values[1::2]),mean=np.mean(values)))
    print(records[-1],flush=True)
if '--probe' in sys.argv:sys.exit(0)
passing=[r for r in records if r['max_down']<=6 and r['max_up']<=6]
chosen=min(passing,key=lambda r:r['gain']) if passing else min(records,key=lambda r:max(r['max_down'],r['max_up']))
assert chosen['gain']>0
g=Raw(OUT)
for l in (2,6):
    pr=g.doc['meshes'][l]['primitives'][0];idx=pr['attributes']['POSITION'];v=g.accessor(idx);dist,owner=tree.query(v)
    g.set_accessor(idx,v+field['delta'][owner]*chosen['gain'])
tmp=OUT.with_suffix('.tmp');g.save(tmp);os.replace(tmp,OUT)
save(P/'review/far-refinement.json',dict(steps=records,chosen=chosen,max_shift_mm=float(np.linalg.norm(dx,axis=1).max()*chosen['gain']*1000)))
