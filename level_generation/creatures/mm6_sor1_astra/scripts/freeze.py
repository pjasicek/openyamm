"""Identify the stable triangle corners before UV work. Never change the rigged bind."""
from pathlib import Path
import bpy, sys, json, hashlib, numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
W=work/'s2'
master=W/'sor1_rig.blend'
source=np.load(W/'rig.npz')
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
lock={f.name:digest(f) for f in [master,W/'rig.npz',W/'clips.json',*sorted(W.glob('*_bake.npy'))]}
record=P/'review/s3/frozen.json'
if record.exists():assert lock==json.loads(record.read_text())
bpy.ops.wm.open_mainfile(filepath=str(master))
body=bpy.data.objects['Sorcerer']
me=body.data
t=np.array([p.vertices[:] for p in me.loop_triangles])
T=source['tri']
assert len(t)==len(T)
assert np.allclose(source['v']*.001,np.array([a.co[:] for a in me.vertices]),atol=2e-7)
print('Bind triangles using a different diagonal',np.sum(np.any(t!=T,1)))
assert np.array_equal([me.materials[p.material_index].name for p in me.loop_triangles],source['tags'])
# Associate each frozen triangle corner to its original smooth loop, even if Blender
# internally picked another diagonal on a quad after resampling the sleeve bind.
polys=[p.polygon_index for p in me.loop_triangles]
maps=[dict(zip(p.vertices,p.loop_indices)) for p in me.polygons]
loops=np.array([[maps[i][k] for k in row] for i,row in zip(polys,T)])
normals=np.array([n.vector[:] for n in me.corner_normals])[loops]
# Preserve UVs and the bind, replace the split normals along the skin only.
for vertex in np.ravel(json.loads((work/'sections.json').read_text())['neck']):
    at=T==vertex
    n=normals[at].mean(0)
    normals[at]=(n/np.linalg.norm(n)).astype("f")
np.savez(work/'corners.npz',normals=normals,loops=loops,polys=polys)
assert not me.uv_layers and len(lock)==13
record.write_text(json.dumps(lock,indent=2))
