"""G4: edge stretch of the skinned mesh in every clip (every 2nd frame): p99 and max edge length ratio vs rest, per
region (wing mask / body); prints the worst edges with their dominant bones. Args: -- <blend> [actions]"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
sc = bpy.context.scene; rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
E = np.array([e.vertices[:] for e in me.edges]); wing = np.zeros(len(me.vertices)); me.attributes['wing'].data.foreach_get('value', wing)
ew = wing[E].max(1) > 0.5
def coords():
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m = ev.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); ev.to_mesh_clear(); return c.reshape(-1, 3)
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
sc.frame_set(0); c0 = coords(); L0 = np.linalg.norm(c0[E[:, 0]] - c0[E[:, 1]], axis=1) + 1e-6
dom = {}
for v in me.vertices:
    if v.groups: g = max(v.groups, key=lambda g: g.weight); dom[v.index] = body.vertex_groups[g.group].name
acts = a[1].split(',') if len(a) > 1 else [x.name for x in bpy.data.actions if x.use_fake_user]
for an in acts:
    act = bpy.data.actions[an]; rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots): rig.animation_data.action_slot = act.slots[0]
    f0, f1 = (int(x) for x in act.frame_range); worst = np.ones(len(E)); wf = np.zeros(len(E), int)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); c = coords(); r = np.linalg.norm(c[E[:, 0]] - c[E[:, 1]], axis=1) / L0
        r = np.maximum(r, 1 / np.maximum(r, 1e-6)); upd = r > worst; worst[upd] = r[upd]; wf[upd] = f
    for nm, m in (('body', ~ew), ('wing', ew)):
        print('G4 %-9s %-4s p99 %.2f max %.2f' % (an, nm, np.percentile(worst[m], 99), worst[m].max()))
    for i in np.argsort(-worst)[:3]:
        print('   worst %.1fx f%d edge %s bones %s %s' % (worst[i], wf[i], E[i].tolist(), dom.get(E[i][0]), dom.get(E[i][1])))
