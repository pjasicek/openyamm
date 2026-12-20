"""Take the welded geometry, wedge UVs and vertex groups directly from the packed 4c master."""
from pathlib import Path
import bpy, json, hashlib, numpy as np
P=Path(__file__).resolve().parents[1]
W=P/'work'
D=W/'s5'
D.mkdir(exist_ok=True)
(P/'review/s5').mkdir(exist_ok=True)
assert hashlib.sha256((W/'s4c/reviewed.glb').read_bytes()).hexdigest()==json.loads((P/'review/s4c/receipt.json').read_text())['sha256']
bpy.ops.wm.open_mainfile(filepath=str(W/'s4c/m406.blend'))
obj=bpy.data.objects['M406']
me=obj.data
b=np.load(W/'s4/bound.npz')
verts=np.array([v.co[:] for v in me.vertices])
faces=np.array([p.vertices[:] for p in me.polygons])
mat=np.array([p.material_index for p in me.polygons])
assert np.array_equal(b['tri'],faces) and np.array_equal(verts,b['v']) and np.array_equal(mat,b['head'])
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
for i,part in enumerate(('body','head')):
    assert np.array_equal(uv[mat==i],np.load(W/f'{part}_uv.npz')['uv'])
groups=np.zeros((len(verts),len(obj.vertex_groups)))
for v in me.vertices:
    for g in v.groups:groups[v.index,g.group]=g.weight
assert np.allclose(groups.sum(1),1)
uv[:,:,0]+=mat[:,None]*2
np.savez(D/'mesh_in.npz',verts=verts,faces=faces,wuv=uv,protect=np.zeros(len(mat)),W=groups,
         names=[g.name for g in obj.vertex_groups],head=mat.astype(bool))
print(len(verts),len(faces),np.ptp(verts,axis=0),len(np.unique(verts,axis=0)))
