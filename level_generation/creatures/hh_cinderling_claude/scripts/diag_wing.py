import bpy, sys, os, collections
import numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('work/anim_v1.blend'))
sc = bpy.context.scene; rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
wing = np.zeros(len(me.vertices)); me.attributes['wing'].data.foreach_get('value', wing)
lab = np.zeros(len(me.vertices), int); me.attributes['part'].data.foreach_get('value', lab)
dom = {}
for v in me.vertices:
    g = max(v.groups, key=lambda g: g.weight); dom[v.index] = body.vertex_groups[g.group].name
E = np.array([e.vertices[:] for e in me.edges])
def coords():
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m = ev.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear(); return c.reshape(-1, 3)
rig.animation_data_create(); rig.animation_data.action = None; sc.frame_set(0); c0 = coords()
L0 = np.linalg.norm(c0[E[:, 0]] - c0[E[:, 1]], axis=1) + 1e-6
act = bpy.data.actions['Standing']; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
sc.frame_set(152); c = coords(); r = np.linalg.norm(c[E[:, 0]] - c[E[:, 1]], axis=1) / L0
cnt = collections.Counter()
for i in np.where(r > 2)[0]:
    a, b = E[i]; cnt[(dom[a], dom[b], int(wing[a]), int(wing[b]), int(lab[a]), int(lab[b]))] += 1
for k, v in cnt.most_common(20): print('DIAG', v, k)
print('DIAG v2647', c0[2647].round(3), 'v5972', c0[5972].round(3), 'v58', c0[58].round(3), 'v7496', c0[7496].round(3))
