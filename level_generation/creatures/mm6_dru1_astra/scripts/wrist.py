"""Lead's wrist and cuff check over every clip of the runtime GLB (read only).
blender -b -P scripts/lead_wrist_gate.py -- export/mm6_cle.glb [csv]
elbow = flexion; ext = wrist flexion(-)/extension(+); dev = sideways bend, + towards the little finger;
cuff = angle of the Twist joint's axis away from the forearm line, relative to bind."""
import bpy, math, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
sc = bpy.context.scene
fps = sc.render.fps
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
W = arm.matrix_world
def rest(n): return W @ arm.data.bones[n].head_local
def head(n): return W @ arm.pose.bones[n].head
def local(n, v): return (W @ arm.data.bones[n].matrix_local).to_quaternion().inverted() @ v
# Druidess joint names and the two free hands.
def joint(s,n):
    return 'B_'+s[0]+'_'+{'ForeArm':'Forearm','Arm':'UpperArm','Twist':'ForearmTwist'}.get(n,n)
rows = []
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots: arm.animation_data.action_slot = act.slots[0]
    end = act.frame_range[1] / fps
    for k in range(int(end * 60 + 1e-3) + 1):
        f = k / 60 * fps
        sc.frame_set(int(f), subframe=f - int(f))
        for s in ('Right', 'Left'):
            a, e, w, m = (head(joint(s,n)) for n in ('Arm', 'ForeArm', 'Hand', 'Middle1'))
            fore, hand = (w - e).normalized(), (m - w).normalized()
            across = (head(joint(s,'Index1')) - head(joint(s,'Pinky1'))).normalized()
            normal = across.cross(hand).normalized() * (1 if s == 'Right' else -1)
            axis = local(joint(s,'Twist'), (rest(joint(s,'Hand')) - rest(joint(s,'ForeArm'))).normalized())
            cuff = (W @ arm.pose.bones[joint(s,'Twist')].matrix).to_quaternion() @ axis
            rows.append((act.name, s, k / 60, math.degrees((e - a).angle(w - e)), math.degrees(math.asin(max(-1,min(1,fore.dot(normal))))),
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
        low, high = -18, 25
        bent = 0 if c in ('Standing', 'Walking', 'Fidget', 'Jog') else 12  # hanging arm
        bad = [r for r in R if not low <= r[5] <= high or abs(r[4]) > 55 or (r[4] > 35 and abs(r[5]) > 15) or r[6] > 4
               or not bent <= r[3] <= 140]
        print(f'GATE {c:9}{s:6} dev {u[5]:6.1f}@{u[2]:.2f} {d[5]:6.1f}@{d[2]:.2f}  ext {n[4]:6.1f}@{n[2]:.2f} {x[4]:6.1f}@{x[2]:.2f}  '
              f'cuff {g[6]:5.1f}@{g[2]:.2f}  elbow min {b[3]:5.1f}@{b[2]:.2f}  {"FAIL" if bad else "ok"} {len(bad)}/{len(R)}')
