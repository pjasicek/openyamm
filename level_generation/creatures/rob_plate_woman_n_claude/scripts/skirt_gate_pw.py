"""Cloth gates for the plate woman's skirt pieces on a runtime GLB (LOD0, 48 fps, numpy; after mm6_gob2_claude's
g4_skirt.py and g6_skirt_poke.py, which ran in Blender on the master):
  stretch  per clip the max and p99 edge length ratio (posed / rest) over the skirt triangles (p99 gated at 2.0, the
           playbook's G4 figure; the max is reported);
  poke     leg and hip skin (parts 1 skin and 5 shared armour, weight on a Thigh/Calf joint >= 0.3) covered by the skirt
           at rest (within 6 cm; its exact closest skirt point inside a triangle or on an inner edge, not on the hem
           or a border) that comes out on the outer side of a covering face in a pose (within a 45 deg cone of the
           face normal): the depth (cm). Only skin at least 2 cm above the hem is tracked: a thigh passing in front
           of the hem's plane below it is not a poke.
Part labels come from work/head_tris_<t>.npz (dump_head_pw.py, Blender space at rest), matched to the GLB's
triangles by centroid (glTF = Blender x, z + lift, -y). Skirt parts: A 6 tasset skirt + 7 front flap, B 15 thigh
tassets, C 23 mail skirt. Death and Dead are reported but not gated (the body folds over the skirt as it falls).
Args: <glb> <tier a|b|c> <out json> [--lift 0.8256] [--limit-poke 1.0] [--limit-stretch 2.0] [--dump clip:t ...]"""
import argparse, json, sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from scipy.spatial import cKDTree
from glb_pose import Glb, Model

ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('tier'); ap.add_argument('out')
ap.add_argument('--lift', type=float, default=0.8256); ap.add_argument('--limit-poke', type=float, default=1.0)
ap.add_argument('--limit-stretch', type=float, default=2.0, help='p99 edge stretch (playbook G4: p99 <~ 2)')
ap.add_argument('--dump', nargs='*', default=[], help='clip:t ... : posed npz for clay_np.py (lab 2 skirt, 4 tracked '
                'skin, 7 tracked skin out of the skirt), written to work/skirt_<tier>_<clip>_<t>.npz; no gating')
a = ap.parse_args()
HERE = __import__('pathlib').Path(__file__).resolve().parents[1]
SKIRT = {'a': [6, 7], 'b': [15], 'c': [23]}[a.tier]
d = np.load(HERE / f'work/head_tris_{a.tier}.npz')
bc = d['p'].mean(1); gc = np.c_[bc[:, 0], bc[:, 2] + a.lift, -bc[:, 1]]
tree_parts = cKDTree(gc)
g = Glb(a.glb); m = Model(g); names = [n.get('name') for n in g.json['nodes']]
prims = [p for p in m.primitives if p['skinned']]
X = np.concatenate([p['positions'] for p in prims]); off = np.cumsum([0] + [len(p['positions']) for p in prims])
T = np.concatenate([p['triangles'] + o for p, o in zip(prims, off)])
J = np.concatenate([p['joints'] for p in prims]); Wt = np.concatenate([p['weights'] for p in prims])
dist, idx = tree_parts.query(X[T].mean(1))
part = d['part'][idx]; part[dist > 0.003] = -1
print(f'PARTS matched {int((dist <= 0.003).sum())} of {len(T)} triangles (median {np.median(dist) * 1000:.2f} mm)')
sk = np.isin(part, SKIRT); ST = T[sk]
jn = np.array([names[j] for j in m.joints])
legw = sum(np.where(np.char.find(jn[J].astype(str), k) >= 0, Wt, 0).sum(1) for k in ('Thigh', 'Calf'))
vpart = np.full(len(X), -1); vpart[T[:, 0]] = part; vpart[T[:, 1]] = part; vpart[T[:, 2]] = part
skv = np.unique(ST)
lo, hi = X[skv, 1].min() - 0.02, X[skv, 1].max() + 0.02
cand = np.where(np.isin(vpart, [1, 5]) & (legw >= 0.3) & (X[:, 1] > lo) & (X[:, 1] < hi))[0]
cand = np.setdiff1d(cand, skv)


