"""Per-bone lowest vertex (cm) of a clip frame of work/anim_v1.blend. Args: -- <clip> <frame>"""
import bpy, os, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'anim_v1.blend'))
rig = bpy.data.objects['Annihilator_Rig']; m = bpy.data.objects['Annihilator']
act = bpy.data.actions[a[0]]; rig.animation_data.action = act
if len(getattr(act, 'slots', [])): rig.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(int(a[1]))
dg = bpy.context.evaluated_depsgraph_get(); ev = m.evaluated_get(dg); me = ev.to_mesh()
co = np.array([v.co[:] for v in me.vertices])
names = [g.name for g in m.vertex_groups]
dom = np.array([names[max(v.groups, key=lambda g: g.weight).group] for v in m.data.vertices])
for b in sorted(set(dom)):
    sel = dom == b
    print('LOW', b, round(co[sel, 2].min() * 100, 2), 'head', [round(x, 3) for x in rig.pose.bones[b].head])
