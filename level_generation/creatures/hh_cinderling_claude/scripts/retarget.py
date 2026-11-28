"""G3 retarget: Mixamo FBX clips -> our rig, WORLD rotation change copy (D(t) = A(t) A_rest^-1 of the Mixamo bone).
Per bone a blend between ABSOLUTE (our bone takes the source bone's direction: B = D q^-1 B0, q = swing from the
source segment onto ours; arms, hands) and RELATIVE (our rest pose plus the source's change: B = D B0; legs, which are
digitigrade, so absolute human shin/foot directions would flatten the hock; pelvis, neck, head) - weights in
clips.json 'rel'. Forearms keep only their swing (the source roll goes to the hand, which is set in world space).
Pelvis travel = source hips travel x leg-length ratio k; 'inplace_linear' removes the mean forward speed (walk/run),
'inplace' removes all horizontal travel, 'half' halves it (death), 'keep' keeps it (attack lunge returns).
Keys at 30 fps. Unmapped bones (tail, wings, sockets) stay at rest (anim_layers.py adds them).
Args: -- <in blend> <out blend> [role ...]"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REPO = os.path.abspath(os.path.join(P, '..', '..', '..'))
CFG = json.load(open(os.path.join(P, 'scripts', 'clips.json')))
only = set(a[2:])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
sc = bpy.context.scene; rig = bpy.data.objects['Rig']
MAP = {'B_Pelvis': ('Hips', 'Spine'), 'B_Spine': ('Spine', 'Spine1'), 'B_Spine1': ('Spine1', 'Spine2'),
       'B_Spine2': ('Spine2', 'Neck'), 'B_Neck': ('Neck', 'Head'), 'B_Head': ('Head', 'HeadTop_End')}
for s, side in (('L', 'Left'), ('R', 'Right')):
    MAP.update({f'B_{s}_Clavicle': (f'{side}Shoulder', f'{side}Arm'), f'B_{s}_UpperArm': (f'{side}Arm', f'{side}ForeArm'),
                f'B_{s}_Forearm': (f'{side}ForeArm', f'{side}Hand'), f'B_{s}_Hand': (f'{side}Hand', f'{side}HandMiddle1'),
                f'B_{s}_Thigh': (f'{side}UpLeg', f'{side}Leg'), f'B_{s}_Calf': (f'{side}Leg', f'{side}Foot'),
                f'B_{s}_Foot': (f'{side}Foot', f'{side}ToeBase'), f'B_{s}_Toe0': (f'{side}ToeBase', f'{side}Toe_End')})
def relw(n):
    if n in CFG['rel']: return CFG['rel'][n]
    return CFG['rel'][n.split('_')[-1]]
bones = [b for b in rig.data.bones]                       # parents first
Mrest = {b.name: b.matrix_local.copy() for b in bones}
par = {b.name: b.parent.name if b.parent else None for b in bones}
B0 = {n: m.to_3x3() for n, m in Mrest.items()}
def leglen(P, a, b, c): return (P(a) - P(b)).length + (P(b) - P(c)).length
ours = lambda n: Mrest[n].translation
k_our = (ours('B_L_Thigh') - ours('B_L_Calf')).length + (ours('B_L_Calf') - ours('B_L_Foot')).length + (ours('B_L_Foot') - ours('B_L_Toe0')).length
FPS = 30.0
for clip in CFG['clips']:
    if only and clip['role'] not in only: continue
    before = set(bpy.data.objects); acts_before = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=os.path.join(REPO, clip['fbx']))
    fps_src = sc.render.fps / sc.render.fps_base
    src = next(o for o in set(bpy.data.objects) - before if o.type == 'ARMATURE')
    sact = src.animation_data.action
    pre = 'mixamorig:'
    SW = src.matrix_world
    src.animation_data.action = None
    for pb in src.pose.bones: pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    SPos = lambda n: SW @ src.pose.bones[pre + n].head
    A0inv = {n: (SW @ src.pose.bones[pre + MAP[n][0]].matrix).to_3x3().normalized().inverted() for n in MAP}
    Q = {}
    for n, (h, c) in MAP.items():
        sseg = SPos(c) - SPos(h)
        oseg = Vector(B0[n].col[1])
        q = sseg.rotation_difference(oseg)
        Q[n] = q.inverted().slerp(Quaternion(), relw(n)).to_matrix()
    hips0 = SPos('Hips').copy()
    k = k_our / (leglen(SPos, 'LeftUpLeg', 'LeftLeg', 'LeftFoot') + (SPos('LeftFoot') - SPos('LeftToeBase')).length)
    src.animation_data.action = sact
    f0, f1 = sact.frame_range
    t0 = clip.get('t0', 0.0); t1 = clip.get('t1') or (f1 - f0) / fps_src
    n_out = int(round((t1 - t0) * FPS))
    # pass 1: hips path
    hp = []
    for i in range(n_out + 1):
        sf = f0 + (t0 + i / FPS) * fps_src; sc.frame_set(int(math.floor(sf)), subframe=sf - math.floor(sf))
        hp.append(np.array(SPos('Hips')))
    hp = np.array(hp); d = (hp - np.array(hips0)) * k
    tr = clip.get('travel', 'keep')
    if tr == 'inplace': d[:, :2] = 0
    elif tr == 'inplace_linear':
        tt = np.arange(len(d)); 
        for ax in (0, 1): d[:, ax] -= np.polyval(np.polyfit(tt, d[:, ax], 1), tt)
    elif tr == 'half': d[:, :2] *= 0.5
    if clip['role'] in bpy.data.actions: bpy.data.actions.remove(bpy.data.actions[clip['role']])
    act = bpy.data.actions.new(clip['role']); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    pbs = rig.pose.bones
    for pb in pbs: pb.rotation_mode = 'QUATERNION'
    for i in range(n_out + 1):
        sf = f0 + (t0 + i / FPS) * fps_src; sc.frame_set(int(math.floor(sf)), subframe=sf - math.floor(sf))
        Mp = {}
        for b in bones:
            n = b.name; p = par[n]
            chain = (Mp[p] @ Mrest[p].inverted() @ Mrest[n]) if p else Mrest[n].copy()
            if n in MAP:
                A = (SW @ src.pose.bones[pre + MAP[n][0]].matrix).to_3x3().normalized()
                R = A @ A0inv[n] @ Q[n] @ B0[n]
                Md = R.to_4x4(); Md.translation = chain.translation
                if n == 'B_Pelvis': Md.translation = Mrest[n].translation + Vector(d[i])
                basis = chain.inverted() @ Md
                if n.endswith('Forearm'):
                    q = basis.to_quaternion(); tw = 2 * math.atan2(q.y, q.w)
                    q = q @ Quaternion((0, 1, 0), -tw); basis = q.to_matrix().to_4x4()
                    Md = chain @ basis
            else:
                basis = Matrix(); Md = chain
            Mp[n] = chain @ basis if n in MAP and not n.endswith('Forearm') else Md
            pb = pbs[n]
            loc, rot, _ = basis.decompose()
            pb.rotation_quaternion = rot
            if n == 'B_Pelvis':
                pb.location = loc; pb.keyframe_insert('location', frame=i)
            pb.keyframe_insert('rotation_quaternion', frame=i)
    act.use_frame_range = True; act.frame_start, act.frame_end = 0, n_out
    rig.animation_data.action = None
    for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o, do_unlink=True)
    for x in set(bpy.data.actions) - acts_before - {act}: bpy.data.actions.remove(x)
    print(f'RETARGET {clip["role"]} <- {os.path.basename(clip["fbx"])} {t0:.2f}-{t1:.2f}s: {n_out + 1} frames, leg ratio k {k:.3f}, '
          f'pelvis dz cm {100 * d[:, 2].min():.1f}..{100 * d[:, 2].max():.1f}, travel {tr}')
sc.render.fps = 30; sc.render.fps_base = 1
for pb in rig.pose.bones: pb.matrix_basis = Matrix()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]))