# boundary edges of the skirt (used by one skirt triangle): a closest point on one of them is past the hem or the
# piece's side, where the leg is not covered and may pass in front of the skirt's plane without poking through it
_e = np.sort(np.concatenate([ST[:, [0, 1]], ST[:, [1, 2]], ST[:, [2, 0]]]), axis=1)
_u, _c = np.unique(_e, axis=0, return_counts=True); BOUND = {tuple(x) for x in _u[_c == 1]}
EB = np.array([[tuple(sorted(e)) in BOUND for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))] for t in ST])


def closest(P, Q, k=10):
    """exact closest point of each query Q on the posed skirt (P, ST): (distance, point, triangle, covered), covered =
    the point lies inside a triangle or on an edge shared by two skirt triangles (not on the hem or a side border)"""
    A_, B_, C_ = P[ST[:, 0]], P[ST[:, 1]], P[ST[:, 2]]
    _, cand_t = cKDTree((A_ + B_ + C_) / 3).query(Q, k=min(k, len(ST)))
    best = np.full(len(Q), np.inf); bp = np.zeros((len(Q), 3)); bt = np.zeros(len(Q), int); bc = np.zeros(len(Q), bool)
    for j in range(cand_t.shape[1]):
        t = cand_t[:, j]; a, b, c = A_[t], B_[t], C_[t]
        ab, ac, ap_ = b - a, c - a, Q - a
        d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1)
        d20, d21 = (ap_ * ab).sum(1), (ap_ * ac).sum(1)
        den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
        v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den; u = 1 - v - w
        inside = (u >= 0) & (v >= 0) & (w >= 0)
        pt = a + ab * v[:, None] + ac * w[:, None]
        edge_on = np.full(len(Q), -1)
        # outside the triangle: clamp to the nearest of the three edges
        if (~inside).any():
            segs = ((a, b, 0), (b, c, 1), (c, a, 2)); dbest = np.full(len(Q), np.inf); pbest = pt.copy()
            for s0_, s1_, ei in segs:
                e = s1_ - s0_; tt = np.clip(((Q - s0_) * e).sum(1) / np.maximum((e * e).sum(1), 1e-18), 0, 1)
                q = s0_ + e * tt[:, None]; dq = np.linalg.norm(Q - q, axis=1)
                better = (~inside) & (dq < dbest); dbest[better] = dq[better]; pbest[better] = q[better]
                edge_on[better] = ei
            pt = np.where(inside[:, None], pt, pbest)
        dist = np.linalg.norm(Q - pt, axis=1)
        cov = inside | ((edge_on >= 0) & ~EB[t, np.maximum(edge_on, 0)])
        better = dist < best
        best[better], bp[better], bt[better], bc[better] = dist[better], pt[better], t[better], cov[better]
    n = np.cross(B_[bt] - A_[bt], C_[bt] - A_[bt]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return best, bp, n, bc


dd, pp, nn, cov = closest(X, X[cand])
side0 = np.sign(np.einsum('ij,ij->i', X[cand] - pp, nn))
# and at least 2 cm above the hem: the lowest skirt border vertex within 3 cm across (x, z) must lie 2 cm below it
bv = np.unique(np.array([e for e in BOUND]).ravel()) if BOUND else np.zeros(0, int)
lat = cKDTree(X[bv][:, [0, 2]]); under = np.zeros(len(cand), bool)
for i, c_ in enumerate(cand):
    nb = lat.query_ball_point(X[c_, [0, 2]], 0.03)
    under[i] = bool(nb) and X[bv[nb], 1].min() < X[c_, 1] - 0.02
keep = (dd < 0.06) & cov & under; cand, side0 = cand[keep], side0[keep]
print(f'SKIRT parts {SKIRT}: {len(ST)} triangles; {len(cand)} leg/hip skin vertices tracked behind it')
E = np.unique(np.sort(np.concatenate([ST[:, [0, 1]], ST[:, [1, 2]], ST[:, [2, 0]]]), axis=1), axis=0)
rl = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); E, rl = E[rl > 1e-4], rl[rl > 1e-4]
for spec in a.dump:
    clip, t = spec.split(':'); t = float(t)
    P = np.concatenate([q for q, _ in m.skinned_positions(m.world(m.sample(clip, t)))][:len(prims)])
    dd, pp, nn, cov = closest(P, P[cand]); v = P[cand] - pp
    dep = np.einsum('ij,ij->i', v, nn) * -side0
    poke = cov & (dep > np.cos(np.radians(45)) * np.linalg.norm(v, axis=1)) & (dd < 0.04) & (dep > 0.005)
    lab = np.zeros(len(P), int); lab[skv] = 2; lab[cand] = 4; lab[cand[poke]] = 7
    out = HERE / f'work/skirt_{a.tier}_{clip}_{t:.3f}.npz'
    np.savez(out, co=P, tri=T, lab=lab); print('DUMP', out, int(poke.sum()), 'out', np.round(dep[poke] * 100, 1).tolist())
