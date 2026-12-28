"""Samples donor clips at 30 fps as world matrices in Blender axes -> work/donors/<key>.npz (R, p per joint, rest R0/p0, names, parents).
Reads work/donors.txt (key | path under anim_library | action; git-ignored). Args: keys, none = all not sampled yet; key? lists bones and actions."""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; LIB = P.parents[2] / 'anim_library'; (P / 'work/donors').mkdir(exist_ok=True); last = None
T_ = [[x.strip() for x in l.split('|')] for l in (P / 'work/donors.txt').read_text().splitlines() if l.strip() and l[0] != '#']; ask = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for key, src, act in sorted(T_, key=lambda x: x[1]):
    if (key + '?') in ask: act = '?'
    elif key not in ask if ask else (P / f'work/donors/{key}.npz').exists(): continue
    if src != last:
        bpy.ops.wm.read_factory_settings(use_empty=True); f = str(LIB / src)
        if src.lower().endswith('.glb'): bpy.ops.import_scene.gltf(filepath=f)
        else: bpy.ops.import_scene.fbx(filepath=f, automatic_bone_orientation=False)
        last = src
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene
    if act == '?': print(key, 'bones', [b.name for b in arm.data.bones]); print('actions', [(x.name, tuple(round(q, 1) for q in x.frame_range)) for x in bpy.data.actions])
    if act == '?': continue
    ac = next((x for x in bpy.data.actions if x.name == act or x.name.split('|')[-1] == act or x.name.startswith(act + '_')), None) if act else (arm.animation_data and arm.animation_data.action) or bpy.data.actions[0]
    if ac is None: print('!! no action', key); continue
    if not arm.animation_data: arm.animation_data_create()
    for t in arm.animation_data.nla_tracks: t.mute = True
    arm.animation_data.action = ac
    if hasattr(ac, 'slots') and len(ac.slots): arm.animation_data.action_slot = ac.slots[0]
    fps = sc.render.fps / sc.render.fps_base; f0, f1 = ac.frame_range; T = (f1 - f0) / fps; n = max(2, round(T * 30) + 1); bones = [b.name for b in arm.data.bones]; MW = np.array(arm.matrix_world); S = np.linalg.norm(MW[:3, 0]); un = lambda M: M / np.linalg.norm(M, axis=0)
    R0 = np.array([un((MW @ np.array(b.matrix_local))[:3, :3]) for b in arm.data.bones]); p0 = np.array([(MW @ np.array(b.matrix_local))[:3, 3] for b in arm.data.bones]); R, p = [], []
    for k in range(n):
        x = f0 + (f1 - f0) * k / (n - 1); sc.frame_set(int(np.floor(x)), subframe=float(x - np.floor(x))); arm_ = arm.evaluated_get(bpy.context.evaluated_depsgraph_get()); W = np.array(arm_.matrix_world); M = np.array([W @ np.array(arm_.pose.bones[b].matrix) for b in bones]); R.append([un(m[:3, :3]) for m in M]); p.append(M[:, :3, 3])
    np.savez_compressed(P / f'work/donors/{key}.npz', R=np.array(R), p=np.array(p), R0=R0, p0=p0, names=np.array(bones), parent=np.array([bones.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]), t=np.linspace(0, T, n)); print(f'{key}: {T:.3f} s, {n} frames, height {np.ptp(p0[:, 2]):.2f}')
