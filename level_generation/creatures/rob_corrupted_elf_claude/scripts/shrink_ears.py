"""Corrupted Elf A: slim the hair cap's ear flaps (orchestrator, 2026-12-11: in the A masters' front and back views the
cap's flaps read as large smooth ears; the body has almost no ears of its own since the helmet cut). Every cap vertex
in the ear zone keeps its height and depth; its |x| past --base is scaled so the widest flap vertex on each side ends at
--width: |x| = base + k_side (|x| - base), k_side = (width - base) / (side's widest - base). The zone fades over 1 cm
at its edges (y and z smoothsteps), so the cap stays closed. Every LOD gets the same map (one function of position);
UVs, triangles and the skin are unchanged, so paint projected on the unshrunk cap fits. Normals are scaled by the
map's inverse transpose and renormalised.

Usage: shrink_ears.py <in npz> <out npz> [--base 0.078] [--width 0.088] [--zone y0,y1,z0,z1 (1.42,1.56,-0.03,0.08)]"""
import argparse

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--base', type=float, default=0.078)
ap.add_argument('--width', type=float, default=0.088)
ap.add_argument('--zone', default='1.42,1.56,-0.03,0.08')
args = ap.parse_args()
y0, y1, z0, z1 = (float(v) for v in args.zone.split(','))
z = dict(np.load(args.src))


def ss(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def zone(P):
    return (ss((P[:, 1] - y0) / 0.01) * ss((y1 - P[:, 1]) / 0.01) * ss((P[:, 2] - z0) / 0.01)
            * ss((z1 - P[:, 2]) / 0.01))


P0 = z['lod0_outer_positions'].astype(float)
w0 = zone(P0)
k = {}
for s in (1, -1):
    sel = (s * P0[:, 0] > args.base) & (w0 > 0.5)
    widest = float((s * P0[sel, 0]).max()) if sel.any() else args.base
    k[s] = min(1.0, (args.width - args.base) / max(widest - args.base, 1e-6))
    print(f'side {s:+d}: widest {widest:.3f} -> {args.width:.3f}, k {k[s]:.2f}')
for key in [q for q in z if q.endswith('_positions')]:
    P = z[key].astype(float)
    if not len(P):
        continue
    s = np.where(P[:, 0] >= 0, 1, -1)
    ks = np.where(s > 0, k[1], k[-1])
    w = zone(P)
    ex = np.abs(P[:, 0]) - args.base
    past = ex > 0
    f = np.where(past, 1 + w * (ks - 1), 1.0)          # d|x|/d|x| past the base
    newx = np.where(past, s * (args.base + f * ex), P[:, 0])
    moved = np.abs(newx - P[:, 0]) > 1e-5
    P2 = P.copy()
    P2[:, 0] = newx
    z[key] = P2.astype(np.float32)
    nk = key[:-len('positions')] + 'normals'
    N = z[nk].astype(float).copy()
    N[:, 0] /= f                                        # inverse transpose of diag(f, 1, 1)
    z[nk] = (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)).astype(np.float32)
    print(f'{key[:-10]}: {int(moved.sum())} of {len(P)} vertices moved, max {np.abs(newx - P[:, 0]).max() * 100:.2f} cm')
np.savez(args.dst, **z)
print('WROTE', args.dst)
