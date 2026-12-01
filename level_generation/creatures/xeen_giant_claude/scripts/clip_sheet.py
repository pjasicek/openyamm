"""Render N evenly spaced frames per action of the Rig (one view) to <out_dir>/<action>_<i>.png + frames.json.
Args: -- <blend> <out_dir> <view> <frames per action> action [action ...]"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
a = sys.argv[sys.argv.index('--') + 1:]
blend, out, view, n = a[0], a[1], a[2], int(a[3]); acts = a[4:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']
scene = bpy.context.scene; common.workbench_clay(scene)
import json as _json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# giant: both hooks (work/hooks.json + work/hook.blend) follow the hands
_HK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'hooks.json')
hooks = {}
if os.path.exists(_HK):
    from mathutils import Matrix as _Mx
    HK = _json.load(open(_HK))
    with bpy.data.libraries.load(os.path.join(os.path.dirname(_HK), 'hook.blend'), link=False) as (src_, dst_):
        dst_.meshes = ['HookMesh']
    for s_ in 'RL':
        o_ = bpy.data.objects.new('hook' + s_, dst_.meshes[0]); scene.collection.objects.link(o_)
        hooks[s_] = (o_, _Mx(HK[s_]['prop_to_hand']))
rows = []
for name in acts:
    act = bpy.data.actions[name]
    rig.animation_data_create(); rig.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    row = []
    for i in range(n):
        f = f0 + (f1 - f0) * i / max(n - 1, 1)
        scene.frame_set(int(f), subframe=f - int(f))
        for s_, (o_, M_) in hooks.items():
            o_.matrix_world = rig.matrix_world @ rig.pose.bones[f'B_{s_}_Hand'].matrix @ M_
        p = common.render_views(os.path.join(out, f'{name}_{i}'), float(os.environ.get('CZ', '1.05')), float(os.environ.get('CH', '2.6')), views=(view,), resolution=(260, 420))[0]
        row.append([p, f'{name} {f:.1f}'])
    rows.append(row)
json.dump(rows, open(os.path.join(out, 'frames.json'), 'w'))
