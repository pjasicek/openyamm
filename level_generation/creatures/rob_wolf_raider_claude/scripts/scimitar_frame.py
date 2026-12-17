"""Scimitar frame from the Meshy mesh (no Blender): which side of the blade is convex (the cutting edge), the blade
plane, the grip axis and the parts' extents along the length. glTF axes of the Meshy file: +Y toward the tip, X across
the blade's width, Z its thickness. Writes work/scimitar_frame.json.
Args: [<glb>]"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'claude_shared', 'floor'))
from glb_pose import Glb, Model  # noqa: E402

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'meshy', 'scimitar_st_v1', 'model_urls_glb.glb')
g = Glb(path)
# one mesh node with an identity matrix (checked): raw positions are the model's
pr = g.json['meshes'][0]['primitives'][0]
P = g.accessor(pr['attributes']['POSITION']).astype(float)
T = g.accessor(pr['indices']).astype(int).reshape(-1, 3)
prof = json.load(open(os.path.join(HERE, 'work', 'scimitar_profile.json')))
gc = np.array(prof['grip_centre'])
ga = np.array(prof['grip_axis'])
ga /= np.linalg.norm(ga)
y = P[:, 1]
# blade: above the guard (y > -0.25); per 2 % slab the centre of the cross-section in x (the width direction)
rows = []
for lo in np.arange(-0.25, 0.5, 0.02):
    s = P[(y >= lo) & (y < lo + 0.02)]
    if len(s) < 3:
        continue
    rows.append((lo + 0.01, s[:, 0].min(), s[:, 0].max(), s[:, 0].mean(), np.ptp(s[:, 2]), len(s)))
rows = np.array(rows)
# the blade's centre line x(y): a curved blade bows; its chord from the guard to the tip
ys, xmin, xmax, xc = rows[:, 0], rows[:, 1], rows[:, 2], (rows[:, 1] + rows[:, 2]) / 2
chord = np.polyfit([ys[0], ys[-1]], [xc[0], xc[-1]], 1)
bow = xc - np.polyval(chord, ys)
# convex side: the side the centre line bows toward (the sagitta's sign at mid-blade)
mid = np.abs(ys - (ys[0] + ys[-1]) / 2) < 0.15
sag = float(np.mean(bow[mid]))
convex_x = 1.0 if sag > 0 else -1.0
# the edge outline: the convex side's outline (xmax if convex +X) is curved more than the other side's
tip_y = float(y.max())
pommel_y = float(y.min())
out = {'glb': os.path.relpath(path, HERE), 'tris': int(len(T)), 'verts': int(len(P)),
       'length': round(float(tip_y - pommel_y), 4), 'tip_y': round(tip_y, 4), 'pommel_y': round(pommel_y, 4),
       'tip_point': P[np.argmax(y)].round(4).tolist(),
       'grip_centre': gc.round(4).tolist(), 'grip_axis': ga.round(4).tolist(),
       'grip_y': prof['grip_y'], 'grip_len': round(prof['grip_y'][1] - prof['grip_y'][0], 4),
       'grip_radius_median': prof['grip_radius_median'],
       'blade_sagitta_mid': round(sag, 4), 'convex_side_x': convex_x,
       'blade_rows': [[round(float(v), 4) for v in r] for r in rows],
       'blade_width_max': round(float((xmax - xmin).max()), 4),
       'blade_thickness_max': round(float(rows[:, 4].max()), 4)}
json.dump(out, open(os.path.join(HERE, 'work', 'scimitar_frame.json'), 'w'), indent=1)
print('SCIMITAR', json.dumps({k: v for k, v in out.items() if k != 'blade_rows'}))
for r in rows[::3]:
    print('ROW y %.2f x %.3f..%.3f centre %.3f thick %.4f n %d' % tuple(r))
