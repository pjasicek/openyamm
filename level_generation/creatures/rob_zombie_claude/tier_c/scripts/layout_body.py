"""Tier C body layout (Blender, through tools/run_creature_blender.sh): uv_atlas.unwrap() with its defaults (PartUV,
seam pass, sparrow, 2048, 2 px margin) on the base LOD0's body-set faces (work/base_lod0.npz part 0: everything but the
1K head set and the two stump bone shafts), welded, skin weights as vertex groups for PartUV's part tree.
Writes work/<out>.npz (uv: corner UVs (F,3,2) glTF v down for the body faces in dump order, faces: their dump indices)
and work/<out>_report.json. Refuses to overwrite (a paint belongs to a layout). Args after --: <out name>"""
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
d = np.load(os.path.join(HERE, 'work', 'base_lod0.npz'))
pos, tri, part, weld = d['pos'], d['tri'], d['part'], d['weld']
faces = np.nonzero(part == 0)[0]
nweld = int(weld.max()) + 1
wpos = np.zeros((nweld, 3))
wpos[weld] = pos
used = np.unique(weld[tri[faces]])
index = np.full(nweld, -1)
index[used] = np.arange(len(used))
wtri = index[weld[tri[faces]]]
P = wpos[used]
blender = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('Body')
me.from_pydata(blender.tolist(), [], wtri.tolist())
me.update()
assert len(me.polygons) == len(faces)
obj = bpy.data.objects.new('Body', me)
bpy.context.scene.collection.objects.link(obj)
# skin weights per welded vertex (first original vertex of each weld group)
first = np.full(nweld, -1)
first[weld[::-1]] = np.arange(len(weld))[::-1]
jn = [str(n) for n in d['joint_names']]
groups = {}
for k, wv in enumerate(used):
    v = first[wv]
    for j, w in zip(d['joints'][v], d['weights'][v]):
        if w > 1e-4:
            name = jn[j]
            if name not in groups:
                groups[name] = obj.vertex_groups.new(name=name)
            groups[name].add([k], float(w), 'REPLACE')
report = uv_atlas.unwrap(obj, size=2048)
flat = np.zeros(len(me.loops) * 2, np.float32)
me.uv_layers['UVMap'].data.foreach_get('uv', flat)
flat = flat.reshape(-1, 2)
uv = np.array([flat[list(p.loop_indices)] for p in me.polygons], np.float64)
uv[..., 1] = 1 - uv[..., 1]
np.savez(out_npz, uv=uv, faces=faces)
report['faces'] = len(faces)
json.dump(report, open(out_npz.replace('.npz', '_report.json'), 'w'), indent=1, default=str)
print('LAYOUT', out, json.dumps({k: report.get(k) for k in ('charts_used', 'packer_used', 'fallbacks')}, default=str))
