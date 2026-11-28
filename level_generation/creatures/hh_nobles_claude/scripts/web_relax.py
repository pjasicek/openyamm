"""V-C2b-court3: a solved fist (grip_polish6 json) whose neighbouring digits curl apart stretches the web skin between
them (Ssekh: Finger4-Finger5 10.5x, Finger3-Finger4 5.4x; the gate's hand_stretch_max limit is 4.5). Coordinate
descent on the finger joints (thumb kept) about the handle axis in each bone's frame, at the polish's reference pose
with the prop at the polished hand-in-prop transform (inverse X), minimising

    web: sum over hand edges of max(0, posed/rest - target)^2   (the gate's hand_stretch measure, hand region > .5)
    grip: per digit max(0, pen - pen_ok)^2 + max(0, gap - gap_ok)^2 on the gate's hand samples (exact signed)

    web_relax.py <spec.json>

spec: {"body": glb, "in": polish json, "out": polish json, "hands": [{"key": "name side", "file": prop glb,
       "node": "Weapon_R", "side": "R", "ref": [clip, t], "surface": {...}, "grip_point": [0,0,0],
       "target": 4.0, "pen_ok_mm": 1.5, "gap_ok_mm": 2.0, "rounds": 40, "fingers": [1, 2, 3, 4, 5] (0 = thumb),
       "palm_gap": false (also pull the palm within gap_ok), "move_x": false (also slide the fist in prop space), "turn_x": false (court5: also turn the prop in
       the fist about its grip point, 4/2/1 deg steps)}]}
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grip_polish6 as gp  # noqa: E402
from grip_polish6 import Body, Prop, CI, rg, mf, ExactSigned  # noqa: E402

DEG = np.pi / 180


def relax(body, hand, pol, root):
    side = hand['side']
    prop = Prop(root / hand['file'])
    hn = body.names[f'B_{side}_Hand']
    rc, rt = hand['ref']
    P = mf.Pose(body, rc, [rt])
    for nm, q in pol['fingers'].items():
        P.loc['r'][0, body.names[nm]] = q
    P.refresh(0)
    X = np.array(pol['X'])
    Mp = P.W[0, hn] @ np.linalg.inv(X)                 # prop world (Z-up prop space) with the hand at X
    grip = mf.Grip(prop, hand['surface'], hand.get('grip_point'))
    tris, labels = gp.hand_samples(body, side)
    exact = ExactSigned(prop.rest, prop.faces)
    m = body.mesh
    e = np.concatenate([m.faces[:, [0, 1]], m.faces[:, [1, 2]], m.faces[:, [2, 0]]])
    e = np.unique(np.sort(e, 1), axis=0)
    reg = m.weight([f'B_{side}_Hand*', f'B_{side}_Finger*']) > .5
    L0 = np.linalg.norm(m.rest[e[:, 0]] - m.rest[e[:, 1]], axis=1)
    take = reg[e].all(1) & (L0 > 1e-6)
    e, L0 = e[take], L0[take]
    target, pen_ok, gap_ok = hand.get('target', 4.0), hand.get('pen_ok_mm', 1.5), hand.get('gap_ok_mm', 2.0)
    digits = [lab for lab in labels if lab != 'palm' and labels[lab].any()]

    def state():
        pts = body.skin(P.W[0])
        r = np.linalg.norm(pts[e[:, 0]] - pts[e[:, 1]], axis=1) / L0
        loc = rg.transform(np.linalg.inv(Mp), np.einsum('sk,tkj->tsj', gp.BARY, pts[tris]).reshape(-1, 3))
        sd = exact.signed(loc)
        gd, _ = grip.gtree.query(loc, workers=-1)
        per = {lab: (max(0, -sd[labels[lab]].min()) * 1000, gd[labels[lab]].min() * 1000) for lab in labels
               if labels[lab].any()}
        c = 10 * (np.maximum(0, r - target) ** 2).sum()
        for lab, (pen, gap) in per.items():
            gapped = lab in digits or (lab == 'palm' and hand.get('palm_gap'))
            c += max(0, pen - pen_ok) ** 2 + (max(0, gap - gap_ok) ** 2 if gapped else 0)
        return c, float(r.max()), per

    c0, s0, per0 = state()
    rep = {'before': {'cost': round(c0, 3), 'stretch_max': round(s0, 2),
                      'grip': {k: [round(a, 2), round(b, 2)] for k, (a, b) in per0.items()}}}
    g = Mp[:3, :3] @ grip.axis
    g /= np.linalg.norm(g)
    bones = [i for f in hand.get('fingers', [1, 2, 3, 4, 5]) for i in (body.names[n] for n in mf.chain(side, f))]
    cur = c0
    nr = hand.get('rounds', 40)
    for rnd in range(nr):
        step = (4.0 if rnd < nr * 0.4 else 2.0 if rnd < nr * 0.75 else 1.0) * DEG
        moved = False
        for i in bones:
            Rb = P.W[0, i, :3, :3] / np.linalg.norm(P.W[0, i, :3, :3], axis=0)
            ax = Rb.T @ g
            for axis in (ax, np.array([0., 0, 1]), np.array([0., 1, 0])):
                for sgn in (1, -1):
                    saved = P.loc['r'][0, i].copy()
                    L = mf.local_mats(P, 0, i, axis, [sgn * step])[0]
                    P.loc['r'][0, i] = mf.mat_to_quat(L[:3, :3]); P.refresh(0)
                    c, _, _ = state()
                    if c < cur - 1e-6:
                        cur = c; moved = True
                        break
                    P.loc['r'][0, i] = saved; P.refresh(0)
        if hand.get('move_x'):                       # the fist slides in prop space (hand-in-prop translation)
            for d in np.eye(3):
                for sgn in (1, -1):
                    T = np.eye(4); T[:3, 3] = sgn * d * step / DEG * 0.0005     # 2 / 1 / 0.5 mm with the step
                    saved = Mp.copy()
                    Mp = Mp @ T
                    c, _, _ = state()
                    if c < cur - 1e-6:
                        cur = c; moved = True
                        break
                    Mp = saved
        if hand.get('turn_x'):                       # court5: the prop also turns in the fist (about its grip point)
            for d in np.eye(3):
                for sgn in (1, -1):
                    T = np.eye(4); T[:3, :3] = mf.axis_angle(d, sgn * step)
                    saved = Mp.copy()
                    Mp = Mp @ T
                    c, _, _ = state()
                    if c < cur - 1e-6:
                        cur = c; moved = True
                        break
                    Mp = saved
        print('round', rnd, 'cost', round(cur, 3), flush=True)
        if not moved and step <= 1.0 * DEG:
            break
    c1, s1, per1 = state()
    rep['after'] = {'cost': round(c1, 3), 'stretch_max': round(s1, 2),
                    'grip': {k: [round(a, 2), round(b, 2)] for k, (a, b) in per1.items()}}
    X = np.linalg.inv(Mp) @ P.W[0, hn]
    fingers = dict(pol['fingers'])
    for f in range(gp.ND):
        for nm in mf.chain(side, f):
            fingers[nm] = P.loc['r'][0, body.names[nm]].tolist()
    return {'X': X.tolist(), 'fingers': fingers, 'report': dict(pol.get('report', {}), web_relax=rep)}


def main(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    root = Path(spec_path).resolve().parent
    body = Body(root / spec['body'])
    src = json.loads((root / spec['in']).read_text())
    out = dict(src)
    for hand in spec['hands']:
        res = relax(body, hand, src[hand['key']], root)
        out[hand['key']] = res
        print('RELAXED', hand['key'], json.dumps(res['report']['web_relax']), flush=True)
    (root / spec['out']).write_text(json.dumps(out, indent=1))
    print('WROTE', root / spec['out'])


if __name__ == '__main__':
    main(sys.argv[1])
