#!/usr/bin/env python3
"""Whip grip gate (coordinator, 2026-12-11), on every clip at 48 fps (gltf venv). Per frame, in the right hand's own
frame (the rest palm frame of grip_solve_dv.py's json carried by the R Hand bone):
  channel : the handle's axis (fitted to its skinned vertices) lies in the palm-channel volume: a cylinder of radius
            CH_R about the solved channel line (between the palm and the curled fingers), over the palm's width, and
            within AX_DEG of the across-palm axis; the butt on the little-finger side.
  back    : no handle vertex sits above the back-of-hand surface (the dorsal skin of the hand and proximal phalanges,
            local maximum within 2.5 cm across the hand plane, outside it the hand's lowest dorsal height).
  wrap    : finger skin against the handle: deepest skin inside the handle radius (cm) and the largest gap of each
            finger's nearest skin (cm), so a half-open hand shows; the thumb's gap is to the handle or, over the index,
            from its distal phalanx to the index skin.
FAIL when the channel or back test fails on any frame, a finger gap exceeds GAP_MAX or the skin sinks into the handle
more than SINK_MAX. Args: <glb> <grip json> [out txt]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

CH_R, AX_DEG, GAP_MAX, SINK_MAX = 0.012, 20.0, 0.010, 0.008
S = 'Bip01 R '
FING = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
src, gj = sys.argv[1:3]
out = sys.argv[3] if len(sys.argv) > 3 else None
f = json.load(open(gj))
g = Glb(src); m = Model(g); doc = g.json
names = [n.get('name') for n in doc['nodes']]; ix = {n: i for i, n in enumerate(names)}
jn = [names[j] for j in m.joints]
pr = m.primitives[0]
dom = np.array([jn[j] for j in pr['joints'][np.arange(len(pr['joints'])), pr['weights'].argmax(1)]]).astype(str)
handle = dom == 'Whip_Grip'
W0 = m.world({})
H0 = W0[ix[S + 'Hand']]; H0n = H0.copy(); H0n[:3, :3] /= np.linalg.norm(H0[:3, :3], axis=0)
# rest palm frame in hand-local coordinates
kn0 = np.mean([W0[ix[S + k + '1']][:3, 3] for k in ('Index', 'Middle', 'Ring', 'Pinky')], 0)
Hi = np.linalg.inv(H0n)
loc = lambda p: (Hi @ np.append(p, 1))[:3]
locd = lambda d: Hi[:3, :3] @ np.asarray(d)
h_l, a_l, n_l = locd(f['palm_h']), locd(f['palm_a']), locd(f['palm_n'])
kn_l = loc(kn0); C_l = loc(np.array(f['grip_centre'])); A_l = locd(f['grip_axis'])
pk_l = loc(W0[ix[S + 'Pinky1']][:3, 3]); ix_l = loc(W0[ix[S + 'Index1']][:3, 3])
R = f['handle_radius']
span = sorted([(pk_l - C_l) @ A_l, (ix_l - C_l) @ A_l])
dors = np.isin(dom, [S + 'Hand'] + [S + k + '1' for k in ('Index', 'Middle', 'Ring', 'Pinky')])
fsel = {k: np.char.startswith(dom, S + k) for k in FING}
thumb3 = dom == S + 'Thumb3'
rows, fails = [], []
worst = {'channel_cm': 0.0, 'axis_deg': 0.0, 'above_back_cm': -1.0, 'sink_cm': 0.0, 'gap_cm': {k: 0.0 for k in FING}}
for clip in [a['name'] for a in doc['animations']]:
    ts = m.clip_times(clip); dur = float(ts[-1])
    nf = max(1, int(round(dur * 48)))
    cw = {'ch': 0.0, 'ax': 0.0, 'bk': -1.0, 'sk': 0.0, 'gap': {k: 0.0 for k in FING}}
    for t in np.linspace(0, dur, nf + 1):
        W = m.world(m.sample(clip, float(t))); X = m.skinned_positions(W)[0][0]
        Hn = W[ix[S + 'Hand']].copy(); Hn[:3, :3] /= np.linalg.norm(Hn[:3, :3], axis=0)
        Xl = (np.linalg.inv(Hn) @ np.c_[X, np.ones(len(X))].T).T[:, :3]
        Q = Xl[handle]; c = Q.mean(0); u = np.linalg.svd(Q - c)[2][0]
        if u @ A_l < 0:
            u = -u
        ax = float(np.degrees(np.arccos(min(1.0, abs(u @ A_l)))))
        # axis samples over the palm's width against the channel line
        dev = 0.0
        for s_ in np.linspace(span[0], span[1], 7):
            q = C_l + A_l * s_                                  # point of the channel line
            p = c + u * ((q - c) @ u)                            # nearest point of the handle axis
            dev = max(dev, float(np.linalg.norm((p - q) - A_l * ((p - q) @ A_l))))
        # back of the hand: handle vertex heights along -n against the local dorsal skin
        D = Xl[dors]; hd = -(D - kn_l) @ n_l; hq = -(Q - kn_l) @ n_l
        pd = np.c_[(D - kn_l) @ h_l, (D - kn_l) @ a_l]; pq = np.c_[(Q - kn_l) @ h_l, (Q - kn_l) @ a_l]
        floor_back = float(np.percentile(hd[hd > np.percentile(hd, 50)], 10))
        above = -1.0
        for k in range(len(Q)):
            near = np.linalg.norm(pd - pq[k], axis=1) < 0.025
            surf = float(hd[near].max()) if near.any() else floor_back
            above = max(above, float(hq[k] - surf))
        # fingers against the handle (its axis this frame)
        sink = 0.0
        for k in FING:
            v = Xl[fsel[k]] - c; al = v @ u; r = np.linalg.norm(v - np.outer(al, u), axis=1)
            inside = (al > span[0] - 0.02) & (al < span[1] + 0.02)
            if not inside.any():
                cw['gap'][k] = max(cw['gap'][k], 1.0); continue
            gap = float(r[inside].min() - R); sink = max(sink, -gap)
            if k == 'Thumb':                                     # thumb over the index: its pad on the index or the handle
                T3 = Xl[thumb3]; I_ = Xl[fsel['Index']]
                gap = min(gap, float(np.sqrt(((T3[:, None] - I_[None]) ** 2).sum(-1)).min()))
            cw['gap'][k] = max(cw['gap'][k], gap)
        cw['ch'] = max(cw['ch'], dev); cw['ax'] = max(cw['ax'], ax); cw['bk'] = max(cw['bk'], above); cw['sk'] = max(cw['sk'], sink)
    bad = []
    if cw['ch'] > CH_R or cw['ax'] > AX_DEG:
        bad.append('channel')
    if cw['bk'] > 0:
        bad.append('back')
    if cw['sk'] > SINK_MAX:
        bad.append('sink')
    if any(v > GAP_MAX for v in cw['gap'].values()):
        bad.append('gap')
    rows.append(f"{clip:14s} frames {nf + 1:4d} | axis off channel max {cw['ch'] * 100:4.2f} cm, {cw['ax']:4.1f} deg | "
                f"handle above back {cw['bk'] * 100:5.2f} cm | skin into handle {cw['sk'] * 100:4.2f} cm | gap cm "
                + ' '.join(f"{k[0]}{v * 100:4.2f}" for k, v in cw['gap'].items()) + (' | FAIL ' + ','.join(bad) if bad else ' | ok'))
    print(rows[-1], flush=True)
    if bad:
        fails.append(clip)
summary = f"GRIPGATE {'PASS' if not fails else 'FAIL ' + ' '.join(fails)} ({len(rows)} clips; channel r {CH_R * 100} cm, axis {AX_DEG} deg, gap <= {GAP_MAX * 100} cm, sink <= {SINK_MAX * 100} cm)"
print(summary)
if out:
    open(out, 'w').write('\n'.join(rows + [summary]) + '\n')
