"""Bake the Brood Mother's egg sac (eggs/export/hh_brood_eggsac.glb, all LODs) into Socket_Sac space so the engine's
attachment (vertex x socket world matrix) puts it on the abdomen: neck toward the front at SAC_NECK (Blender coords,
joining the abdomen at Abd1/Abd2), the swollen end rising toward the back at SAC_PITCH degrees above the horizontal,
length SAC_LEN m in body-model metres. H-62 (2026-11-25): enlarged from 0.86 m lying flat behind the thorax (hidden
from the front) to 1.5 m rising over the abdomen, so the sac is the first thing seen from the front.
The socket bone's scale keys (anim.py `sac`) make it pulse; scripts/sac_death_keys.py lays it on the floor in
Death/Dead. Writes export/hh_brood_eggsac.glb (or --out).
Usage: make_sac_attachment.py [--len M] [--neck x,y,z] [--pitch DEG] [--out GLB]"""
import sys, json, math, argparse
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]
R = P.parents[2]
sys.path.insert(0, str(R / 'tools'))
from build_actor_lods import read_glb, write_glb
SAC_LEN = 1.5
SAC_NECK = (0.0, 0.06, 0.78)       # Blender x, y (backward), z (up): the neck end of the long axis
SAC_PITCH = 38.0                   # degrees: the swollen end raised toward the back
ap = argparse.ArgumentParser()
ap.add_argument('--len', type=float, default=SAC_LEN)
ap.add_argument('--neck', default=','.join(map(str, SAC_NECK)))
ap.add_argument('--pitch', type=float, default=SAC_PITCH)
ap.add_argument('--out')
args = ap.parse_args()
SAC_LEN, SAC_PITCH = args.len, args.pitch
SAC_NECK = tuple(float(v) for v in args.neck.split(','))


def trs(n):
    if 'matrix' in n:
        return np.array(n['matrix'], float).reshape(4, 4).T
    t = np.array(n.get('translation', [0, 0, 0]), float)
    x, y, z, w = n.get('rotation', [0, 0, 0, 1])
    s = np.array(n.get('scale', [1, 1, 1]), float)
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4); m[:3, :3] = r * s; m[:3, 3] = t
    return m


doc, _ = read_glb(P / 'work' / 'skeleton.glb')
parent = {c: i for i, n in enumerate(doc['nodes']) for c in n.get('children', [])}
idx = next(i for i, n in enumerate(doc['nodes']) if n.get('name') == 'Socket_Sac')
M = np.eye(4); i = idx
while i is not None:
    M = trs(doc['nodes'][i]) @ M; i = parent.get(i)
sac, binary = read_glb(R / 'level_generation/creatures/hh_brood_claude/eggs/export/hh_brood_eggsac.glb')
binary = bytearray(binary)


def acc(k):
    a = sac['accessors'][k]; v = sac['bufferViews'][a['bufferView']]
    n = {'VEC3': 3, 'VEC4': 4}[a['type']]
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride', 4 * n)
    assert a['componentType'] == 5126 and stride == 4 * n
    return off, a['count'], n


pos0 = sac['meshes'][0]['primitives'][0]['attributes']['POSITION']
o, c, n = acc(pos0)
p = np.frombuffer(bytes(binary[o:o + c * 12]), np.float32).reshape(-1, 3)
lo, hi = p.min(0), p.max(0)
# neck end: the end of the long (x) axis with the smaller cross-section
ends = [p[p[:, 0] < lo[0] + .12 * (hi[0] - lo[0])], p[p[:, 0] > hi[0] - .12 * (hi[0] - lo[0])]]
spread = [np.ptp(e[:, 1]) + np.ptp(e[:, 2]) for e in ends]
neck = -1 if spread[0] < spread[1] else 1
s = SAC_LEN / (hi[0] - lo[0])
ctr = (lo + hi) / 2
# glTF frame: Blender (x, y, z) -> glTF (x, z, -y); body front (-Y Blender) = +Z glTF.  Rotate the neck (+-x) onto +z.
ang = math.atan2(neck, 0)            # rotation about +Y taking (neck, 0, 0) to (0, 0, 1)
ang = -math.pi / 2 * neck
R3 = np.array([[math.cos(ang), 0, math.sin(ang)], [0, 1, 0], [-math.sin(ang), 0, math.cos(ang)]])
assert np.allclose(R3 @ np.array([neck, 0, 0]), [0, 0, 1])
# Then pitch the swollen end (-z) up toward the back: rotation about +x taking (0, 0, -1) to (0, sin a, -cos a).
a = math.radians(SAC_PITCH)
RX = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
lin0 = RX @ R3 * s
neck_src = ctr.copy(); neck_src[0] = lo[0] if neck < 0 else hi[0]
target = np.array([SAC_NECK[0], SAC_NECK[2], -SAC_NECK[1]])
Pm = np.eye(4); Pm[:3, :3] = lin0; Pm[:3, 3] = target - lin0 @ neck_src
A = np.linalg.inv(M) @ Pm
lin = A[:3, :3]; nrm = np.linalg.inv(lin).T
done = set()
for mesh in sac['meshes']:
    for prim in mesh['primitives']:
        at = prim['attributes']
        for key, kind in (('POSITION', 'p'), ('NORMAL', 'n'), ('TANGENT', 't')):
            if key not in at or at[key] in done:
                continue
            done.add(at[key]); o, c, n = acc(at[key])
            v = np.frombuffer(bytes(binary[o:o + c * n * 4]), np.float32).reshape(-1, n).copy()
            if kind == 'p':
                v[:, :3] = v[:, :3] @ lin.T + A[:3, 3]
                sac['accessors'][at[key]]['min'] = v.min(0).tolist(); sac['accessors'][at[key]]['max'] = v.max(0).tolist()
            else:
                w = v[:, :3] @ nrm.T; v[:, :3] = w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
            binary[o:o + c * n * 4] = v.astype(np.float32).tobytes()
out = Path(args.out) if args.out else P / 'export' / 'hh_brood_eggsac.glb'
out.parent.mkdir(exist_ok=True)
write_glb(out, sac, bytes(binary))
print('SAC neck', neck, 'scale', round(s, 3), 'socket translation', M[:3, 3].round(3), 'det', round(np.linalg.det(lin), 4))
