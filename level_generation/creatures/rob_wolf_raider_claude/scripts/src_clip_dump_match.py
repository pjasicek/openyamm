"""Dump every clip of a humanoid set GLB whose action name contains one of the given words, in our convention (as
src_clip_dump.py: armature turned 180 degrees about Z, faces -Y): per clip, at 30 fps, every B_* bone's world rotation
(3x3, scale removed) and head. Prints the action names it found.
Args: -- <set glb> <out npz> <word> [<word> ...]"""
import bpy, sys, os, math  # noqa: E401
import numpy as np
from mathutils import Matrix

a = sys.argv[sys.argv.index('--') + 1:]
glb, out, words = a[0], a[1], a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
fps = sc.render.fps / sc.render.fps_base
TURN = Matrix.Rotation(math.pi, 4, 'Z')
W = TURN @ arm.matrix_world
names = [b.name for b in arm.data.bones if b.name.startswith('B_')]
acts = {x.name.split('@')[-1].split('|')[-1]: x for x in bpy.data.actions}
print('ACTIONS', len(acts), ' '.join(sorted(acts)))
res = {'names': np.array(names)}
for c, act in sorted(acts.items()):
    if not any(w.lower() in c.lower() for w in words):
        continue
    arm.animation_data.action = act
    if getattr(act, 'slots', None) is not None and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    dur = (f1 - f0) / fps
    nf = int(round(dur * 30))
    R, H = [], []
    for i in range(nf + 1):
        sf = f0 + i / 30.0 * fps
        sc.frame_set(int(math.floor(sf)), subframe=sf - math.floor(sf))
        Rf, Hf = [], []
        for nm in names:
            M = W @ arm.pose.bones[nm].matrix
            Rf.append(np.array(M.to_3x3().normalized()))
            Hf.append(np.array(M.translation))
        R.append(Rf)
        H.append(Hf)
    res['R_' + c] = np.array(R)
    res['H_' + c] = np.array(H)
    print('CLIP', c, nf + 1, 'frames', round(dur, 3), 's')
np.savez_compressed(out, **res)
print('DUMPED', out)
