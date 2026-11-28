"""The scythe limb once (instanced 8x by queen_build.py): drop specks, reduce, local frame, segment groups, UVs.

Args: <limb st glb> <target tris>. Writes work/limb_uv.blend (object 'Limb': root-ball centre at 0, +X along the limb to
the tip, length 1, blade curling to -Z; vertex groups Seg1..Seg3 by the fraction along the limb; UVs from uv_atlas
defaults) and export/limb_upload.glb (the same mesh in the Smart Topology return's own frame, for the retexture).
Never re-run once its upload went to Meshy (packing differs per run)."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import numpy as np
from common import HERE, args, out, reset, import_glb, mesh_objects, components, verts, set_verts, tri_count
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas

JOINTS = (0.045, 0.46, 0.73)
a = args()
reset()
import_glb(a[0])
obj = mesh_objects()[0]
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
obj.parent = None
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
obj.name = obj.data.name = 'Limb'
co = verts(obj)
keep = np.zeros(len(co), bool)
for c in components(obj):
    if len(c) >= 40:
        keep[c] = True
bm = bmesh.new()
bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS')
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(obj.data)
bm.free()
target = int(a[1])
mod = obj.modifiers.new('dec', 'DECIMATE')
mod.ratio = target / len(obj.data.polygons)
bpy.ops.object.modifier_apply(modifier='dec')
bm = bmesh.new()
bm.from_mesh(obj.data)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(obj.data)
bm.free()
orig = verts(obj)
xmax, span = orig[:, 0].max(), np.ptp(orig[:, 0])
local = np.c_[(xmax - orig[:, 0]), orig[:, 1], orig[:, 2]] / span
axis_z = float(np.median(local[(local[:, 0] > 0.1) & (local[:, 0] < 0.7), 2]))
local[:, 2] -= axis_z
set_verts(obj, local)
t = local[:, 0]


def smooth(x, lo, hi):
    u = np.clip((x - lo) / (hi - lo), 0, 1)
    return u * u * (3 - 2 * u)


b12 = smooth(t, JOINTS[1] - 0.025, JOINTS[1] + 0.025)
b23 = smooth(t, JOINTS[2] - 0.02, JOINTS[2] + 0.02)
lw = np.stack([1 - b12, b12 * (1 - b23), b23], 1)
for c in components(obj)[1:]:          # loose pieces (root ball shells, knuckle ring) move rigidly
    lw[c] = lw[c].mean(0)
for i in range(3):
    vg = obj.vertex_groups.new(name=f'Seg{i + 1}')
    for v in np.nonzero(lw[:, i] > 1e-4)[0]:
        vg.add([int(v)], float(lw[v, i]), 'REPLACE')
out('limb tris', tri_count(obj), 'verts', len(local), 'axis z', round(axis_z, 4), 'span', round(span, 4))
report = uv_atlas.unwrap(obj)
out('UV', {k: v for k, v in report.items() if not isinstance(v, (list, dict))})
json.dump(report, open(os.path.join(HERE, 'work', 'limb_uv.json'), 'w'), indent=1, default=str)
json.dump({'axis_z': axis_z, 'xmax': float(xmax), 'span': float(span)},
          open(os.path.join(HERE, 'work', 'limb_frame.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'limb_uv.blend'))
# upload in the Smart Topology frame (the masters' frame)
up = obj.copy()
up.data = obj.data.copy()
up.vertex_groups.clear()
bpy.context.collection.objects.link(up)
lc = verts(up)
set_verts(up, np.c_[xmax - lc[:, 0] * span, lc[:, 1] * span, (lc[:, 2] + axis_z) * span])
bpy.ops.object.select_all(action='DESELECT')
up.select_set(True)
bpy.context.view_layer.objects.active = up
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'export', 'limb_upload.glb'), use_selection=True,
                          export_format='GLB', export_materials='NONE', export_animations=False, export_skins=False)
out('limb upload exported')
