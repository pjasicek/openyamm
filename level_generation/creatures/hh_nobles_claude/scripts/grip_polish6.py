"""V-C2b-court copy of hh_lancer_claude/scripts/grip_polish.py for the six-digit Kreegan noble hand (thumb +
Finger1-5): every range(ND) digit loop runs over ND = 6 digits; the default curl order is [1, 2, 3, 4, 5, 0].
Original docstring:
V-C2 demonfix2: one solved fist per hand measured exactly as the shared gate measures it (no Blender).

    grip_polish.py <spec.json>          writes spec['out'] (json: per hand the hand-in-prop matrix and finger rotations)

Per hand, at its reference pose: (1) the hand-in-prop transform is pushed the least (translation in prop space) until
the palm skin no longer enters the prop; (2) every finger is re-solved about its own curl axes (motion_fix.solve_finger,
grid search around the authored curl) against a voxel signed distance with the gate's inside rule (gatesdf.GridSDF);
(3) the result is verified with the gate's exact rule (gatesdf.ExactSigned) on the gate's own hand samples (hand region
triangles, seven barycentric points each). motion_fix.py applies it with hand mode "polished": either the prop moves
(prop parented to that hand: arm and hand stay as authored) or the hand moves to the prop (support hand, arm IK).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'hh_lancer_claude' / 'scripts'))
from fistkit import Body, Prop, CI, rg  # noqa: E402
from gatesdf import GridSDF, ExactSigned, HybridSDF  # noqa: E402
import motion_fix as mf  # noqa: E402

ND = 6
FING = [1, 2, 3, 4, 5, 0]
BARY = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3])


def hand_samples(body, side):
    m = body.mesh
    reg = m.weight([f'B_{side}_Hand*', f'B_{side}_Finger*']) > .3
    tris = m.faces[reg[m.faces].all(1)]
    labels = {}
    for lab, part in [('palm', f'B_{side}_Hand')] + [(f'F{i}', f'B_{side}_Finger{i}*') for i in range(ND)]:
        labels[lab] = (np.einsum('sk,tk->ts', BARY, m.weight([part])[tris]) > .3).reshape(-1)
    return tris, labels


def samples_world(body, W, tris):
    pts = body.skin(W)
    return np.einsum('sk,tkj->tsj', BARY, pts[tris]).reshape(-1, 3)


def measure(body, W, M, tris, labels, exact, grip):
    loc = rg.transform(np.linalg.inv(M), samples_world(body, W, tris))
    sd = exact.signed(loc)
    gd, _ = grip.gtree.query(loc, workers=-1)
    out = {}
    for lab, mask in labels.items():
        if mask.any():
            out[lab] = (round(float(max(0, -sd[mask].min()) * 1000), 2), round(float(gd[mask].min() * 1000), 2))
    return out, float(max(0, -sd.min()) * 1000)


class SampleFinger(mf.Finger):
    """motion_fix.Finger over the gate's own samples of this digit (seven barycentric points per hand-region
    triangle labelled with the digit), so the solve sees what the gate sees (web and knuckle triangles included)."""

    def __init__(self, body, side, f, tris, label):
        super().__init__(body, side, f)
        m = body.mesh
        st = np.flatnonzero(label.reshape(len(tris), 7).any(1))
        T = tris[st]
        vid = np.unique(T)
        pos = {v: k for k, v in enumerate(vid)}
        S = np.zeros((len(T) * 7, len(vid)))
        for t, tri in enumerate(T):
            for s in range(7):
                for c in range(3):
                    S[t * 7 + s, pos[tri[c]]] += BARY[s, c]
        keep = label.reshape(len(tris), 7)[st].reshape(-1)
        self.S = S[keep]
        w_chain = np.zeros((len(m.vertices), 3))
        for k in range(m.weights.shape[1]):
            for j, i in enumerate(self.idx):
                slot = int(np.flatnonzero(m.skin_nodes == i)[0])
                w_chain[:, j] += np.where(m.joints[:, k] == slot, m.weights[:, k], 0)
        self.vid = vid
        self.wc = w_chain[vid]
        self.v = m.vertices[vid]
        self.u = [(B[:3, :3] @ self.v.T).T + B[:3, 3] for B in self.bind]
        sw = self.S @ self.wc
        self.seg = np.argmax(sw, 1)
        self.digit = np.arange(len(self.S))

    def posed(self, Wparent, locs, fixed):
        return np.einsum('sv,cvk->csk', self.S, super().posed(Wparent, locs, fixed))


def polish_hand(body, hand, root):
    side = hand['side']
    prop = Prop(root / hand['file'])
    node = body.names[hand['node']]
    hn = body.names[f'B_{side}_Hand']
    rc, rt = hand['ref']
    P = mf.Pose(body, rc, [rt]); P.clip = rc
    M = P.W[0, node] @ CI
    if 'from_glb' in hand:                           # start from another build's hand (a support hand already fisted)
        b2 = Body(root / hand['from_glb'])
        P2 = mf.Pose(b2, rc, [rt])
        hand['X'] = (np.linalg.inv(P2.W[0, b2.names[hand['node']]] @ CI) @ P2.W[0, b2.names[f'B_{side}_Hand']]).tolist()
        for f in range(ND):
            for nm in mf.chain(side, f):
                P.loc['r'][0, body.names[nm]] = P2.loc['r'][0, b2.names[nm]]
        P.refresh(0)
    if 'align_from' in hand:                        # another prop's solved fist, moved onto this prop's handle line
        af = hand['align_from']
        pol = json.loads((root / af['polish']).read_text())[af['key']]
        g0 = mf.Grip(Prop(root / af['file']), af['surface'], af.get('grip_point'))
        g1 = mf.Grip(prop, hand['surface'], hand.get('grip_point'))
        a0, a1 = g0.axis, (g1.axis if g1.axis @ g0.axis >= 0 else -g1.axis)
        A = np.eye(4); A[:3, :3] = mf.rot_between(a0, a1)
        d = g1.centre - A[:3, :3] @ g0.centre
        A[:3, 3] = d - (d @ a1) * a1 + ((g1.station - g0.station) @ a1) * a1 * af.get('along', 0.0)
        hand['X'] = (A @ np.array(pol['X'])).tolist()
        for nm, q in pol['fingers'].items():
            P.loc['r'][0, body.names[nm]] = q
        P.refresh(0)
    if 'X' in hand:                                  # a given hand-in-prop start (support hands)
        mf.place(P, 0, side, M @ np.array(hand['X']))
    grip = mf.Grip(prop, hand['surface'], hand.get('grip_point'))
    if hand.get('axis'):
        grip.axis = np.array(hand['axis'], float) / np.linalg.norm(hand['axis'])
    tris, labels = hand_samples(body, side)
    exact = ExactSigned(prop.rest, prop.faces)
    loc = rg.transform(np.linalg.inv(M), samples_world(body, P.W[0], tris))
    clo = np.minimum(loc.min(0), grip.station - 0.12) - 0.04; chi = np.maximum(loc.max(0), grip.station + 0.12) + 0.04
    cstep = max(0.0015, ((chi - clo).prod() / 3.0e6) ** (1 / 3))
    sdf = HybridSDF(GridSDF(prop.rest, prop.faces, clo, chi, step=cstep), exact, hand.get('band_m', 0.006))
    mf.PEN_FREE = hand.get('pen_free_mm', 0.3) / 1000
    rep = {}
    if hand.get('canonical'):                       # motion_fix's canonical fist (knuckles along the haft) first
        fingers0 = {(s, f): SampleFinger(body, s, f, tris, labels[f'F{f}']) if s == side else None
                    for s in 'LR' for f in range(ND)}
        crep = {}
        _, _, _, Rt, _ = mf.solve_hand(body, fingers0, P, side, M, grip, sdf, 'rigid', FING, crep)
        P = Rt; P.clip = rc
        rep['canonical'] = {k: v for k, v in crep.items() if k != 'fingers'}
    rep['before'], rep['before_pen'] = measure(body, P.W[0], M, tris, labels, exact, grip)
    # 1. palm push (translation of the hand in prop space)
    loc = rg.transform(np.linalg.inv(M), samples_world(body, P.W[0], tris))
    step = 0
    rep['grid_step_mm'] = [step * 1000, cstep * 1000]
    delta = np.zeros(3)
    palm = labels['palm'] & ~np.any([labels[f'F{i}'] for i in range(ND)], axis=0)
    ploc = loc[palm]
    X0 = np.linalg.inv(M) @ P.W[0, hn]
    for pc, pt in hand.get('push_poses', []):     # the wrist skin follows the forearm twist: push on every pose
        Wp = body.pose(pc, [pt])[0]
        lp = rg.transform(np.linalg.inv(Wp[hn]), samples_world(body, Wp, tris))
        ploc = np.concatenate([ploc, rg.transform(X0, lp)[palm]])
    if hand.get('palm_push', True):
        for _ in range(30):
            sd = sdf.sd(ploc + delta)
            k = int(np.argmin(sd))
            if sd[k] > -hand.get('palm_pen_mm', 0.4) / 1000:
                break
            g = sdf.grad((ploc + delta)[k])[0]
            delta += g * (-sd[k] + 0.0002)
        if np.linalg.norm(delta) > hand.get('max_push_mm', 20) / 1000:
            delta *= hand.get('max_push_mm', 20) / 1000 / np.linalg.norm(delta)
    if hand.get('palm_pull_mm'):                   # palm off the grip: move the hand in until the palm touches
        target = hand['palm_pull_mm'] / 1000
        pl0 = loc[palm]
        for _ in range(40):
            gd, gi = grip.gtree.query(pl0 + delta)
            k = int(np.argmin(gd))
            if gd[k] <= target:
                break
            d = grip.gtree.data[gi[k]] - (pl0[k] + delta)
            step = d / np.linalg.norm(d) * (gd[k] - target)
            for _h in range(8):                   # never into the prop beyond the allowed palm depth
                if sdf.sd(ploc + delta + step).min() > -hand.get('palm_pen_mm', 0.4) / 1000:
                    break
                step *= 0.5
            delta = delta + step
            if np.linalg.norm(step) < 1e-5:
                break
        rep['palm_pull_gap_mm'] = round(float(grip.gtree.query(pl0 + delta)[0].min() * 1000), 2)
    rep['palm_push_mm'] = (delta * 1000).round(2).tolist()
    T = np.eye(4); T[:3, 3] = delta
    Mp = M @ np.linalg.inv(T)                      # prop world so that the hand sits delta further in prop space
    X1 = np.linalg.inv(Mp) @ P.W[0, hn]
    # 2. fingers
    Minv = np.linalg.inv(Mp)
    fingers = {f: SampleFinger(body, side, f, tris, labels[f'F{f}']) for f in range(ND)}
    rep['fingers'] = {}
    for f in hand.get('fingers', FING):
        span = hand.get('span', 30)
        saved = P.loc['r'][0, fingers[f].idx].copy()
        ang, axes, info = solve_finger_m(P, fingers[f], Minv, grip, sdf, f == 0, span, 0, Mp, side,
                                         hand.get('curl_axes', 'handle'))
        total = np.asarray(ang, float)
        for _ in range(hand.get('extend_rounds', 2) if f != 0 else 0):
            if info['digit_gap_mm'] < 1.5 or np.abs(np.degrees(ang)).max() < span - 1:
                break                                      # touching, or the best curl is inside the searched box
            mf.apply_finger(P, 0, fingers[f], ang, axes)   # search further from the edge (same local axes)
            prev_axes = axes
            ang, axes, info = solve_finger_m(P, fingers[f], Minv, grip, sdf, False, span, 0, Mp, side,
                                             hand.get('curl_axes', 'handle'))
            sgn = np.array([1.0 if np.dot(a, b) >= 0 else -1.0 for a, b in zip(axes, prev_axes)])
            total = total + sgn * np.asarray(ang)
            axes = prev_axes
        P.loc['r'][0, fingers[f].idx] = saved; P.refresh(0)
        ang = total
        mf.apply_finger(P, 0, fingers[f], ang, axes)
        if f != 0 and info['digit_gap_mm'] > hand.get('abduct_above_mm', 2.5):
            info = abduct_finger(P, fingers[f], Minv, grip, sdf, Mp, side, hand, info)
        info['deg'] = np.degrees(ang).round(1).tolist()
        rep['fingers'][f] = info
    rep['after'], rep['after_pen'] = measure(body, P.W[0], Mp, tris, labels, exact, grip)
    for rnd in range(hand.get('global_rounds', 0)):   # a knuckle or root still inside: move the fist out, re-curl
        if rep['after_pen'] <= hand.get('global_above_mm', 2.5):
            break
        S = rg.transform(np.linalg.inv(Mp), samples_world(body, P.W[0], tris))
        sd = exact.signed(S); k = int(np.argmin(sd))
        g = sdf.grad(S[k])[0]
        delta = delta + g * (-sd[k] - 0.0012)
        T = np.eye(4); T[:3, 3] = delta
        Mp = M @ np.linalg.inv(T); X1 = np.linalg.inv(Mp) @ P.W[0, hn]; Minv = np.linalg.inv(Mp)
        for f in hand.get('fingers', FING):
            ang, axes, info = solve_finger_m(P, fingers[f], Minv, grip, sdf, f == 0, 20, 0, Mp, side,
                                             hand.get('curl_axes', 'handle'))
            mf.apply_finger(P, 0, fingers[f], ang, axes)
            rep['fingers'][f] = dict(info, deg=np.degrees(ang).round(1).tolist(), round=rnd + 1)
        rep['after'], rep['after_pen'] = measure(body, P.W[0], Mp, tris, labels, exact, grip)
        rep['global_push_mm'] = (delta * 1000).round(2).tolist()
    rot = {body.glb.nodes[i]['name']: P.loc['r'][0, i].tolist() for f in range(ND) for i in fingers[f].idx}
    return {'X': X1.tolist(), 'fingers': rot, 'report': rep}


def abduct_finger(P, fing, Minv, grip, sdf, Mp, side, hand, info):
    """A finger that cannot reach the handle by curling: swing its root about the palm normal (spread toward the
    handle), then re-solve the curl from there; kept only if the digit gap improves without penetration."""
    hn = P.b.names[f'B_{side}_Hand']
    hf = mf.hand_frame(P, 0, side, P.b)
    nrm = P.rotw(0, hn) @ hf['n']
    i0 = fing.idx[0]
    Rb = P.rotw(0, i0)
    ax = Rb.T @ nrm
    saved = P.loc['r'][0, fing.idx].copy()
    best = (info['digit_gap_mm'], None, info)
    for a in np.arange(-hand.get('abduct_deg', 30), hand.get('abduct_deg', 30) + 0.1, 6):
        P.loc['r'][0, fing.idx] = saved; P.refresh(0)
        L = mf.local_mats(P, 0, i0, ax, [a * mf.DEG])[0]
        P.loc['r'][0, i0] = mf.mat_to_quat(L[:3, :3]); P.refresh(0)
        ang, axes, inf2 = solve_finger_m(P, fing, Minv, grip, sdf, False, hand.get('span', 30), 0, Mp, side,
                                         hand.get('curl_axes', 'handle'))
        if inf2['pen_mm'] <= 0.5 and inf2['digit_gap_mm'] < best[0] - 0.3:
            mf.apply_finger(P, 0, fing, ang, axes)
            best = (inf2['digit_gap_mm'], P.loc['r'][0, fing.idx].copy(), dict(inf2, abduct_deg=float(a)))
    P.loc['r'][0, fing.idx] = saved if best[1] is None else best[1]
    P.refresh(0)
    return best[2]


def solve_finger_m(P, fing, Minv, grip, sdf, thumb, span, margin, Mp, side, curl_axes):
    """motion_fix.solve_finger with the authored curl as the start (+-span). curl_axes 'handle': every bone curls
    about the handle axis expressed in its own frame (positive toward the palm); 'z': the bones' local Z."""
    if curl_axes == 'z':
        return mf.solve_finger(P, 0, fing, Minv, grip, sdf, start=[0, 0, 0], thumb=thumb, span=span)
    g = Mp[:3, :3] @ grip.axis
    g /= np.linalg.norm(g)
    axes = []
    for i in fing.idx:
        Rb = P.W[0, i, :3, :3] / np.linalg.norm(P.W[0, i, :3, :3], axis=0)
        axes.append(Rb.T @ g)
    hf = mf.hand_frame(P, 0, side, P.b)
    hn = P.b.names[f'B_{side}_Hand']
    nrm = P.rotw(0, hn) @ hf['n']
    return mf.solve_finger(P, 0, fing, Minv, grip, sdf, start=[0, 0, 0], thumb=thumb, span=span,
                           axes_override=axes, nrm_world=nrm)


def main(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    root = Path(spec_path).resolve().parent
    body = Body(root / spec['body'])
    only = sys.argv[2] if len(sys.argv) > 2 else None
    outp = root / spec['out']
    out = json.loads(outp.read_text()) if only and outp.exists() else {}
    for hand in spec['hands']:
        key = f"{hand['name']} {hand['side']}"
        if only and key != only:
            continue
        res = polish_hand(body, hand, root)
        out[key] = res
        r = res['report']
        print('POLISHED', key, 'pen', round(r['before_pen'], 2), '->', round(r['after_pen'], 2), 'push',
              r['palm_push_mm'], json.dumps(r['after']), flush=True)
    (root / spec['out']).write_text(json.dumps(out, indent=1))
    print('WROTE', root / spec['out'])


if __name__ == '__main__':
    main(sys.argv[1])
