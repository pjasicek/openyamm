"""Samples library clips at 30 fps: anim_dump.py <out.npz> <file[#clip][@start-end]> ... World matrices of every joint (Blender axes) and the
rest pose, for GLB donor rigs and FBX clips alike. Keys: <tag>|names, |parent, |rest, |M (frames, joints, 4, 4)."""
import bpy, sys
from pathlib import Path
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; out = {}; R = Path(__file__).resolve().parents[4]
for spec in a[1:]:
    f, _, clip = spec.partition('#'); f = R / 'anim_library' / f
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(f)) if f.suffix == '.glb' else bpy.ops.import_scene.fbx(filepath=str(f))
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); names = [b.name for b in rig.data.bones]; par = [names.index(b.parent.name) if b.parent else -1 for b in rig.data.bones]
    acts = [x for x in bpy.data.actions if not clip or x.name.split('_' + rig.name)[0] == clip or x.name == clip]
    if not acts: print('NO CLIP', clip, [x.name for x in bpy.data.actions]); continue
    for act in acts[:1]:
        rig.animation_data_create()
        for t in rig.animation_data.nla_tracks: t.mute = True
        rig.animation_data.action = act
        if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
        f0, f1 = act.frame_range; M = []
        n = max(2, round((f1 - f0)) + 1)
        for i in range(n):
            x = f0 + i; sc.frame_set(int(x), subframe=x - int(x)); M.append([np.array(rig.matrix_world @ rig.pose.bones[k].matrix) for k in names])
        tag = f.stem.replace('RPG-Character@', '') + ('_' + clip if clip else ''); M = np.array(M); out |= {tag + '|names': np.array(names), tag + '|parent': np.array(par), tag + '|rest': np.array([np.array(rig.matrix_world @ rig.data.bones[k].matrix_local) for k in names]), tag + '|M': M}
        print('CLIP', tag, len(M), 'frames', len(names), 'joints', M[..., :3, 3].min((0, 1)).round(2), M[..., :3, 3].max((0, 1)).round(2))
np.savez_compressed(a[0], **out)
