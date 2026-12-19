"""Check the reduced topology in every half-frame of the Blender master."""
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import json,sys
from collections import defaultdict

p=Path(__file__).resolve().parents[1]
work=p/'work'
folder=work/'light'/sys.argv[sys.argv.index('--')+1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb
model=Glb(folder/'pfem.glb' if (folder/'pfem.glb').exists() else folder/'reduced.glb')
bind=np.load(work/'bound.npz')
v=bind['v']
lookup=KDTree(len(v))
for i,x in enumerate(v):lookup.insert(x,i)
lookup.balance()
tags=bind['tag']
t=bind['tri']
groups=np.full(len(v),'body',dtype='U12')
for label,names in [
    ('belt',['Belt','Brass']),('hair',['Hair','Braid','Tie','Band']),('arm',['Arm','Cuff']),
    ('sleeve',['Sleeve']),('lining',['Lining']),('leg',['Calf','Strap','Shoe','Foot','Sole']),
    ('skirt',['Skirt','Hem lower','Hem upper']),('hand',['Hand','Nail'])]:
    groups[t[np.isin(tags,names)]]=label
groups[(groups=='hand')&(v[:,0]>0)]='hand2'
report={}
for level in ([1,2,3] if 'quick' in sys.argv else range(4)):
    tris=[]
    for pr in model.json['meshes'][level]['primitives']:
        xyz=model.accessor(pr['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
        ids=[]
        for point in xyz:
            _,i,d=lookup.find(point)
            assert d<1.e-6
            ids.append(i)
        tris.extend(np.array(ids)[model.accessor(pr['indices']).astype(int).reshape(-1,3)])
    faces=np.array(tris)
    idx,local=np.unique(faces,return_inverse=True)
    tri=local.reshape(-1,3).tolist()
    sets=[set(face) for face in tri]
    kinds=[max(sorted(set(row)),key=row.count) for row in groups[faces].tolist()]
    hands=[faces[np.array(kinds)==name] for name in ['hand','hand2']]
    clips={}
    problem=defaultdict(set)
    for clip in ['Standing','Walking','Running','Fidget','Attack','Hit','Death','Dead']:
        motion=np.load(work/(clip+'.npy'),mmap_mode='r')
        faults=defaultdict(set)
        floors=[]
        clearance=[]
        for j,q in enumerate(motion):
            floor=q[idx,2].min()
            floors.append([floor*1000,(floor-q[:,2].min())*1000])
            tree=BVHTree.FromPolygons(q[idx].tolist(),tri,all_triangles=True)
            for a,b in tree.overlap(tree):
                if a<b and sets[a].isdisjoint(sets[b]):
                    pair='/'.join(sorted((kinds[a],kinds[b])))
                    faults[pair].add(j/2)
                    problem[pair].update(faces[a])
                    problem[pair].update(faces[b])
            if clip=='Standing':
                body=BVHTree.FromPolygons(q.tolist(),hands[0].tolist(),all_triangles=True)
                clearance.append(min(body.find_nearest(Vector(x))[3] for x in q[np.unique(hands[1])])*1000)
        data=clips[clip]=dict(samples=len(motion),faults={k:sorted(f) for k,f in faults.items()},
            floor_mm=[float(f) for f in (np.min(floors,axis=0)[0],np.max(floors,axis=0)[0])],
            lift_mm=float(np.max(np.array(floors)[:,1])))
        if clearance:data['clasp_mm']=[min(clearance),max(clearance)]
        print(level,clip, {k:len(f) for k,f in faults.items()},data.get('clasp_mm',''),flush=True)
    report[level]=dict(clips=clips,vertices={k:sorted(map(int,vv)) for k,vv in problem.items()})
(folder/'contacts.json').write_text(json.dumps(report,indent=2)+'\n')
