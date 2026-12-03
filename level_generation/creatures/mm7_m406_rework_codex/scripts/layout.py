"""Generate one denser near atlas from the weighted Smart Topology. Preserve source face order for paint transfer."""
from pathlib import Path
import json, sys
import bpy
import numpy as np
root = Path(__file__).resolve().parents[1]
shared = root.parent / 'claude_shared'
sys.path[:0] = [str(shared), str(shared / 'floor')]
import uv_atlas
from glb_pose import Glb, Model
g = Glb(root / 'work/before_rework/mm7_m406.glb')
m = Model(g)
p = m.primitives[0]
mesh = bpy.data.meshes.new('Swordsman')
unique, idx, inv = np.unique(p['positions'].round(6), axis=0, return_index=True, return_inverse=True)
tri = inv[p['triangles']]
assert (np.diff(np.sort(tri), axis=1) != 0).all()
mesh.from_pydata(p['positions'][idx].tolist(), [], tri.tolist())
mesh.update()
obj = bpy.data.objects.new('Swordsman', mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
groups = [obj.vertex_groups.new(name=g.json['nodes'][i]['name']) for i in m.joints]
for i, old in enumerate(idx):
    for j,w in zip(p['joints'][old],p['weights'][old]):
        if w > 0: groups[j].add([i], w, 'REPLACE')
report = uv_atlas.unwrap(obj,head_groups=['B_Head','B_Neck'],head_factor=1.65,weld=0,sparrow_runs=2,sparrow_seconds=35)
uv = mesh.uv_layers.active.data
out = np.array([[tuple(uv[i].uv) for i in face.loop_indices] for face in mesh.polygons])
assert len(out)==len(tri)
out[:,:,1] = 1-out[:,:,1]
np.save(root/'work/layout.npy',out)
(root/'work/layout.json').write_text(json.dumps(report,indent=2))
