"""V-C2b-court5: joint search of the hand-in-prop transform of one solved fist (polish json key), fingers as solved:
translations on a 3D grid (prop space, +-<mm> in <step> mm) times small turns about the prop axes, scored on the
gate's hand samples (exact signed): worst pen of every label (palm, F0-F5) and the palm/digit gaps. Prints the best
candidates; with --write <out json> stores the best X into a copy of the polish json (other keys unchanged).

    fist_shift.py <web_relax spec json> <hand key> [--mm 4] [--step 1] [--deg 0,4,8] [--write work/grip_polish_x.json]
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grip_polish6 as gp  # noqa: E402
from grip_polish6 import Body, Prop, rg, mf, ExactSigned  # noqa: E402

a = sys.argv[1:]
opt = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2)}
root = Path(a[0]).resolve().parent
spec = json.loads(Path(a[0]).read_text())
hand = [h for h in spec['hands'] if h['key'] == a[1]][0]
src = json.loads((root / spec['out']).read_text())
pol = src[a[1]]
body = Body(root / spec['body']); side = hand['side']; prop = Prop(root / hand['file'])
hn = body.names[f'B_{side}_Hand']; rc, rt = hand['ref']
P = mf.Pose(body, rc, [rt])
for nm, q in pol['fingers'].items():
    P.loc['r'][0, body.names[nm]] = q
P.refresh(0)
X = np.array(pol['X']); Mp0 = P.W[0, hn] @ np.linalg.inv(X)
grip = mf.Grip(prop, hand['surface'], hand.get('grip_point'))
tris, labels = gp.hand_samples(body, side)
exact = ExactSigned(prop.rest, prop.faces)
pts = body.skin(P.W[0]); S = np.einsum('sk,tkj->tsj', gp.BARY, pts[tris]).reshape(-1, 3)


def score(Mp):
    loc = rg.transform(np.linalg.inv(Mp), S)
    sd = exact.signed(loc); gd, _ = grip.gtree.query(loc, workers=-1)
    per = {lab: (max(0, -sd[labels[lab]].min()) * 1000, gd[labels[lab]].min() * 1000) for lab in labels if labels[lab].any()}
    pen = max(v[0] for v in per.values()); gap = max(v[1] for v in per.values())
    return pen, gap, per


mm = float(opt.get('--mm', 4)); st = float(opt.get('--step', 1)); degs = [float(x) for x in opt.get('--deg', '0,4').split(',')]
r = np.arange(-mm, mm + 1e-9, st) / 1000
turns = [np.eye(3)] + [mf.axis_angle(ax * s, d * np.pi / 180) for d in degs if d for ax in np.eye(3) for s in (1, -1)]
res = []
for R in turns:
    for dx, dy, dz in itertools.product(r, r, r):
        T = np.eye(4); T[:3, :3] = R; T[:3, 3] = [dx, dy, dz]
        pen, gap, per = score(Mp0 @ T)
        res.append((max(pen - 2.5, 0) * 10 + max(gap - 2.5, 0), pen, gap, T, per))
res.sort(key=lambda x: (x[0], x[1] + x[2]))
p0 = score(Mp0)
print('as polished: pen %.2f gap %.2f' % p0[:2], {k: [round(u, 2), round(v, 2)] for k, (u, v) in p0[2].items()})
for c, pen, gap, T, per in res[:5]:
    print('cost %.2f pen %.2f gap %.2f t_mm %s' % (c, pen, gap, np.round(T[:3, 3] * 1000, 1)),
          {k: [round(u, 2), round(v, 2)] for k, (u, v) in per.items()})
if '--write' in opt:
    best = res[0][3]
    out = dict(src); e = dict(pol); e['X'] = (np.linalg.inv(Mp0 @ best) @ P.W[0, hn]).tolist()
    e['report'] = dict(pol.get('report', {}), fist_shift={'t_mm': (best[:3, 3] * 1000).round(2).tolist(),
                                                         'pen': round(res[0][1], 2), 'gap': round(res[0][2], 2)})
    out[a[1]] = e
    (root / opt['--write']).write_text(json.dumps(out, indent=1)); print('WROTE', root / opt['--write'])
