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
_G = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'grip_pose.json')
sword = None
if os.path.exists(_G):
    import bmesh
    from mathutils import Vector
    G = _json.load(open(_G)); c = Vector(G['handle_centre_hand_local']); ax = Vector(G['handle_axis_hand_local']).normalized()
    side = ax.orthogonal().normalized(); flat = ax.cross(side)
    me = bpy.data.meshes.new('sw'); bm = bmesh.new()
    for a0, a1, w, t in ((-0.12, 0.10, 0.014, 0.014), (0.10, 0.115, 0.04, 0.04), (0.115, 0.72, 0.016, 0.004)):  # ninja-to stand-in: grip, square guard, blade
        vs = [bm.verts.new(c + ax * aa + side * (sx * w) + flat * (sy * t)) for aa in (a0, a1) for sx in (-1, 1) for sy in (-1, 1)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new([vs[i] for i in q])
    bm.to_mesh(me); bm.free()
    sword = bpy.data.objects.new('sw', me); scene.collection.objects.link(sword)
# jester: no prop; the juggling balls (bones keyed by juggle_balls.py) drawn as coloured spheres on their bones
import bmesh
for _bn, _c in (('Ball_R', (0.85, 0.08, 0.06, 1)), ('Ball_G', (0.1, 0.7, 0.1, 1)), ('Ball_B', (0.1, 0.25, 0.9, 1))):
    if _bn not in rig.data.bones:
        continue
    _me = bpy.data.meshes.new(_bn); _bm = bmesh.new(); bmesh.ops.create_uvsphere(_bm, u_segments=16, v_segments=8, radius=0.045)
    _bm.to_mesh(_me); _bm.free(); _o = bpy.data.objects.new(_bn + '_vis', _me); scene.collection.objects.link(_o)
    _m = bpy.data.materials.new(_bn); _m.diffuse_color = _c; _me.materials.append(_m)
    _o.parent = rig; _o.parent_type = 'BONE'; _o.parent_bone = _bn
    _o.matrix_parent_inverse = (rig.matrix_world @ rig.data.bones[_bn].matrix_local @ __import__('mathutils').Matrix.Translation((0, rig.data.bones[_bn].length, 0))).inverted()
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
        if sword is not None:
            if os.path.exists(_G):
                sword.matrix_world = rig.matrix_world @ rig.pose.bones['B_R_Hand'].matrix
            else:
                sword_standin.place(sword, rig)
        p = common.render_views(os.path.join(out, f'{name}_{i}'), 0.9, 2.1, views=(view,), resolution=(260, 420))[0]
        row.append([p, f'{name} {f:.1f}'])
    rows.append(row)
json.dump(rows, open(os.path.join(out, 'frames.json'), 'w'))
