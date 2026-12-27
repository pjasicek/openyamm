"""Step 2b, for sources without a GLB: samples FBX clips at 30 fps as world matrices in Blender axes -> work/donors/<key>.npz, the same layout as donor.py. work/donors_fbx.txt: "<key> <file under anim_library/>" per line.
blender --background --factory-startup --python donor_fbx.py [-- key ...]"""
import bpy, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; ROOT = P.parents[2]; only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; (P / 'work/donors').mkdir(exist_ok=True)
for l in (P / 'work/donors_fbx.txt').read_text().splitlines():
    if not l.strip() or l[0] == '#': continue
    key, path = l.split(None, 1)
    if only and key not in only: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=str(ROOT / 'anim_library' / path.strip())); a = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); s = bpy.context.scene; fps = s.render.fps / s.render.fps_base; act = a.animation_data.action; f0, f1 = act.frame_range; n = max(2, round((f1 - f0) / fps * 30) + 1); names = [b.name for b in a.data.bones]
    def split(M): M = np.array(M); R = M[:3, :3]; return R / np.linalg.norm(R, axis=0), M[:3, 3]
    rest = [split(a.matrix_world @ b.matrix_local) for b in a.data.bones]; Rs, ps = [], []; t = np.arange(n) / 30
    for k in t:
        f = f0 + k * fps; s.frame_set(int(f), subframe=float(f - int(f))); bpy.context.view_layer.update(); q = [split(a.matrix_world @ a.pose.bones[m].matrix) for m in names]; Rs.append([x[0] for x in q]); ps.append([x[1] for x in q])
    np.savez_compressed(P / f'work/donors/{key}.npz', R=np.array(Rs), p=np.array(ps), R0=np.array([x[0] for x in rest]), p0=np.array([x[1] for x in rest]), names=np.array(names), parent=np.array([names.index(b.parent.name) if b.parent else -1 for b in a.data.bones]), t=t); print('DONOR', key, round(t[-1], 3), 's', 'height', np.ptp(np.array([x[1] for x in rest])[:, 2]).round(2), flush=True)
