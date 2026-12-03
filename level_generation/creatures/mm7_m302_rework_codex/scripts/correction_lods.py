"""Rebuild coarse skin from the reviewed LOD0. Preserve grip surfaces, sole landmarks and small facial pieces."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
C=P.parent
sys.path.insert(0,str(C/'mm7_m398_rework_codex/scripts'))
import review_mesh as mesh
mesh.P=P
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles

file=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else P/'export/mm7_m302.glb'
assert file.is_relative_to(P)
g=Glb(file);m=Model(g)
names=np.array([g.json['nodes'][i]['name'] for i in m.joints])
a,f=mesh.geom(g,g.json['meshes'][0]);xyz=a['POSITION'];wt=a['WEIGHTS_0'];js=names[a['JOINTS_0']]
w=m.world(m.sample('Standing',0));verts=m.skinned_positions(w)[0][0]
socket=w[next(i for i,n in enumerate(g.json['nodes']) if n['name']=='Sword')]
local=(verts-socket[:3,3])@socket[:3,:3]
club=Glb(P/'export/mm7_m302_club.glb')
def weight(prefix):return (np.char.startswith(js,prefix)*wt).sum(1)
bary=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[.5,0,.5],[0,.5,.5],[1/3]*3])
hand=f[((weight('B_R_Finger')+weight('B_R_Hand'))[f]>.3).all(1)]
points=np.einsum('bk,tkj->tbj',bary,local[hand]).reshape(-1,3)
locked=np.zeros(len(xyz),bool)
for me in club.json['meshes']:
    ca,cf=mesh.geom(club,me);tris=ca['POSITION'][cf]
    _,near=cKDTree(tris.mean(1)).query(points,k=min(16,len(cf)))
    closest,_=closest_on_triangles(np.repeat(points,near.shape[1],axis=0),*tris[near].reshape(-1,3,3).transpose(1,0,2))
    dist=np.linalg.norm(closest.reshape(len(points),-1,3)-points[:,None],axis=-1).min(1).reshape(len(hand),-1)
    locked[hand[dist.min(1)<.0065].ravel()]=1
    for digit in ['Hand']+[f'Finger{i}' for i in range(5)]:
        eligible=(weight('B_R_'+digit)[hand]@bary.T>.31)
        score=np.where(eligible,dist,np.inf).min(1)
        locked[hand[np.argsort(score)[:3]].ravel()]=1
# Keep all loaded foot patches in every LOD. Non-sole boot surfaces remain available to reduction.
for side in 'LR':
    foot=(weight('B_'+side+'_Foot')+weight('B_'+side+'_Toe'))>.3
    locked|=foot&(xyz[:,1]<=xyz[foot,1].min()+.006)
# Lock each digit's three-dimensional extrema so the reduced fingertip remains an articulated volume.
for i in range(5):
    ids=np.flatnonzero(weight(f'B_R_Finger{i}')>.70)
    for axis in (0,1,2):locked[ids[[local[ids,axis].argmin(),local[ids,axis].argmax()]]]=1
# Retain a volume at each free digit's proximal, middle and distal articulation.
for digit in range(5):
    for segment in ['', '1', '2']:
        joint=f'B_L_Finger{digit}'+segment
        ids=np.flatnonzero(((js==joint)*wt).sum(1)>.25)
        assert len(ids),joint
        pts=xyz[ids];center=pts.mean(0)
        chosen=[np.linalg.norm(pts-center,axis=1).argmax()]
        for _ in range(2):
            distance=np.linalg.norm(pts[:,None]-pts[chosen],axis=2).min(1)
            chosen.append(distance.argmax())
        locked[ids[chosen]]=1
# Preserve the front and rim landmarks on the separate reviewed eye shells.
pieces=mesh.components(xyz,f)
for part in np.unique(pieces):
    ids=np.unique(f[pieces==part]);pts=xyz[ids];center=pts.mean(0)
    if 1.13<center[1]<1.19 and center[2]>.12 and np.ptp(pts[:,0])<.10:
        for axis in (0,1,2):locked[ids[[pts[:,axis].argmin(),pts[:,axis].argmax()]]]=1
print('protected vertices',locked.sum(),flush=True)
rows=[]
for level,budget in [(1,4376),(2,2188),(3,872)]:
    tri=mesh.simplify(a,f,budget,locked)
    if level==1:
        # Keep seam vertices on their own chart in the shared near atlas.
        import ctypes
        fn=ctypes.CDLL(str(P/'work/meshopt.so')).meshopt_simplifyWithAttributes
        ptr,n=ctypes.c_void_p,ctypes.c_size_t
        fn.restype=n;fn.argtypes=[ptr,ptr,n,ptr,n,n,ptr,n,ptr,n,ptr,n,ctypes.c_float,ctypes.c_uint,ptr]
        faces=np.ascontiguousarray(f,dtype='I');out=np.empty_like(faces)
        pos=np.ascontiguousarray(xyz,dtype='f');uv=np.ascontiguousarray(a['TEXCOORD_0'],dtype='f')
        weights=np.array([.012,.012],'f');locks=np.ascontiguousarray(locked,dtype='B')
        used=fn(out.ctypes.data,faces.ctypes.data,faces.size,pos.ctypes.data,len(pos),12,uv.ctypes.data,8,
                weights.ctypes.data,2,locks.ctypes.data,budget*3,1.,0,None)
        tri=out.ravel()[:used].reshape(-1,3)

    print(level,len(tri),flush=True)
    for idx in (level,level+4):
        me=g.json['meshes'][idx]
        me['primitives'][0]['attributes']={}
        mesh.put(g,me,a,tri)
    rows.append([level,len(tri),budget])
mesh.pack(g,file)
(P/'review/correction_lods.json').write_text(json.dumps(rows,indent=2))
