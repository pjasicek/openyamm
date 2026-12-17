"""Torn-face check on an exported check GLB (offline, softrender): the wolf body (the largest welded component on wolf
bones) posed at clip times and seen from several sides, close on the fore half (head, neck, chest, shoulders) and the
hind half. Back faces of the wolf body that show are counted (pixels) and drawn red; every other part is drawn pale
blue and its back faces are not counted (open shells by design).
Usage: python3 render_tears.py <glb> <tag>   -> review/tears/<tag>_*.png, review/tears/<tag>_sheet.png, work/tears_<tag>.json"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = HERE.parent
sys.path.insert(0, str(N.parents[0] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model  # noqa: E402
import softrender as SR  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

GLB, TAG = sys.argv[1], sys.argv[2]
OUTD = N / 'review' / 'tears'
OUTD.mkdir(parents=True, exist_ok=True)
POSES = [('Standing', 0.0), ('Hit', 0.6), ('AttackMelee', 0.414), ('AttackMelee', 0.7), ('Running', 0.2),
         ('Walking', 0.45), ('Death', 0.9), ('Fidget', 1.5)]
VIEWS = {'L': (1, 0, 0.25), 'R': (-1, 0, 0.25), 'under': (0.3, 0, -1), 'front': (0, 1, 0.2), 'top': (0.2, 0, 1)}

g = Glb(GLB)
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
SK = [p for p in m.primitives if p['skinned']]
assert len(SK) == 1, 'one skinned primitive expected'
X0 = SK[0]['positions']
T = SK[0]['triangles']
JN = np.array([names[j] for j in m.joints])
dom = JN[SK[0]['joints'][np.arange(len(X0)), SK[0]['weights'].argmax(1)]]
# weld by position, components over triangles
key = np.round(X0, 5)
_, weld = np.unique(key, axis=0, return_inverse=True)
weld = weld.ravel()
par = np.arange(weld.max() + 1)


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


for t in T:
    a, b, c = (find(weld[i]) for i in t)
    par[b] = a
    par[c] = a
root = np.array([find(weld[i]) for i in range(len(X0))])
labs, counts = np.unique(root, return_counts=True)
wolfish = np.array([not d.startswith('B_') for d in dom])
best = max((lab for lab in labs), key=lambda lab: ((root == lab) & wolfish).sum())
body_v = root == best
body_t = body_v[T].all(1)
cols = np.where(body_t[:, None], np.array([0.75, 0.73, 0.70]), np.array([0.55, 0.68, 0.85]))


def zup(P):
    return np.c_[P[:, 0], -P[:, 2], P[:, 1]]


B0 = zup(X0)
jaw = np.isin(dom, ['Bone28', 'Bone30'])
head_dir = np.sign(B0[jaw, 1].mean() - B0[body_v, 1].mean())
REP = {'glb': GLB, 'body_verts_glb': int(body_v.sum()), 'body_tris': int(body_t.sum()), 'head_dir_y': float(head_dir),
       'poses': {}}
files = []
for clip, t in POSES:
    if clip not in m.clips:
        continue
    P = zup(m.skinned_positions(m.world(m.sample(clip, t)))[0][0])
    yb = P[body_v, 1]
    mid = 0.5 * (yb.min() + yb.max())
    for half in ('fore', 'hind'):
        sel = body_v & ((P[:, 1] - mid) * head_dir > (-0.1 if half == 'fore' else -1e9)) & \
            ((P[:, 1] - mid) * head_dir < (1e9 if half == 'fore' else 0.1))
        for vn, d in VIEWS.items():
            if half == 'hind' and vn == 'front':
                d = (0, -1, 0.2)
            d = np.array(d, float)
            if vn == 'front' or (half == 'hind' and vn == 'front'):
                d[1] *= head_dir
            fn = OUTD / f'{TAG}_{clip}_{t:.2f}_{half}_{vn}.png'
            _, ids, facing = SR.render(P, T, d, (0, 0, 1), str(fn), colours=cols, size=420, frame_pts=P[sel],
                                       margin=1.15, ids=True)
            seen = ids[ids >= 0]
            bad = int((body_t[seen] & ~facing[seen]).sum())
            REP['poses'].setdefault(f'{clip}@{t:.2f}', {})[f'{half}_{vn}'] = bad
            files.append((fn, bad))
tot = {k: sum(v.values()) for k, v in REP['poses'].items()}
REP['backface_px_per_pose'] = tot
REP['backface_px_total'] = int(sum(tot.values()))
json.dump(REP, open(N / 'work' / f'tears_{TAG}.json', 'w'), indent=1)
# sheet: every image with its red-pixel count
cols_n = 10
tile = 210
rows = (len(files) + cols_n - 1) // cols_n
sheet = Image.new('RGB', (cols_n * tile, rows * tile), (0, 0, 0))
for k, (fn, bad) in enumerate(files):
    im = Image.open(fn).convert('RGB').resize((tile - 2, tile - 2))
    ImageDraw.Draw(im).text((4, 3), f'{fn.stem[len(TAG) + 1:]} {bad}', fill=(255, 255, 0))
    r, c = divmod(k, cols_n)
    sheet.paste(im, (c * tile, r * tile))
sheet.save(OUTD / f'{TAG}_sheet.png')
print('TEARS', TAG, json.dumps(tot), 'total', REP['backface_px_total'], 'body verts', REP['body_verts_glb'])
