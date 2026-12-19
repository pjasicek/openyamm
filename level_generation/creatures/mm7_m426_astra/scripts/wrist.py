"""Lead's wrist and cuff check over every clip of the runtime GLB (read only).
blender -b -P scripts/lead_wrist_gate.py -- export/mm6_cle.glb [csv]
elbow = flexion; ext = wrist flexion(-)/extension(+); dev = sideways bend, + towards the little finger;
cuff = angle of the Twist joint's axis away from the forearm line, relative to bind."""
import bpy, math, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=args[0])
sc = bpy.context.scene
fps = sc.render.fps
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
W = arm.matrix_world
def joint(n):
    side='L' if n.startswith('Left') else 'R'
    key=n.removeprefix('Left').removeprefix('Right')
    return 'B_'+side+'_'+dict(Arm='UpperArm',ForeArm='Forearm',Hand='Hand',Twist='ForearmTwist',
                               Index1='Finger1',Middle1='Finger2',Pinky1='Finger4')[key]
def rest(n): return W @ arm.data.bones[joint(n)].head_local
def head(n): return W @ arm.pose.bones[joint(n)].head
def local(n, v): return (W @ arm.data.bones[joint(n)].matrix_local).to_quaternion().inverted() @ v
rows = []
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    arm.animation_data.action = None
    for bone in arm.pose.bones: bone.matrix_basis.identity()
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
    end = act.frame_range[1] / fps
    for k in range(int(end * 60 + 1e-3) + 1):
        f = k / 60 * fps
        sc.frame_set(int(f), subframe=f - int(f))
        for s in ('Right', 'Left'):
            a, e, w, m = (head(s + n) for n in ('Arm', 'ForeArm', 'Hand', 'Middle1'))
            fore, hand = (w - e).normalized(), (m - w).normalized()
            across = (head(s + 'Index1') - head(s + 'Pinky1')).normalized()
            normal = across.cross(hand).normalized() * (1 if s == 'Right' else -1)
            axis = local(s + 'Twist', (rest(s + 'Hand') - rest(s + 'ForeArm')).normalized())
            cuff = (W @ arm.pose.bones[joint(s + 'Twist')].matrix).to_quaternion() @ axis
            rows.append((act.name, s, k / 60, math.degrees((e - a).angle(w - e)), math.degrees(math.asin(fore.dot(normal))),
                         math.degrees(math.asin(fore.dot(across))), math.degrees(cuff.angle(fore))))
if len(args) > 1:
    with open(args[1], 'w') as out:
        out.write('clip,side,t,elbow,ext,dev,cuff\n')
        for r in rows: out.write(','.join(str(x) if isinstance(x, str) else f'{x:.4f}' for x in r) + '\n')
for c in sorted({r[0] for r in rows}):
    for s in ('Right', 'Left'):
        R = [r for r in rows if r[0] == c and r[1] == s]
        d, u = max(R, key=lambda r: r[5]), min(R, key=lambda r: r[5]); x, n = max(R, key=lambda r: r[4]), min(R, key=lambda r: r[4])
        g = max(R, key=lambda r: r[6]); b = min(R, key=lambda r: r[3])
        low, high = (-20, 32) if s == 'Left' else (-18, 25)  # the left hand holds the staff
        bent = 0 if s == 'Right' and c in ('Standing', 'Walking', 'Fidget', 'Jog') else 12  # hanging arm
        bad = [r for r in R if not low <= r[5] <= high or abs(r[4]) > 55 or (r[4] > 35 and abs(r[5]) > 15) or r[6] > 4
               or not bent <= r[3] <= 140]
        print(f'GATE {c:9}{s:6} dev {u[5]:6.1f}@{u[2]:.2f} {d[5]:6.1f}@{d[2]:.2f}  ext {n[4]:6.1f}@{n[2]:.2f} {x[4]:6.1f}@{x[2]:.2f}  '
              f'cuff {g[6]:5.1f}@{g[2]:.2f}  elbow min {b[3]:5.1f}@{b[2]:.2f}  {"FAIL" if bad else "ok"} {len(bad)}/{len(R)}')

if len(args)>2:
    arm.animation_data.action=None
    for bone in arm.pose.bones: bone.matrix_basis.identity()
    for track in arm.animation_data.nla_tracks:track.mute=not track.name.startswith('Standing')
    sc.frame_start=0
    sc.frame_end=90
    sc.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=args[2])
