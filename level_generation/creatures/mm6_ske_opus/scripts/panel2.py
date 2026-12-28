"""Gates for what panel round 1 found, on the real body in every frame of the clips named (panel2.sh runs all, one process per clip):
through  bone groups that go into each other, deeper than .5 mm and than in the bind pose (distance fields, work/fields.npz)
wrist    cutlass hand against the forearm: sideways (+ = to the little finger), bend, turn of the forearm (0 = neutral, +-90 its limit)
pair     radius and ulna at half length: gap (mm, below 0 = merged) and span over both (sprite pixels)
heel     rise per frame (mm); blade: its turn per frame (degrees); grip: finger bones in the hilt (mm). panel2.py <clip> [clip...] -> work/panel2_<clip>.txt"""
import sys
import numpy as np, export, clips
from rig import *
from bones import Bones
import retarget
C = clips.clips(sys.argv[1:]); B = Bones(); nz = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); lst = lambda a, f='.0f': ' '.join(format(float(x), f) for x in a)
R0, p0 = bindR(), JX; B.pose(R0, p0); G = B.g; REST = {(a, b): B.depth(a, b) for i, a in enumerate(G) for b in G[i + 1:]}
hand = lambda g: 'Right' if g.startswith('RightHand') else 'Left' if g.startswith('LeftHand') else None
def skip(a, b):                                               # inside one hand, fingers and hilt (own line), feet blocks
    return hand(a) and hand(a) == hand(b) or {a, b} & {'Cutlass'} and hand(a if b == 'Cutlass' else b) == 'Right'
short = lambda g: {'Spine2': 'ribs', 'Hips': 'pelvis', 'Head': 'skull'}.get(g, g)
MID = {S: B.p[S + 'Radius'] for S in ('Left', 'Right')}
def runs(i): i = list(i); o = []; [o[-1].__setitem__(1, x) if o and x == o[-1][1] + 1 else o.append([x, x]) for x in i]; return ','.join(f'{a}-{b}' if a != b else str(a) for a, b in o)
for k in sys.argv[1:]:
    q = C[k]; R, p = export.full(k, q); n = len(R); hit = {}; out = [f'== {k} ({n} frames)']; pair = {'Left': [], 'Right': []}; grip = []
    for i in range(n):
        B.pose(R[i], p[i])
        for a_, a in enumerate(G):
            for b in G[a_ + 1:]:
                if skip(a, b) or not B.near(a, b): continue
                d = B.depth(a, b); 
                if d > max(.0005, REST[a, b] + .0010): hit.setdefault((a, b), {})[i] = d * 1000
        for S in ('Left', 'Right'):
            e, w = p[i, JI[S + 'ForeArm']], p[i, JI[S + 'Hand']]; ax = nz(w - e); L = np.linalg.norm(w - e); x, y = B.x[S + 'Radius'], B.x[S + 'ForeArm']; t, s = (x - e) @ ax / L, (y - e) @ ax / L; m = (t > .30) & (t < .75); g = B.dist(S + 'ForeArm', x[m]).min() * 1000; z = np.vstack([x[abs(t - .5) < .05], y[abs(s - .5) < .05]]); z = z - (z @ ax)[:, None] * ax; pair[S].append((g, max(np.linalg.norm(z - a, axis=1).max() for a in z) / .00566))
        if i == 0 or k == 'Attack' and i == 18: grip.append((i, {g[9:]: B.dist('Cutlass', B.x[g]).min() * 1000 for g in G if g.startswith('RightHand')}))
    tot = sum(len(v) for v in hit.values()); out.append(f'through: {len(hit)} pairs, {tot} pair-frames, deepest {max([max(v.values()) for v in hit.values()] or [0]):.1f} mm')
    for (a, b), v in sorted(hit.items(), key=lambda x: -max(x[1].values())): i = max(v, key=v.get); out.append(f'   {short(a)} x {short(b)}: {v[i]:.1f} mm at {i}, frames {runs(sorted(v))}')
    # wrist: the hand's own axis runs from the wrist to the knuckle of the middle finger, across the palm to the thumb side
    h = R[:, JI['RightHand']]; f = nz(p[:, JI['RightHand']] - p[:, JI['RightForeArm']]); a = nz(np.einsum('fab,b->fa', h, FJ['Middle'][0] * MIR - JX[JI['RightHand']])); t = np.einsum('fab,b->fa', h, X.BLADE0(-1)); t = nz(t - a * (t * a).sum(1, keepdims=True)); m = np.cross(a, t); W = np.degrees(np.stack([np.arctan2((f * t).sum(1), (f * a).sum(1)), np.arctan2((f * m).sum(1), np.hypot((f * a).sum(1), (f * t).sum(1)))], 1)); tau = turn_of(q, 'Right')
    out.append('wrist sideways ' + lst(W[:, 0])); out.append('wrist bend     ' + lst(W[:, 1])); out.append('forearm turn   ' + lst(tau))
    for S in ('Right', 'Left'): u_ = np.array(pair[S]); out.append(f'pair {S:5s} gap mm {lst(u_[:, 0], ".1f")}\n           span px {lst(u_[:, 1], ".1f")}')
    b = R[:, JI['Sword']]; turn = [0] + [np.degrees(Ro.from_matrix(b[i] @ b[i - 1].T).magnitude()) for i in range(1, n)]; out.append('blade turn     ' + lst(turn) + f'   max {max(turn):.1f}'); up = np.degrees(np.arcsin(np.clip(b[:, 2, 1], -1, 1))); out.append('blade point up ' + lst(up)); out.append('hand forward mm ' + lst(-1000 * p[:, JI['RightHand'], 1]))
    if k in ('Walking', 'Running', 'Sprint', 'Attack', 'Death'):
        for S in ('Left', 'Right'):
            H = np.array([-0.0510, .003, .0]); fz = np.load(P / 'work/foot_frame.npz'); fl = JX[JI['LeftFoot']][2] - X.ANK; hp = (np.array([*(JX[JI['LeftFoot']] + fz['fw'] * -.045 + fz['sd'] * .003)[:2], fl]) * ([1, 1, 1] if S == 'Left' else [-1, 1, 1])); y = np.einsum('fab,b->fa', R[:, JI[S + 'Foot']], hp - JX[JI[S + 'Foot']]) + p[:, JI[S + 'Foot']]; z = y[:, 2] * 1000; r = np.diff(z, append=z[1] if k in ('Walking', 'Running', 'Sprint') else z[-1]); out.append(f'heel {S:5s} rise per frame ' + lst(r[:-1]) + f'   max {r[:-1].max():.0f} at {r[:-1].argmax()}-{r[:-1].argmax() + 1}')
    if k == 'Death': out.append('head height cm ' + lst(p[:, JI['Head'], 2] * 100)); out.append('pelvis      cm ' + lst(p[:, JI['Hips'], 2] * 100)); out.append('head travel cm ' + lst(np.r_[0, np.linalg.norm(np.diff(p[:, JI['Head']], axis=0), axis=1)] * 100, '.1f'))
    for i, g in grip: out.append(f'grip at {i}: ' + ', '.join(f'{n_} {d:.1f}' for n_, d in g.items()))
    (P / f'work/panel2_{k}.txt').write_text('\n'.join(out)); print('\n'.join(out), flush=True)
