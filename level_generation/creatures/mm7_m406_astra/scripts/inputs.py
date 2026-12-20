"""Read Standing at time zero. All review geometry is in millimetres."""
import sys, json, hashlib
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

P=Path(__file__).resolve().parents[1]
root=P.parents[2]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
def geometry(model,pose):
    pts=[]; faces=[]; n=0
    for v,f in model.skinned_positions(pose):
        pts.extend(v)
        faces.extend(f+n)
        n+=len(v)
    return np.array(pts),np.array(faces)
def blender(v):return v[:,[0,2,1]]*[1000,-1000,1000]
for who in ['mm6_gua','mm7_m352','mm7_m406']:
    source=work/'before_install/mm7_m406.glb' if who=='mm7_m406' else P.parent/f'{who}_astra/export/{who}_astra.glb'
    old=Model(Glb(source))
    standing=old.world(old.sample("Standing",0))
    v,f=geometry(old,standing)
    print(who,len(f),v.min(0),v.max(0))
    np.savez(work/(who+'.npz'),v=blender(v),tri=f)

xb=standing[next(i for i,n in enumerate(old.glb.json["nodes"]) if n.get("name")=="Sword")]
m=Model(Glb(work/'before_install/mm7_m406_sword.glb'))
x,tri=geometry(m,m.world({}))
node=next(n for n in old.glb.json["nodes"] if n.get("name")=="Sword")
socket=np.eye(4)
socket[:3,:3]=Rotation.from_quat(node['rotation']).as_matrix()
socket[:3,3]=np.array(node['translation'])*1000
shaft=np.unique((x[np.abs(x[:,1])<.08]*1000).round(3),axis=0)
centres=np.array([shaft[shaft[:,1]==y].mean(0) for y in np.unique(shaft[:,1])])
diameters=2*np.linalg.norm(shaft.reshape(-1,1,3)-centres,axis=2).min(1)
assert len(tri)==454 and np.max(np.abs(diameters-26))<.003
for name in ['mm7_m406','mm7_m406_sword']:
    a=work/f'before_install/{name}.glb'
    b=root/'assets_source/worlds/mm7/models'/a.name
    assert hashlib.sha256(a.read_bytes()).digest()==hashlib.sha256(b.read_bytes()).digest()
variants=json.loads((P.parent/'mm7_m406/variants.json').read_text())['variants']
ramps=json.loads((P.parent/'mm7_m406_claude/textures/m406_ramps.json').read_text())['materials'][0]
names=[i['name'] for i in old.glb.json['extensions']['KHR_materials_variants']['variants']]
palettes={name:t['palette_id'] for name,t in zip(names,variants)}
assert palettes==ramps['palettes']
for i,name in enumerate(names):
    mat=old.glb.json['materials'][i]
    assert mat['name'].lower()==name
    values=np.asarray(mat['extras']['openyamm_region_ramps'][0]['colors'])
    assert values.mean(0).argmax()==[1,2,0][i]
# First annulus of broad dome vertices below the narrow ferrule.
points=blender(v)
radial=np.linalg.norm(points[:,:2]-[-2,-6],axis=1)
dome=points[radial>21,2].max()
(work/'inputs.json').write_text(json.dumps(dict(dome_mm=dome,tip_mm=points[:,2].max(),palettes=palettes,
    handle_diameter_mm=float(np.median(diameters)),sections_mm=centres.tolist(),socket=socket.tolist()),indent=2))
np.savez(work/'sword.npz',v=x*1000,tri=tri,frame=socket,standing=blender(x@xb[:3,:3].T+xb[:3,3]))
