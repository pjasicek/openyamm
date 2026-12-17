"""Blender's own skinning of a GLB at a clip frame: bounds of the vertices mostly in the given groups, and the
evaluated far outliers (lowest 20 vertices). Usage: run_creature_blender.sh ... blender_skin_probe.py -- <glb> <clip>
<seconds> <group> [group ...]"""
import bpy, sys
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
glb, clip, sec = args[0], args[1], float(args[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
for t in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(t)
act = next(a for a in bpy.data.actions if a.name.startswith(clip))
arm.animation_data.action = act
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(int(round(act.frame_range[0] + sec * 24)))
deps = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(deps); me = ev.to_mesh()
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
print('objects', [(o.name, o.type) for o in bpy.data.objects])
print('body', body.name, len(co), 'bounds', co.min(0).round(3), co.max(0).round(3))
for gname in args[3:]:
    g = body.vertex_groups[gname].index
    sel = [v.index for v in body.data.vertices if any(x.group == g and x.weight > 0.5 for x in v.groups)]
    print(gname, len(sel), co[sel].min(0).round(3), co[sel].max(0).round(3))
low = np.argsort(co[:, 2])[:10]
for i in low:
    v = body.data.vertices[i]
    print('low', i, co[i].round(3), [(body.vertex_groups[x.group].name, round(x.weight, 2)) for x in v.groups])
# faces stretched in the evaluated pose (edge > 0.15 m), with their vertices' groups
ecos = co
for p in me.polygons:
    vs = list(p.vertices)
    L = max(np.linalg.norm(ecos[vs[i]] - ecos[vs[(i + 1) % len(vs)]]) for i in range(len(vs)))
    if L > 0.15 and p.material_index < len(body.data.materials):
        m = body.data.materials[p.material_index]
        if m and not m.name.startswith('FireElemental'):
            print('LONG', p.index, round(float(L), 3), m.name, [ecos[v].round(2).tolist() for v in vs],
                  [[(body.vertex_groups[x.group].name, round(x.weight, 2)) for x in body.data.vertices[v].groups]
                   for v in vs])
