"""Grow the Manticore's wings on a built runtime GLB (0 credits, no rebuild): Maestro's wings (xm1097 views 0 and 2) are
about twice ours against the body. Every mesh (LODs and shadows) moves its wing vertices away from their side's root
joint (Wing_<side>_1) by a factor 1 + (s - 1) x (the vertex's weight on that side's wing joints); the outer wing joints
move the same way (their rest translations and inverse binds), so every pose grows the wing about its root and the
triangles, UVs and weights stay as they are. The wing keys of every clip are then made again by wing_motion.py with
the overrides given (a lower BASE_RAISE spreads the V wider, as Maestro's; Dead and Death poses for the longer
wings). Base clips and every other channel stay byte for byte.
Usage: wing_scale.py <in glb> <out glb> <scale> [overrides json]
overrides: {"BASE_RAISE": 24, "DEAD": {"L": [...], "R": [...]}, "DEATH": [[t, raise, sweep, fold, wave], ...]}"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import wing_motion as wm  # noqa: E402

src, dst, s = sys.argv[1], sys.argv[2], float(sys.argv[3])
over = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
for k, v in over.items():
    if k == 'DEATH':
        v = [tuple(x) for x in v]
    setattr(wm, k, v)

G = Glb(src)
d = G.doc
names = [n.get('name', '') for n in d['nodes']]
assert len(d['skins']) == 1
skin = d['skins'][0]
joints = skin['joints']
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)   # column-major -> row-major
side_of = {}
for sd in 'LR':
    for k in (1, 2, 3):
        side_of[joints.index(names.index(f'Wing_{sd}_{k}'))] = sd
bind = {slot: np.linalg.inv(ibm[slot]) for slot in side_of}
root = {sd: bind[joints.index(names.index(f'Wing_{sd}_1'))][:3, 3].copy() for sd in 'LR'}
print('WING ROOTS', {k: v.round(3).tolist() for k, v in root.items()})

# vertices: every POSITION accessor once
done = set()
for m in d['meshes']:
    for p in m['primitives']:
        a = p['attributes']
        if a['POSITION'] in done or 'JOINTS_0' not in a:
            continue
        done.add(a['POSITION'])
        P = G.accessor(a['POSITION']).astype(np.float64)
        J = G.accessor(a['JOINTS_0']).astype(int)
        W = G.accessor(a['WEIGHTS_0']).astype(np.float64)
        if d['accessors'][a['WEIGHTS_0']]['componentType'] == 5121:
            W /= 255.0
        elif d['accessors'][a['WEIGHTS_0']]['componentType'] == 5123:
            W /= 65535.0
        moved = 0
        for sd in 'LR':
            slots = [k for k, v in side_of.items() if v == sd]
            w = (W * np.isin(J, slots)).sum(1)
            k = w > 0
            f = 1.0 + (s - 1.0) * w[k]
            P[k] = root[sd] + f[:, None] * (P[k] - root[sd])
            moved += int(k.sum())
        if moved:
            G.set_accessor(a['POSITION'], P.astype(np.float32))
        print('MESH', m.get('name'), 'verts', len(P), 'moved', moved)

# outer joints: rest translation (in the parent's frame) and the bind matrix
for slot, sd in side_of.items():
    ni = joints[slot]
    if names[ni].endswith('_1'):
        continue
    t = np.array(d['nodes'][ni].get('translation', [0, 0, 0]), float)
    d['nodes'][ni]['translation'] = (t * s).tolist()
    b = bind[slot].copy()
    b[:3, 3] = root[sd] + s * (b[:3, 3] - root[sd])
    ibm[slot] = np.linalg.inv(b)
G.set_accessor(skin['inverseBindMatrices'], ibm.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32))

# wing keys again (rotations only), at each channel's own key times
rest = wm.rest_world(d, G)
for anim in d.get('animations', []):
    chans = [c for c in anim['channels'] if names[c['target']['node']].startswith('Wing_')]
    assert all(c['target']['path'] == 'rotation' for c in chans), anim['name']
    by_input = {}
    for c in chans:
        by_input.setdefault(anim['samplers'][c['sampler']]['input'], []).append(c)
    for inp, cs in by_input.items():
        times = G.accessor(inp)
        keys = wm.clip_keys(anim['name'], times, d, G, rest)
        for c in cs:
            G.set_accessor(anim['samplers'][c['sampler']]['output'], keys[names[c['target']['node']]].astype(np.float32))
    print('CLIP', anim['name'], 'wing channels', len(chans), wm.LAST_REPORT.get(anim['name'], ''))
G.save(dst)
print('WING SCALE', s, 'overrides', over, '->', dst)
