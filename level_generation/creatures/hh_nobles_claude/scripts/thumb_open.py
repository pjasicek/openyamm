"""V-C2b-court6: open a solved fist's thumb out of its prop (polish json key): grid of extra local rotations of the
thumb's root joint (and its second joint) about the joint's local x/y/z, scored on the gate's hand samples (exact
signed) - the thumb's (F0) and palm's pen/gap - and the gate's hand_stretch_max over the thumb web (edges with both
ends weighted > .5 to the hand region). Prints the best; --write <out json> stores the thumb's rotations into a copy
of the polish json (other keys unchanged).

    thumb_open.py <web_relax spec json> <hand key> [--deg 40] [--step 8] [--write work/grip_polish_x.json]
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
src = json.loads((root / spec['out']).read_text()); pol = src[a[1]]
body = Body(root / spec['body']); side = hand['side']; prop = Prop(root / hand['file']); m = body.mesh
hn = body.names[f'B_{side}_Hand']; rc, rt = hand['ref']
P = mf.Pose(body, rc, [rt])
for nm, q in pol['fingers'].items():
    P.loc['r'][0, body.names[nm]] = q
P.refresh(0)
X = np.array(pol['X']); Mp = P.W[0, hn] @ np.linalg.inv(X)
grip = mf.Grip(prop, hand['surface'], hand.get('grip_point'))
tris, labels = gp.hand_samples(body, side)
exact = ExactSigned(prop.rest, prop.faces)
reg = m.weight([f'B_{side}_Hand*', f'B_{side}_Finger*']) > .5
E = np.unique(np.sort(np.concatenate([m.faces[:, [0, 1]], m.faces[:, [1, 2]], m.faces[:, [2, 0]]]), 1), axis=0)
E = E[reg[E].all(1)]
W0 = body.world(body.local(None, [0.0]))[0]; rest = body.skin(W0); L0 = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1)
E = E[L0 > 1e-5]; L0 = L0[L0 > 1e-5]
chain = [body.names[n] for n in mf.chain(side, 0)]
print('thumb chain', [body.glb.nodes[i].get('name') for i in chain])


def score():
    pts = body.skin(P.W[0]); S = np.einsum('sk,tkj->tsj', gp.BARY, pts[tris]).reshape(-1, 3)
    loc = rg.transform(np.linalg.inv(Mp), S)
    sd = exact.signed(loc); gd, _ = grip.gtree.query(loc, workers=-1)
    per = {lab: (max(0, -sd[labels[lab]].min()) * 1000, gd[labels[lab]].min() * 1000) for lab in labels if labels[lab].any()}
    st = (np.linalg.norm(pts[E[:, 0]] - pts[E[:, 1]], axis=1) / L0).max()
    return per, st


q0 = {i: P.loc['r'][0, i].copy() for i in chain}
deg = float(opt.get('--deg', 40)); step = float(opt.get('--step', 8))
angs = np.arange(-deg, deg + 1e-6, step)
res = []
for j1 in (chain[0], chain[1] if len(chain) > 1 else chain[0]):
    for ax in np.eye(3):
        for d in angs:
            for i in chain:
                P.loc['r'][0, i] = q0[i]
            L = mf.local_mats(P, 0, j1, ax, [d * np.pi / 180])[0]
            P.loc['r'][0, j1] = mf.mat_to_quat(L[:3, :3]); P.refresh(0)
            per, st = score()
            pen = max(v[0] for v in per.values()); gap = per['F0'][1]
            res.append((max(pen - 1.5, 0) * 10 + max(gap - 2.0, 0) + max(st - 4.5, 0) * 20, pen, gap, st, j1, ax, d,
                        {k: (round(u, 2), round(v, 2)) for k, (u, v) in per.items()}))
res.sort(key=lambda r: r[0])
for r in res[:6]:
    print('cost %.2f pen %.2f F0gap %.2f stretch %.2f joint %s ax %s deg %.0f' % (r[0], r[1], r[2], r[3],
          body.glb.nodes[r[4]].get('name'), r[5], r[6]), r[7])
if '--write' in opt:
    c, pen, gap, st, j1, ax, d, per = res[0]
    for i in chain:
        P.loc['r'][0, i] = q0[i]
    L = mf.local_mats(P, 0, j1, ax, [d * np.pi / 180])[0]
    out = dict(src); e = dict(pol); e['fingers'] = dict(pol['fingers'])
    e['fingers'][body.glb.nodes[j1].get('name')] = mf.mat_to_quat(L[:3, :3]).tolist()
    e['report'] = dict(pol.get('report', {}), thumb_open={'joint': body.glb.nodes[j1].get('name'), 'axis': ax.tolist(),
                                                          'deg': float(d), 'pen': round(pen, 2), 'F0_gap': round(gap, 2),
                                                          'stretch': round(float(st), 2)})
    out[a[1]] = e
    (root / opt['--write']).write_text(json.dumps(out, indent=1)); print('WROTE', root / opt['--write'])
