"""Inspect the copied base (work/base/mm6_cle.glb): objects, bones, groups, bounds; head close-up renders.
Usage: tools/run_creature_blender.sh --token T level_generation/creatures/rob_winged_priest_claude/scripts/inspect_base.py
       -- <glb> <out_dir>"""
import bpy, sys, math, json, os
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
glb, out = args[0], args[1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None
for b in arm.pose.bones:
    b.matrix_basis.identity()
bpy.context.view_layer.update()
info = {'objects': [], 'bones': {}}
for o in bpy.data.objects:
    info['objects'].append([o.name, o.type, o.data.name if o.data else None, o.parent.name if o.parent else None,
                            len(o.data.polygons) if o.type == 'MESH' else 0])
for b in arm.data.bones:
    info['bones'][b.name] = [list(np.round(arm.matrix_world @ b.head_local, 4)),
                             list(np.round(arm.matrix_world @ b.tail_local, 4)), b.parent.name if b.parent else None]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.name == 'Cleric.005')
me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
info['bounds'] = [co.min(0).round(4).tolist(), co.max(0).round(4).tolist()]
gnames = {g.index: g.name for g in body.vertex_groups}
dom = {}
for v in me.vertices:
    if v.groups:
        g = max(v.groups, key=lambda x: x.weight)
        dom[gnames[g.group]] = dom.get(gnames[g.group], 0) + 1
info['dominant_group_counts'] = dict(sorted(dom.items(), key=lambda x: -x[1]))
info['actions'] = {a.name: list(a.frame_range) for a in bpy.data.actions}
info['uv_layers'] = [l.name for l in me.uv_layers]
info['mesh_islands_note'] = 'see loose parts'
# loose parts
import bmesh
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
seen = set(); parts = []
for v in bm.verts:
    if v.index in seen:
        continue
    stack = [v]; comp = []
    seen.add(v.index)
    while stack:
        x = stack.pop(); comp.append(x.index)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen:
                seen.add(y.index); stack.append(y)
    c = co[comp]
    parts.append([len(comp), c.min(0).round(3).tolist(), c.max(0).round(3).tolist()])
parts.sort(key=lambda p: -p[0])
info['loose_parts'] = parts[:40]
info['n_loose_parts'] = len(parts)
with open(os.path.join(out, 'base_info.json'), 'w') as f:
    json.dump(info, f, indent=1, default=float)
# head renders (LOD0 only)
for o in bpy.data.objects:
    if o.type == 'MESH' and o != body:
        o.hide_render = True
sc = bpy.context.scene
try:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE'
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.45, 0.47, 0.52, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(40), 0, math.radians(200))
sc.render.resolution_x = sc.render.resolution_y = 700
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
top = co[:, 2].max()
hc = Vector((float(np.median(co[co[:, 2] > top - 0.25][:, 0])), float(np.median(co[co[:, 2] > top - 0.25][:, 1])),
             top - 0.13))
fwd = Vector((0, -1, 0))
for name, d, sz, ctr in (('head_front', Vector((0, 1, 0)), 0.4, hc), ('head_side', Vector((-1, 0, 0)), 0.4, hc),
                         ('head_back', Vector((0, -1, 0)), 0.4, hc), ('head_top', Vector((0, 0.3, -1)), 0.4, hc),
                         ('body_front', Vector((0, 1, -0.05)), 1.8, Vector((0, 0, 0.82))),
                         ('body_back', Vector((0, -1, -0.05)), 1.8, Vector((0, 0, 0.82))),
                         ('body_side', Vector((-1, 0, -0.05)), 1.8, Vector((0, 0, 0.82)))):
    d.normalize(); cam.data.ortho_scale = sz
    cam.location = ctr - d * 4; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True)
print('DONE')
