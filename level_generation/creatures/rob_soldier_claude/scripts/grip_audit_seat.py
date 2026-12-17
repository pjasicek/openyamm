#!/usr/bin/env python3
"""Search a re-seat of the prop in Xbase space: a translation perpendicular to the shaft axis (prop z-ish), grid
-14..14 mm, judged on every 48 fps frame of every clip by the grip audit's wrap / tip gap / thumb rules plus the
skin's depth inside the shaft (penetration, fingers, thumb and palm). Shifting the prop by t equals shifting the
skin by -t in prop space, so the skin is posed once per frame.
Usage: grip_audit_seat.py <body glb> <prop glb> <out json>"""
import json
import sys

import numpy as np

import grip_audit_lib as G

rig = G.Rig(sys.argv[1], sys.argv[2])
D = np.array([0.0, 0.0, -1.0])
o0 = G.metrics(rig, 'Standing', 0.0, D)
u, c0, R = o0['_frame']['u'], o0['_frame']['c0'], o0['_frame']['R']
# fixed basis perpendicular to u: b1 = palmward (-dorsal) at Standing t=0, b2 = u x b1
b1, b2 = o0['_frame']['e1'], o0['_frame']['e2']
idx = {k: np.searchsorted(rig.sub, v) for k, v in rig.parts.items()}
frames = []
for clip in rig.m.clips:
    for t in rig.times(clip):
        w, _, L = rig.pose(clip, t)
        Xi = np.linalg.inv(w[rig.xbase])
        nd = Xi[:3, :3] @ (w[rig.hand][:3, :3] @ D)
        frames.append((clip, t, L, nd / np.linalg.norm(nd)))
print('frames', len(frames), 'R mm', round(R * 1000, 1))


def evaluate(shift):
    worst = {'wrap': 999, 'gap': -999, 'thumb_ok': True, 'pen': 0, 'pen_palm': 0, 'side': -999, 'thumb_gap': -999}
    per_f = {f: 999 for f in G.FINGERS}
    for clip, t, L, nd in frames:
        P = L - shift - c0
        a = P @ u
        pr = P - np.outer(a, u)
        r = np.linalg.norm(pr, axis=1)
        ang = np.degrees(np.arctan2(pr @ b2, pr @ b1))
        cang = []
        for f in G.FINGERS:
            k = idx[f]
            near = (r[k] - R) * 1000 <= G.CONTACT_MM
            sp = G.circ_span(ang[k][near])
            per_f[f] = min(per_f[f], sp)
            worst['gap'] = max(worst['gap'], float((r[idx[f + '3']] - R).min() * 1000))
            cang.append(ang[k][near])
        k = idx['Thumb']
        near = (r[k] - R) * 1000 <= G.CONTACT_MM
        twrap = G.circ_span(ang[k][near])
        k3 = idx['Thumb3']
        j = int(np.argmin(r[k3]))
        tgap = float((r[k3][j] - R) * 1000)
        ca = np.concatenate(cang)
        mean = np.degrees(np.arctan2(np.sin(np.radians(ca)).mean(), np.cos(np.radians(ca)).mean())) if len(ca) else 0
        opp = abs((ang[k3][j] - mean + 180) % 360 - 180)
        ok = twrap >= G.TH['thumb_wrap'] or (tgap <= G.TH['thumb_gap_mm'] and opp >= G.TH['thumb_opposite_deg'])
        worst['thumb_ok'] &= bool(ok)
        worst['thumb_gap'] = max(worst['thumb_gap'], tgap)
        fingers = np.concatenate([idx[f] for f in G.FINGERS + ('Thumb',)])
        worst['pen'] = max(worst['pen'], float((R - r[fingers]).max() * 1000))
        worst['pen_palm'] = max(worst['pen_palm'], float((R - r[idx['palm']]).max() * 1000))
        hc = L[idx['palm']].mean(0) - shift
        a_hc = (hc - c0) @ u
        worst['side'] = max(worst['side'], float(((c0 + a_hc * u) - hc) @ nd * 1000))
    worst['wrap'] = min(per_f.values())
    worst['per_finger'] = per_f
    return worst


base = evaluate(np.zeros(3))
print('installed', json.dumps(base))
rows = []
for s1 in range(-14, 15, 2):
    for s2 in range(-14, 15, 2):
        sh = (s1 * b1 + s2 * b2) / 1000
        e = evaluate(sh)
        e['s_palmward_mm'], e['s_b2_mm'] = s1, s2
        rows.append(e)
        ok = e['wrap'] >= G.TH['finger_wrap'] and e['gap'] <= G.TH['tip_gap_mm'] and e['thumb_ok'] and e['side'] < 0
        print(f'shift palmward {s1:+3d} b2 {s2:+3d} mm: wrap {e["per_finger"]} tipgap {e["gap"]:.1f} thumb '
              f'{"ok" if e["thumb_ok"] else "FAIL"} ({e["thumb_gap"]:.1f}) pen {e["pen"]:.1f} palm pen '
              f'{e["pen_palm"]:.1f} side {e["side"]:.0f} {"PASS" if ok else ""}', flush=True)
json.dump({'u': u.tolist(), 'c0': c0.tolist(), 'b1': b1.tolist(), 'b2': b2.tolist(), 'R': R, 'installed': base,
           'rows': rows}, open(sys.argv[3], 'w'), indent=0)
