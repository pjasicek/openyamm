"""Which faces of the base mesh make the head piece: the selection whose vertex numbers face_low.py uses. Writes scripts/skin_faces.npy (body face numbers)."""
import bpy, numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; bpy.ops.wm.open_mainfile(filepath=str(P.parent / 'mm8_m424_opus/work/body.blend')); me = bpy.data.objects['Body'].data
k = lambda c: abs(c.x) < .16 and c.z > 1.30 and (c.z > 1.50 or (c.y < 0 and abs(c.x) < .10) or (c.z > 1.455 and abs(c.x) < .13)); f = [p.index for p in me.polygons if k(p.center)]
print(len(f), 'faces of', len(me.polygons), 'vertices', len(me.vertices)); np.save(P / 'scripts/skin_faces.npy', np.array(f, 'i4'))
