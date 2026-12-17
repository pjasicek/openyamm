"""Profile of the Meshy scimitar along its length (glTF Y, -0.5 pommel .. +0.5 tip), without Blender.
Per 1 % slab: vertex count, x/z extent and the centre. Finds the grip (the narrowest run between the guard and the
pommel), its centre, axis direction and radius. Writes work/scimitar_profile.json. Args: [<glb>]"""
import json
import os
import struct
import sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'meshy', 'scimitar_st_v1', 'model_urls_glb.glb')
b = open(path, 'rb').read()
n = struct.unpack_from('<I', b, 12)[0]
j = json.loads(b[20:20 + n])
bin0 = 20 + n + 8
acc = j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['POSITION']]
bv = j['bufferViews'][acc['bufferView']]
off = bin0 + bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
P = np.frombuffer(b, dtype=np.float32, count=acc['count'] * 3, offset=off).reshape(-1, 3)
y = P[:, 1]
rows = []
for k in range(100):
    lo, hi = -0.5 + k * 0.01, -0.5 + (k + 1) * 0.01
    s = P[(y >= lo) & (y < hi)]
    if len(s) == 0:
        rows.append(None)
        continue
    rows.append({'y': round((lo + hi) / 2, 3), 'n': int(len(s)),
                 'wx': round(float(np.ptp(s[:, 0])), 4), 'wz': round(float(np.ptp(s[:, 2])), 4),
                 'cx': round(float(s[:, 0].mean()), 4), 'cz': round(float(s[:, 2].mean()), 4)})
for r in rows[:40]:
    print(r)
# grip: within the lowest 30 %, the slabs narrower than 0.035 in x and z (sparse slabs with < 5 vertices pass),
# longest contiguous run
run, best = [], []
for r in rows[:30]:
    if r and (r['n'] < 5 or (r['wx'] < 0.035 and r['wz'] < 0.035)):
        run.append(r)
        if len(run) > len(best):
            best = list(run)
    else:
        run = []
g0, g1 = best[0]['y'] - 0.005, best[-1]['y'] + 0.005
G = P[(y >= g0) & (y <= g1)]
c = G.mean(0)
u, s, vt = np.linalg.svd(G - c)
axis = vt[0] if vt[0][1] > 0 else -vt[0]
d = G - c
radial = d - np.outer(d @ axis, axis)
rad = float(np.median(np.linalg.norm(radial, axis=1)))
out = {'glb': os.path.relpath(path, HERE), 'grip_y': [round(g0, 3), round(g1, 3)], 'grip_centre': c.round(4).tolist(),
       'grip_axis': axis.round(4).tolist(), 'grip_radius_median': round(rad, 4), 'length': float(np.ptp(y)),
       'blade_thickness_max': float(max(r['wz'] for r in rows[40:] if r)), 'rows': rows}
json.dump(out, open(os.path.join(HERE, 'work', 'scimitar_profile.json'), 'w'), indent=1)
print({k: v for k, v in out.items() if k != 'rows'})
