"""C-07 Arborist, gate G1: preview candidate clips of the RPG humanoid set on its own mannequin (about 2.4 m, turned
to face -Y) holding a pole-saw stand-in on the set's right-hand grip (work/grip_source.json, grip_from_source.py).

The pole follows b01: held at the chest, its top 0.5 body heights above the hand, where a hinged arm carries a saw
disc (radius 0.08 H) to the front, and a hook at its lower end 0.4 H under the hand. H is the mannequin's height
(the Arborist is 320 tall; everything scales with it). A target marker stands where the party's chest is at melee
reach (2.0 m ahead, 1.2 m up at the Arborist's size, times 2.4 / 3.2 on the mannequin).

Writes <out>/<clip>_<i>_<view>.png, frames.json (rows: clip x frame, per view) and probe.json (per frame: the saw's
centre forward/height in metres, the pole's pitch, the saw's distance to the target).
Args: -- <set glb> <out_dir> <frames per clip> <views comma> clip [clip ...]
Env: POLE_SIGN=-1 flips the pole along the grip axis.
"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

a = sys.argv[sys.argv.index('--') + 1:]
glb, out, n, views = a[0], a[1], int(a[2]), a[3].split(',')
clips = a[4:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.rotation_mode = 'XYZ'
arm.rotation_euler = (0.0, 0.0, math.pi)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent is not arm:
        o.hide_render = True
H = 2.4
SCALE = 2.4 / 3.2
TARGET = Vector((0.0, -2.0 * SCALE, 1.2 * SCALE))
g = json.load(open(os.path.join(common.WORK, 'grip_source.json')))
c, ax = Vector(g['centre_hand']), Vector(g['axis_hand']).normalized() * float(os.environ.get('POLE_SIGN', '1'))
side = ax.orthogonal().normalized()
flat = ax.cross(side).normalized()
hb = arm.pose.bones['B_R_Hand']
k = 1.0 / (arm.matrix_world @ hb.matrix).to_scale()[0]   # hand-space units per metre
TOP, BOTTOM, R = 0.5 * H, 0.4 * H, 0.08 * H
bm = bmesh.new()


def box(p0, p1, half):
    d = (p1 - p0).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    corners = [p + u * (su * half) + v * (sv * half) for p in (p0, p1) for su in (-1, 1) for sv in (-1, 1)]
    vs = [bm.verts.new(q) for q in corners]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f])


top = c + ax * (TOP * k)
box(c - ax * (BOTTOM * k), top, 0.02 * k)                          # the pole
arm_end = top + flat * (0.22 * k) + ax * (0.05 * k)                # the hinged arm, forward of the pole
box(top, arm_end, 0.018 * k)
saw_centre = arm_end
ring = [saw_centre + (side * math.cos(t) + flat * math.sin(t)) * (R * k)
        for t in [2 * math.pi * i / 20 for i in range(20)]]
centre_v = bm.verts.new(saw_centre)
ring_v = [bm.verts.new(p) for p in ring]
for i in range(20):
    bm.faces.new((centre_v, ring_v[i], ring_v[(i + 1) % 20]))
hook0 = c - ax * (BOTTOM * k)
box(hook0, hook0 + flat * (0.14 * k) + ax * (0.08 * k), 0.015 * k)  # the hook
mesh = bpy.data.meshes.new('pole')
bm.to_mesh(mesh)
bm.free()
pole = bpy.data.objects.new('pole', mesh)
bpy.context.scene.collection.objects.link(pole)
mat = bpy.data.materials.new('pole')
mat.diffuse_color = (0.75, 0.12, 0.1, 1)
mesh.materials.append(mat)
tmesh = bpy.data.meshes.new('target')
tbm = bmesh.new()
bmesh.ops.create_cube(tbm, size=0.12)
tbm.to_mesh(tmesh)
tbm.free()
target = bpy.data.objects.new('target', tmesh)
target.location = TARGET
bpy.context.scene.collection.objects.link(target)
tmat = bpy.data.materials.new('target')
tmat.diffuse_color = (0.1, 0.3, 0.9, 1)
tmesh.materials.append(tmat)
scene = bpy.context.scene
common.workbench_clay(scene)
acts = {x.name.split('@')[-1].split('|')[-1]: x for x in bpy.data.actions}
frames = {view: [] for view in views}
probe = {}
for clip in clips:
    act = acts.get(clip) or next(x for key, x in acts.items() if key.endswith(clip))
    arm.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    rows = {view: [] for view in views}
    numbers = []
    for f in [f0 + (f1 - f0) * i / 60 for i in range(61)]:
        scene.frame_set(int(f), subframe=f - int(f))
        M = arm.matrix_world @ hb.matrix
        s = M @ saw_centre
        hand = M @ c
        d = (M.to_3x3() @ ax).normalized()
        numbers.append({'frame': round(f, 2), 'saw_forward': round(-s.y, 3), 'saw_up': round(s.z, 3),
                        'saw_side': round(s.x, 3), 'pole_pitch': round(math.degrees(math.asin(max(-1, min(1, d.z)))), 1),
                        'hand_up': round(hand.z, 3), 'saw_to_target': round((s - TARGET).length, 3)})
    probe[clip] = numbers
    for i in range(n):
        f = f0 + (f1 - f0) * i / max(n - 1, 1)
        scene.frame_set(int(f), subframe=f - int(f))
        pole.matrix_world = arm.matrix_world @ hb.matrix
        for view in views:
            p = common.render_views(os.path.join(out, f'{clip}_{i}'), 1.45, 3.9, views=(view,),
                                    resolution=(260, 380), distance=8.0, target=(0.0, -0.4))[0]
            rows[view].append([p, f'{clip} {f:.0f} {view}'])
    for view in views:
        frames[view].append(rows[view])
for view in views:
    os.makedirs(os.path.join(out, view), exist_ok=True)
    json.dump(frames[view], open(os.path.join(out, view, 'frames.json'), 'w'))
json.dump(probe, open(os.path.join(out, 'probe.json'), 'w'), indent=0)
print('PREVIEW', len(clips), 'clips', views)
