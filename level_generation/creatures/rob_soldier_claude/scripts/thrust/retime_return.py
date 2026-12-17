"""Tier A thrust: the recovery is the thrust played back. The clip runs as made up to the end of the thrust (the tip
speed falls under END_SHARE of its peak), holds there HOLD s, then plays the way out backwards, the fast thrust slowly
and the slow coil quickly (time weights 1 + A_SLOW * speed / peak), so it ends on frame 0 (our Standing frame) along a path the gates already passed on the way out: the donor's own recovery
pulled the shaft back through the hips and the left forearm into the belly. Every channel of the clip is resampled
at 60 fps (rotations by normalised lerp with sign continuity, others linear).
Usage: retime_return.py <in glb> <clip> <out glb> [hold s]"""
import sys

import numpy as np

sys.path.insert(0, __import__('os').path.dirname(__file__))
from glbtool import Glb, Model, repack  # noqa: E402

IN, CLIP, OUT = sys.argv[1:4]
HOLD = float(sys.argv[4]) if len(sys.argv) > 4 else 0.04
END_SHARE = 0.25     # full reach: where the tip speed falls under this share of its peak after the peak
A_SLOW = 5.0         # the way back takes 1 + A_SLOW * (speed / peak) output time per source time
TIP = np.array([-0.142, -0.005, 1.717, 1.0])            # spear tip in Xbase space (gates.json)
g = Glb(IN); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]
XB = names.index('Xbase')
an = next(a for a in doc['animations'] if a['name'] == CLIP)
L = float(m.clip_times(CLIP)[-1])
ts = np.arange(0.0, 0.70 + 1e-6, 1 / 120)
tip = np.array([(m.world(m.sample(CLIP, float(t)))[XB] @ TIP)[:3] for t in ts])
speed = np.r_[0.0, np.linalg.norm(np.diff(tip, axis=0), axis=1) * 120]
PEAK_WINDOW = (0.2, 0.5)   # the thrust itself; later peaks are the alignment letting go (yaw 40: 0.69 s)
inw = (ts >= PEAK_WINDOW[0]) & (ts <= PEAK_WINDOW[1])
k_peak = int(np.flatnonzero(inw)[speed[inw].argmax()])
after = np.nonzero(speed[k_peak:] < END_SHARE * speed[k_peak])[0]
k_ext = k_peak + (int(after[0]) if len(after) else len(ts) - 1 - k_peak)
t_ext = float(ts[k_ext])
Tn = np.linspace(0.0, L, int(round(L * 60)) + 1)
# the way back: each source stretch takes output time in proportion to 1 + A * (its tip speed / peak), so the fast
# thrust is pulled back slowly and the slow coil quickly; tau 0 at full reach, 1 at frame 0
w = 1.0 + A_SLOW * speed[:k_ext + 1] / speed[k_peak]
cum = np.r_[0.0, np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(ts[:k_ext + 1]))]
tau = (cum[-1] - cum) / cum[-1]                          # per source sample
D = L - t_ext - HOLD


def source_time(t):
    if t <= t_ext:
        return t
    if t <= t_ext + HOLD:
        return t_ext
    u = min(1.0, (t - t_ext - HOLD) / D)
    return float(np.interp(u, tau[::-1], ts[:k_ext + 1][::-1]))


S = np.array([source_time(t) for t in Tn])
done = {}
for smp in an['samplers']:
    key = (smp['input'], smp['output'])
    if key in done:
        smp['input'], smp['output'] = done[key]
        continue
    T0 = np.asarray(g.accessor(smp['input']), float).ravel()
    X0 = np.asarray(g.accessor(smp['output']), float)
    X0 = X0.reshape(len(T0), -1)
    if smp.get('interpolation', 'LINEAR') == 'CUBICSPLINE':
        raise SystemExit('cubic samplers not handled')
    rot = X0.shape[1] == 4
    if rot:
        X0 = X0.copy()
        for j in range(1, len(X0)):
            if X0[j] @ X0[j - 1] < 0:
                X0[j] = -X0[j]
    if smp.get('interpolation') == 'STEP':
        idx = np.clip(np.searchsorted(T0, S, side='right') - 1, 0, len(T0) - 1)
        Xn = X0[idx]
    else:
        Xn = np.stack([np.interp(S, T0, X0[:, k]) for k in range(X0.shape[1])], -1)
    if rot:
        Xn /= np.linalg.norm(Xn, axis=1, keepdims=True)
    kind = {1: 'SCALAR', 3: 'VEC3', 4: 'VEC4'}[X0.shape[1]]
    new = (g.append_accessor(Tn.astype(np.float32), 'SCALAR'), g.append_accessor(Xn.astype(np.float32), kind))
    done[key] = new
    smp['input'], smp['output'] = new
repack(g); g.write(OUT)
print(f'return: tip speed peak {speed[k_peak]:.1f} m/s at {ts[k_peak]:.3f} s, thrust ends at {t_ext:.3f} s, hold {HOLD:.2f} s, back to frame 0 by {L:.3f} s')
print('WROTE', OUT)
