"""Clip correction for the robe: in the fall and on the floor the base Angel's legs spread and bend (one knee up), and
the robe, which is skinned to the legs, splits and tents. Here the leg chains (thigh, calf, foot, toe) are turned
toward their Standing pose (legs straight and together under the robe, relative to the pelvis) with a weight w(t):
Dead w = 1; Death w eases in over two stages, PART of it in the fall and the rest on the floor. Rotations are slerped on
a 30 fps grid plus
the clip's own key times; every other channel stays byte for byte. Usage: legs_together.py <in glb> <out glb> [part]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

LEGS = [f'B_{s}_{p}' for s in 'LR' for p in ('Thigh', 'Calf', 'Foot', 'Toe0')]
PART = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
# per clip: stages (start, full, share) as fractions of the clip; the weight is the sum of the eased stages
CLIPS = {'Dead': [(0.0, 0.0, 1.0)], 'Death': [(0.15, 0.45, PART), (0.62, 0.86, 1.0 - PART)]}


def slerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + t * (b - a)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def sample(times, quats, t):
    if t <= times[0]:
        return quats[0]
    if t >= times[-1]:
        return quats[-1]
    i = int(np.searchsorted(times, t)) - 1
    f = (t - times[i]) / max(times[i + 1] - times[i], 1e-9)
    return slerp(quats[i], quats[i + 1], f)


src, dst = sys.argv[1:3]
G = Glb(src)
gd = G.doc
names = [n.get('name') for n in gd['nodes']]
anims = {a['name']: a for a in gd['animations']}


def rot_channel(anim, node):
    for ch in anim['channels']:
        if ch['target']['node'] == node and ch['target']['path'] == 'rotation':
            return ch
    return None


target = {}
for j in LEGS:
    if j not in names:
        continue
    ch = rot_channel(anims['Standing'], names.index(j))
    s = anims['Standing']['samplers'][ch['sampler']] if ch else None
    target[j] = G.accessor(s['output'])[0] if s else np.array(gd['nodes'][names.index(j)].get('rotation', [0, 0, 0, 1]))
for clip in CLIPS:
    anim = anims[clip]
    dur = max(gd['accessors'][s['input']]['max'][0] for s in anim['samplers'])
    for j, tq in target.items():
        node = names.index(j)
        ch = rot_channel(anim, node)
        if ch is None:
            continue
        s = anim['samplers'][ch['sampler']]
        times, quats = G.accessor(s['input']), G.accessor(s['output'])
        # Merge at glTF precision so rounding the 30 fps grid cannot duplicate an existing key.
        grid = np.unique(np.concatenate([times, np.arange(0, dur + 1e-6, 1 / 30)]).astype(np.float32))
        grid = grid[grid <= dur + 1e-6]
        out = []
        for t in grid:
            w = 0.0
            for start, full, share in CLIPS[clip]:
                u = 1.0 if full <= start else float(np.clip((t / dur - start) / (full - start), 0, 1))
                w += share * u * u * (3 - 2 * u)
            out.append(slerp(sample(times, quats, t), tq, w))
        gd['bufferViews'].append({'buffer': 0, 'byteLength': 0})
        gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': 5126, 'type': 'SCALAR',
                                'count': 0, 'min': [0.0], 'max': [0.0]})
        tin = len(gd['accessors']) - 1
        G.set_accessor(tin, grid)
        gd['bufferViews'].append({'buffer': 0, 'byteLength': 0})
        gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': 5126, 'type': 'VEC4',
                                'count': 0})
        tout = len(gd['accessors']) - 1
        G.set_accessor(tout, np.array(out, np.float32))
        anim['samplers'].append({'input': tin, 'output': tout, 'interpolation': 'LINEAR'})
        ch['sampler'] = len(anim['samplers']) - 1
    print('LEGS', clip, 'joints', len(target), 'stages', CLIPS[clip])
G.save(dst)
print('WROTE', dst)
