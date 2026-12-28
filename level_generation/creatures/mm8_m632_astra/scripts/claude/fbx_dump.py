"""Donor clips out of FBX files: world positions of the joints at 30 fps, in centimetres-free units (hip height = 1), x = his left, y = forward, z = up.
The list of files is work/donors/fbx.json (ignored). Writes work/donors/<id>.npz."""
import bpy, json, numpy as np, re
from pathlib import Path
P = Path(__file__).resolve().parents[2]
for key, file in json.loads((P / 'work/donors/fbx.json').read_text()).items():
    out = P / 'work/donors' / (key.replace('/', '_') + '.npz')
    if out.exists(): continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.fbx(filepath=file, ignore_leaf_bones=False)
    except Exception as e: print('FAIL', key, e); continue
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.animation_data and o.animation_data.action]
    if not arms: print('NO ANIM', key); continue
    r = arms[0]; a = r.animation_data.action; f0, f1 = a.frame_range; fps = bpy.context.scene.render.fps; n = max(2, round((f1 - f0) / fps * 30) + 1)
    names = [b.name for b in r.pose.bones]; pos = np.zeros((n, len(names), 3)); rot = np.zeros((n, len(names), 3, 3))
    for i, f in enumerate(np.linspace(f0, f1, n)):
        bpy.context.scene.frame_set(int(f), subframe=float(f - int(f)))
        for j, b in enumerate(r.pose.bones):
            m = r.matrix_world @ b.matrix; pos[i, j] = m.translation; q = np.array(m.to_3x3()); rot[i, j] = q / np.linalg.norm(q, axis=0)
    np.savez_compressed(out, names=[re.sub(r'^mixamorig\d*:', '', x) for x in names], pos=pos, rot=rot, dur=(f1 - f0) / fps)
    print(key, n, round((f1 - f0) / fps, 3), len(names))
