"""Tier C parts layout (Blender, run_creature_blender.sh): uv_atlas.unwrap() defaults (PartUV, seam pass, sparrow) at
1024 on the helmet (strap, goggles) and the boot of work/parts_v1.npz together (one parts set), welded, weights as
vertex groups. Writes work/<out>.npz (uv (F,3,2) glTF v down, in parts_v1 face order) and work/<out>_report.json.
Refuses to overwrite. Args after --: <out name>"""
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'claude_shared'))
import uv_atlas  # noqa: E402

out = sys.argv[sys.argv.index('--') + 1]
out_npz = os.path.join(HERE, 'work', out + '.npz')
if os.path.exists(out_npz):
    raise SystemExit(f'{out_npz} exists')
d = np.load(os.path.join(HERE, 'work', 'parts_v1.npz'))
P, tri, w = d['vpos'], d['tri'], d['w']
jn = [str(n) for n in d['joint_names']]
bl = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('Parts')
me.from_pydata(bl.tolist(), [], tri.tolist())
me.update()
obj = bpy.data.objects.new('Parts', me)
bpy.context.scene.collection.objects.link(obj)
groups = {}
for v in range(len(P)):
    for j in np.nonzero(w[v] > 1e-4)[0]:
        if jn[j] not in groups:
            groups[jn[j]] = obj.vertex_groups.new(name=jn[j])
        groups[jn[j]].add([v], float(w[v, j]), 'REPLACE')
report = uv_atlas.unwrap(obj, size=1024, weld=0)
flat = np.zeros(len(me.loops) * 2, np.float32)
me.uv_layers['UVMap'].data.foreach_get('uv', flat)
flat = flat.reshape(-1, 2)
uv = np.array([flat[list(p.loop_indices)] for p in me.polygons], np.float64)
uv[..., 1] = 1 - uv[..., 1]
assert len(uv) == len(tri)
np.savez(out_npz, uv=uv)
json.dump(report, open(out_npz.replace('.npz', '_report.json'), 'w'), indent=1, default=str)
print('LAYOUT', out, json.dumps({k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks')}, default=str))
