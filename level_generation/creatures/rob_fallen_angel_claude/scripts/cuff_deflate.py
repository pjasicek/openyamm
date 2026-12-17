"""Forearm fix (rob_fix_fa, 2026-12-12): deflate the base Angel's bracer cuff into a natural forearm on the variant
body (positions only: UVs, weights, indices and every other attribute byte for byte).

Per arm (forearm frame: elbow joint -> hand joint, rest pose): the vertices weighted mostly to that arm's chain with
t (fraction of the forearm length) in [ta, tb] are the cuff. Their distance from the axis is capped by a smooth
envelope per angular sector (12 sectors, interpolated): the envelope runs from the arm's own radius just above the cuff
(t in [ta - 0.08, ta]) to the radius just below it (t in [tb, tb + 0.08]) with a muscle bulge of `bulge` x that
difference-free line in the upper forearm (sin profile peaking at t = ta + 0.3 (tb - ta)), and every cuff vertex
moves radially to min(r, envelope); a cosine blend over `blend` (fraction of the forearm) at both ends keeps the
surface continuous. Vertices never move outward. Prints per-station radii before and after.
Usage: cuff_deflate.py <in glb> <out glb> --ta 0.1 --tb 0.95 [--bulge 0.12] [--blend 0.06] [--side R,L]"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('inp')
ap.add_argument('out')
ap.add_argument('--ta', type=float, required=True)
ap.add_argument('--tb', type=float, required=True)
ap.add_argument('--bulge', type=float, default=0.12)
ap.add_argument('--blend', type=float, default=0.06)
ap.add_argument('--side', default='R,L')
ap.add_argument('--sectors', type=int, default=12)
a = ap.parse_args()
G = Glb(a.inp)
doc = G.doc
names = [n.get('name', '') for n in doc['nodes']]
skin = doc['skins'][0]
jn = [names[j] for j in skin['joints']]
ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
bind = {jn[k]: np.linalg.inv(ibm[k])[:3, 4 - 1] for k in range(len(jn))}
node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prim = doc['meshes'][node['mesh']]['primitives'][0]
P = G.accessor(prim['attributes']['POSITION']).astype(np.float64)
J = G.accessor(prim['attributes']['JOINTS_0'])
W = G.accessor(prim['attributes']['WEIGHTS_0'])
new = P.copy()
for side in a.side.split(','):
    fa = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'forearm'], key=len)[0]
    hand = sorted([n for n in jn if side_of(n) == side and kind_of(n) == 'hand'], key=len)[0]
    e, w = bind[fa], bind[hand]
    L = np.linalg.norm(w - e)
    ax = (w - e) / L
    ref = np.cross(ax, [0.0, 0.0, 1.0])
    ref /= np.linalg.norm(ref)
    ref2 = np.cross(ax, ref)
    chain = [jn.index(n) for n in jn if side_of(n) == side and re.search(r'arm|hand|finger|thumb', n, re.I)]
    armw = (W * np.isin(J, chain)).sum(1)
    d = P - e
    along = d @ ax
    t = along / L
    radv = d - np.outer(along, ax)
    r = np.linalg.norm(radv, axis=1)
    ang = np.arctan2(radv @ ref2, radv @ ref)
    arm = (armw > 0.5) & (r < 0.10)
    S = a.sectors
    sec = ((ang + np.pi) / (2 * np.pi) * S).astype(int) % S

    def ring_radius(lo, hi):
        out = np.zeros(S)
        for s in range(S):
            m = arm & (t >= lo) & (t <= hi) & (np.abs(((ang - (-np.pi + (s + 0.5) * 2 * np.pi / S)) + np.pi)
                                                     % (2 * np.pi) - np.pi) < 2 * np.pi / S)
            out[s] = np.median(r[m]) if m.sum() else np.nan
        good = np.isfinite(out)
        assert good.any(), ('no ring', side, lo, hi)
        idx = np.arange(S)
        return np.interp(idx, idx[good], out[good], period=S)
    r_top = ring_radius(a.ta - 0.08, a.ta)
    r_bot = ring_radius(a.tb, a.tb + 0.08)
    print(f'SIDE {side} {fa} -> {hand} L {L:.3f} top ring cm {np.round(r_top * 100, 2)} bottom ring cm '
          f'{np.round(r_bot * 100, 2)}')
    # envelope per vertex: sector-interpolated line top -> bottom plus the bulge
    fs = (ang + np.pi) / (2 * np.pi) * S - 0.5
    s0 = np.floor(fs).astype(int) % S
    s1 = (s0 + 1) % S
    fw = fs - np.floor(fs)
    top = r_top[s0] * (1 - fw) + r_top[s1] * fw
    bot = r_bot[s0] * (1 - fw) + r_bot[s1] * fw
    u = np.clip((t - a.ta) / (a.tb - a.ta), 0, 1)
    line = top * (1 - u) + bot * u
    peak = 0.3
    bump = np.where(u < peak, np.sin(u / peak * np.pi / 2), np.cos((u - peak) / (1 - peak) * np.pi / 2))
    env = line * (1 + a.bulge * bump)
    cuff = arm & (t >= a.ta - a.blend) & (t <= a.tb + a.blend)
    # blend weight: 1 inside [ta, tb], cosine to 0 over blend outside
    k = np.ones_like(t)
    k = np.where(t < a.ta, 0.5 + 0.5 * np.cos(np.clip((a.ta - t) / a.blend, 0, 1) * np.pi), k)
    k = np.where(t > a.tb, 0.5 + 0.5 * np.cos(np.clip((t - a.tb) / a.blend, 0, 1) * np.pi), k)
    target = np.minimum(r, env)
    r_new = r + (target - r) * k
    scale = np.where(cuff & (r > 1e-6), r_new / np.maximum(r, 1e-9), 1.0)
    new = np.where(cuff[:, None], e + np.outer(along, ax) + radv * scale[:, None], new)
    moved = cuff & (np.abs(r_new - r) > 1e-5)
    print(f'  moved {int(moved.sum())} vertices, max inward {np.max(r - r_new) * 100:.2f} cm')
    for s in np.arange(a.ta - 0.1, a.tb + 0.11, 0.05):
        m = arm & (t >= s) & (t < s + 0.05)
        if m.any():
            print(f'  t {s:+.2f} n {m.sum():3d} r p90 before {np.percentile(r[m], 90) * 100:5.2f} after '
                  f'{np.percentile(r_new[m] if True else r[m], 90) * 100:5.2f}')
acc = dict(doc['accessors'][prim['attributes']['POSITION']])
doc['accessors'].append(acc)
prim['attributes']['POSITION'] = len(doc['accessors']) - 1
G.set_accessor(prim['attributes']['POSITION'], new.astype(np.float32))
G.save(a.out)
print('DEFLATED', a.out)
