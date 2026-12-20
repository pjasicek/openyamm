"""Use the stored Sword motion and the exported skins to test shaft contact through every reduced clip."""
from pathlib import Path
import numpy as np,json,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Glb
body=Glb(p/'export/mm7_m322_astra.glb')
staff=Glb(p.parents[2]/'assets_source/worlds/mm7/models/mm7_m322_staff.glb')
data=np.load(p/'work/motion.npz')
motion=np.load(p/'work/sampled.npz')
clips=json.loads((p/'review/s4/gate.json').read_text())['clips']
def get(g,prim):
    t=g.accessor(prim['indices']).astype(int).reshape(-1,3)
    v=g.accessor(prim['attributes']['POSITION'])[:,[0,2,1]]*[1000,-1000,1000]
    return v,t
s=data['names'].tolist().index('Sword')
report={}
# At LOD0 the full surface and staff were already tested in contact.py.
for level in (1,2,3):
    verts,tri,weights,joints=[],[],[],[]
    for prim in body.json['meshes'][level]['primitives']:
        v,t=get(body,prim)
        tri.extend((t+len(verts)).tolist())
        verts.extend(v)
        joints.extend(body.accessor(prim['attributes']['JOINTS_0']).astype(int))
        weights.extend(body.accessor(prim['attributes']['WEIGHTS_0']))
    v=np.array(verts)
    j,w=np.array(joints),np.array(weights)
    local=v[:,None]-1000*data['h'][j]
    wood,faces=get(staff,staff.json['meshes'][level]['primitives'][0])
    faces=faces.tolist()
    # The Sword bind basis already includes glTF to Blender conversion.
    pole=(wood[:,[0,2,1]]*[1,1,-1])@data['basis'][s].T
    assert np.ptp(pole,axis=0).max()>1200
    log=report[level]={}
    for name in clips:
        X,R=motion[name+'X'],motion[name+'R']
        hits=[]
        floor=[]
        for k,r in enumerate(R):
            q=(w[:,:,None]*(np.einsum('nkij,nkj->nki',r[j],local)+X[k,j])).sum(1)
            stick=pole@r[s].T+X[k,s]
            floor.append(stick[:,2].min())
            a=BVHTree.FromPolygons((q*.001).tolist(),tri,all_triangles=True)
            b=BVHTree.FromPolygons((stick*.001).tolist(),faces,all_triangles=True)
            pairs=a.overlap(b)
            if pairs:hits.append([k,len(pairs),q[tri[pairs[0][0]]].mean(0).round().tolist()])
        log[name]=dict(minimum_mm=float(min(floor)),samples=len(X),hits=hits)
        print(level,name,len(X),min(floor),len(hits),hits[:1],flush=True)
(p/'review/s4/staff.json').write_text(json.dumps(report,indent=2))
for info in report.values():
    for clip in info.values():assert clip['minimum_mm']>-20 and not clip['hits']
