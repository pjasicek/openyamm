#!/usr/bin/env python3
"""One grip moment, before and after, with the measured wrap printed on the shots (coordinator 2026-12-11: is the
frame in the sheet the frame the gate measured?).

For each grip-check viewer model (prop merged as skin on its joint): viewer shots of the right hand at <clip> <t>
(grip_shots.py: world 'below' plus hand-frame views), and at exactly that time the wrap the L7 gate
(rob_crusader_claude/scripts/grip_sheet.py) measures: per finger the angle round the prop's long axis its vertices
cover within 35 mm of the axis; the thumb's gap to the handle; also the finger keys at that time against the rest pose
(a clip key overriding the solved fist would show here). Writes <out dir>/<clip>_<t>_panel.png.

Usage: grip_moment_panel.py <viewer dir> <out dir> <clip> <t> <prop joint> <model id> [...] [--views below,distal,ulnar,palm]
       [--dist 0.45]"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

argv = sys.argv[1:]
views, dist = 'below,distal,ulnar,palm', '0.45'
if '--views' in argv:
    k = argv.index('--views')
    views = argv[k + 1]
    del argv[k:k + 2]
if '--dist' in argv:
    k = argv.index('--dist')
    dist = argv[k + 1]
    del argv[k:k + 2]
viewer, out, clip, t, joint = Path(argv[0]).resolve(), Path(argv[1]).resolve(), argv[2], float(argv[3]), argv[4]
mids = argv[5:]
out.mkdir(parents=True, exist_ok=True)
here = Path(__file__).resolve().parent


def measure(mid):
    g = Glb(viewer / f'{mid}.glb')
    m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    ni = {n: i for i, n in enumerate(names)}
    jn = [names[j] for j in m.joints]
    skinned = [k for k, p in enumerate(m.primitives) if p['skinned']]
    dom = np.concatenate([m.primitives[k]['joints'][np.arange(len(m.primitives[k]['joints'])),
                                                      m.primitives[k]['weights'].argmax(1)] for k in skinned])
    dname = np.array([jn[d] for d in dom])
    W = m.world(m.sample(clip, t))
    sp = m.skinned_positions(W)
    P = np.concatenate([sp[k][0] for k in skinned])
    prop = P[dname == joint]
    u = np.linalg.svd(prop - prop.mean(0))[2][0]
    # as L7: the hand block's centroid, the handle points within 7.5 cm of the fist, the axis through their centroid
    hc = P[dname == 'B_R_Hand'].mean(0)
    fist = P[np.char.startswith(dname.astype(str), 'B_R_Hand') | np.char.startswith(dname.astype(str), 'B_R_Finger')]
    near = prop[np.linalg.norm(prop - fist.mean(0), axis=1) < 0.075]
    pc = near.mean(0)
    closest = pc + u * (hc - pc).dot(u)
    e1 = np.cross(u, [0.0, 1.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    q = near
    rad = np.percentile(np.linalg.norm((q - closest) - np.outer((q - closest) @ u, u), axis=1), 75) if len(q) else 0.0
    wraps = {}
    for f, label in ((0, 'thumb'), (1, 'index'), (2, 'middle'), (3, 'ring'), (4, 'little')):
        X = P[np.char.startswith(dname.astype(str), f'B_R_Finger{f}')] - closest
        r = np.linalg.norm(X - np.outer(X @ u, u), axis=1)
        if f == 0:
            wraps['thumb gap mm'] = round(float(max(r.min() - rad, 0)) * 1000, 1)
        X = X[r < 0.035]
        if not len(X):
            wraps[label] = 0
            continue
        ang = np.sort(np.degrees(np.arctan2(X @ e2, X @ e1)) % 360)
        wraps[label] = int(round(360 - np.diff(np.r_[ang, ang[0] + 360]).max()))
    loc = m.sample(clip, t)
    dev = 0.0
    for n in names:
        if n and n.startswith('B_R_Finger'):
            q0 = np.asarray(g.json['nodes'][ni[n]].get('rotation', [0, 0, 0, 1]), float)
            q1 = np.asarray(loc.get(ni[n], m.rest[ni[n]])[1], float)
            dev = max(dev, float(np.degrees(2 * np.arccos(min(1.0, abs(q0 @ q1) / np.linalg.norm(q1))))))
    wraps['finger keys vs rest deg'] = round(dev, 2)
    return wraps


rows = []
for mid in mids:
    subprocess.run(['python3', str(here / 'grip_shots.py'), str(viewer), mid, str(out / mid), f'{mid} {clip} {t}',
                    f'moment:{clip}:{t}', '--views', views, '--dist', dist], check=True, capture_output=True, text=True)
    rows.append((mid, measure(mid)))
cw, ch = 420, 340
vs = views.split(',')
sheet = Image.new('RGB', (cw * len(vs), (ch + 44) * len(rows) + 24), (24, 26, 30))
dr = ImageDraw.Draw(sheet)
dr.text((6, 5), f'right hand at {clip} {t:.3f} s; numbers measured at exactly this time (L7 wrap method)',
        fill=(240, 240, 240))
for r, (mid, w) in enumerate(rows):
    y = 24 + r * (ch + 44)
    dr.text((4, y + 2), f'{mid}: wrap deg ' + ', '.join(f'{k} {v}' for k, v in w.items()), fill=(255, 220, 120))
    for c, v in enumerate(vs):
        im = Image.open(out / mid / f'{mid}_moment_{v}.png').convert('RGB')
        W_, H_ = im.size
        im = im.crop(((W_ - 760) // 2, (H_ - 615) // 2, (W_ + 760) // 2, (H_ + 615) // 2)).resize((cw, ch))
        sheet.paste(im, (c * cw, y + 40))
        dr.text((c * cw + 4, y + 24), v, fill=(235, 235, 235))
path = out / f'{clip}_{t:.3f}_panel.png'
sheet.save(path)
for mid, w in rows:
    print(mid, w)
print('PANEL', path)
