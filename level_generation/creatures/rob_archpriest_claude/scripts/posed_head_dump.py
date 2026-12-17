"""Diagnostic: the runtime GLB posed at <action> <seconds> (48 fps), the head material's evaluated triangles with
their UVs, rest positions and every vertex's bone weights, saved for glb_head_render-style numpy renders.
Args: <glb> <action> <seconds> <out npz>"""
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
glb, action, secs, out = argv[0], argv[1], float(argv[2]), argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh_obj = next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials
                and any(m and m.name == 'ArchpriestHead_A' for m in o.data.materials) and 'LOD' not in o.name)
act = next(a for a in bpy.data.actions if a.name.split('|')[-1] == action or a.name == action
           or a.name.startswith(action + '_') or a.name.endswith('|' + action))
arm.animation_data_create()
arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and act.slots:
    arm.animation_data.action_slot = act.slots[0]
scene = bpy.context.scene
scene.render.fps = 48
scene.frame_set(int(round(secs * 48)))
dg = bpy.context.evaluated_depsgraph_get()
ev = mesh_obj.evaluated_get(dg)
me = ev.to_mesh()
me.calc_loop_triangles()
mi = [i for i, m in enumerate(mesh_obj.data.materials) if m and m.name == 'ArchpriestHead_A'][0]
uvl = me.uv_layers[0].data
M = np.array(ev.matrix_world)
tris = [t for t in me.loop_triangles if t.material_index == mi]
pos = np.array([[(M @ np.append(np.array(me.vertices[me.loops[li].vertex_index].co), 1))[:3] for li in t.loops]
                for t in tris], np.float32)
rest = np.array([[np.array(mesh_obj.data.vertices[me.loops[li].vertex_index].co) for li in t.loops] for t in tris],
                np.float32)
uv = np.array([[uvl[li].uv[:] for li in t.loops] for t in tris], np.float32)
vid = np.array([[me.loops[li].vertex_index for li in t.loops] for t in tris])
names = {g.index: g.name for g in mesh_obj.vertex_groups}
wtxt = []
for v in sorted(set(vid.ravel().tolist())):
    wtxt.append('%d %s' % (v, ' '.join('%s=%.2f' % (names[g.group].replace(' ', '_'), g.weight)
                                       for g in mesh_obj.data.vertices[v].groups if g.weight > 0.01)))
np.savez(out, pos=pos, rest=rest, uv=uv, vid=vid, weights=np.array(wtxt))
print('POSED', action, secs, 'action', act.name, 'tris', len(tris), 'objects', [o.name for o in bpy.data.objects][:12])
