"""UV layout of the Queen's body and head (claude_shared/uv_atlas.py defaults) on the rigged rest mesh, then the static
Meshy upload (body + head, no limbs: the limbs carry limb_prep.py's own layout).

The body (material Queen) is packed into v 0..0.75 and the head (material QueenHead) into v 0.75..1 of ONE square, so
one 4K paint covers both; compose.py cuts the paint into the body set (the lower 3/4) and the head set (the upper 1/4)
and export.py rescales each material's UVs to its own image. Never re-run once its upload went to Meshy.
Args: <in blend> <out blend> <upload glb> [ao png] [ao reach m]"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import bmesh
import numpy as np
from mathutils import Matrix
from common import HERE, args, out
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared'))
import uv_atlas

HEAD_SHARE = 0.25
a = args()
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, a[0]))
body = bpy.data.objects['Queen']
rig = bpy.data.objects['Queen_Rig']
if rig.animation_data:
    rig.animation_data.action = None
for b in rig.pose.bones:
    b.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
me = body.data
uvl = me.uv_layers['UVMap']
out('uv layers', [l.name for l in me.uv_layers])
mat_of = np.array([p.material_index for p in me.polygons])


def part(index):
    ob = body.copy()
    ob.data = me.copy()
    ob.modifiers.clear()
    ob.parent = None
    ob.matrix_world = body.matrix_world.copy()
    bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != index], context='FACES')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


reports = {}
for index, share, offset in ((0, 1 - HEAD_SHARE, 0.0), (1, HEAD_SHARE, 1 - HEAD_SHARE)):
    ob = part(index)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    rep = uv_atlas.unwrap(ob, height_share=share)
    reports[index] = rep
    out('part', index, 'faces', len(ob.data.polygons), {k: v for k, v in rep.items() if not isinstance(v, (list, dict))})
    src = ob.data.uv_layers['UVMap'].data
    faces = np.nonzero(mat_of == index)[0]
    assert len(faces) == len(ob.data.polygons), (len(faces), len(ob.data.polygons))
    for sub, f in zip(ob.data.polygons, faces):
        poly = me.polygons[int(f)]
        assert len(sub.loop_indices) == len(poly.loop_indices)
        for ls, lm in zip(sub.loop_indices, poly.loop_indices):
            u, v = src[ls].uv
            uvl.data[lm].uv = (u, v + offset)
    bpy.data.objects.remove(ob)
json.dump(reports, open(os.path.join(HERE, 'work', 'queen_uv.json'), 'w'), indent=1, default=str)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, a[1]))
out('saved', a[1])
# static upload: body + head (materials 0 and 1), rest pose, no materials
up = part(-1)
bm = bmesh.new()
bm.from_mesh(me)
bm.to_mesh(up.data)
bm.free()
bm = bmesh.new()
bm.from_mesh(up.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 2], context='FACES')
bm.to_mesh(up.data)
bm.free()
up.vertex_groups.clear()
up.data.materials.clear()
bpy.ops.object.select_all(action='DESELECT')
up.select_set(True)
bpy.context.view_layer.objects.active = up
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, a[2]), use_selection=True, export_format='GLB',
                          export_materials='NONE', export_animations=False, export_skins=False)
out('upload', a[2], 'faces', len(up.data.polygons))
if len(a) > 4:
    sys.argv = [sys.argv[0], '--', up.name, os.path.join(HERE, a[3]), a[4], '2048']
    exec(open(os.path.join(HERE, '..', 'claude_shared', 'bake_creature_ao.py')).read())
    print('OUT AO', a[3], flush=True)