if a.dump:
    sys.exit(0)
report = {'glb': a.glb, 'tier': a.tier, 'skirt_parts': SKIRT, 'skirt_triangles': int(len(ST)), 'tracked': int(len(cand)),
          'limits': {'poke_cm': a.limit_poke, 'stretch': a.limit_stretch}, 'clips': {}}
fails = []
for clip in m.clips:
    times = m.clip_times(clip); t1 = times[-1]
    worst = {'poke_cm': 0.0, 'poke_t': 0.0, 'poke_frames': 0, 'stretch_max': 0.0, 'stretch_p99': 0.0, 'stretch_t': 0.0}
    for t in np.arange(0, t1 + 1e-6, 1 / 48):
        W = m.world(m.sample(clip, float(t)))
        P = np.concatenate([q for q, _ in m.skinned_positions(W)][:len(prims)])
        r = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) / rl
        if r.max() > worst['stretch_max']:
            worst.update(stretch_max=float(r.max()), stretch_p99=float(np.percentile(r, 99)), stretch_t=float(t))
        dd, pp, nn, cov = closest(P, P[cand]); v = P[cand] - pp
        dep = np.einsum('ij,ij->i', v, nn) * -side0  # > 0: on the side opposite to rest
        cone = dep > np.cos(np.radians(45)) * np.linalg.norm(v, axis=1)
        out = np.where(cov & cone & (dd < 0.04), dep, 0.0)
        if out.max() > 0.005:
            worst['poke_frames'] += 1
        if out.max() > worst['poke_cm'] / 100:
            worst.update(poke_cm=float(out.max() * 100), poke_t=float(t))
    worst = {k: round(v, 3) for k, v in worst.items()}
    gated = clip not in ('Death', 'Dead')
    bad = gated and (worst['poke_cm'] > a.limit_poke or worst['stretch_p99'] > a.limit_stretch)
    if bad: fails.append(clip)
    report['clips'][clip] = dict(worst, gated=gated, fail=bad)
    print(f"{clip:13s} poke {worst['poke_cm']:5.2f} cm @ {worst['poke_t']:.3f} s ({worst['poke_frames']} frames > 0.5 cm)  "
          f"stretch max {worst['stretch_max']:.2f} p99 {worst['stretch_p99']:.2f} @ {worst['stretch_t']:.3f}"
          f"{'' if gated else '  (not gated)'}{'  FAIL' if bad else ''}")
report['verdict'] = 'FAIL' if fails else 'PASS'; report['failing_clips'] = fails
open(a.out, 'w').write(json.dumps(report, indent=1) + '\n'); print('SKIRTGATE', report['verdict'], fails)
