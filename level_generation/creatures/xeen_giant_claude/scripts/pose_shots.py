"""Clay renders of single frames (body + both hooks) from four sides, one PNG strip per frame.
Args: -- <blend> <out prefix> <Action>:<frame> [...]"""
import bpy, sys, os, json
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
blend, out, items = a[0], a[1], a[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; scene = bpy.context.scene; common.workbench_clay(scene)
HK = json.load(open(os.path.join(common.WORK, 'hooks.json')))
with bpy.data.libraries.load(os.path.join(common.WORK, 'hook.blend'), link=False) as (s_, d_):
    d_.meshes = ['HookMesh']
hooks = {}
for s in 'RL':
    o = bpy.data.objects.new('hook' + s, d_.meshes[0]); scene.collection.objects.link(o); hooks[s] = (o, Matrix(HK[s]['prop_to_hand']))
for it in items:
    an, f = it.split(':'); f = float(f)
    act = bpy.data.actions[an]; rig.animation_data_create(); rig.animation_data.action = act
    if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    scene.frame_set(int(f), subframe=f - int(f))
    for s, (o, M) in hooks.items():
        o.matrix_world = rig.matrix_world @ rig.pose.bones[f'B_{s}_Hand'].matrix @ M
    if os.environ.get('HAND'):
        hs_ = os.environ['HAND']; c_ = (rig.matrix_world @ rig.pose.bones[f'B_{hs_}_Hand'].matrix).translation
        common.render_views(f'{out}_{an}_{f:.0f}_{hs_}', c_.z, 0.45, views=('front', 'left', 'back', 'right'), resolution=(300, 300), target=(c_.x, c_.y))
    else:
        common.render_views(f'{out}_{an}_{f:.0f}', 1.05, 2.6, views=('front', 'left', 'back', 'right'), resolution=(300, 420))
    print('SHOT', an, f)
