"""Seat the sword in her right hand as a sword is held (before the fist solve): the handle's axis is turned (smallest
turn, about the handle centre) onto the knuckle line a tilted --tilt-h deg toward the fingers h (the handle runs
diagonally across the palm, index side toward the blade) and --tilt-n deg toward the palm; the Sword joint is then
re-origined at the handle centre with local +Y along the handle toward the blade, so fist_solve_rob.py finds the
handle round the socket origin. The sword's bind vertices (weight >= 0.99 on the joint) move with it, its inverse
bind matrix and rest TRS follow, and every clip's Sword keys (all equal to the rest: clips_mm9 writes them) become
the new rest. Hand frame as grip_audit_gate.py: h wrist -> MCP centroid, a little -> index MCP (orthogonal to h),
n = a x h (palmar; Bip01 L is her right hand).
Args: <in glb> <out glb> --span s0,s1 (the handle along the sword's PCA axis from the socket origin, blade-ward
positive; read from sword_plot.py) [--tilt-h 0] [--tilt-n 0] [--hand 'Bip01 L '] [--joint Sword]"""
import argparse, sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model, matrix_quaternion

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--span', required=True); ap.add_argument('--tilt-h', type=float, default=0.0)
ap.add_argument('--tilt-n', type=float, default=0.0); ap.add_argument('--hand', default='Bip01 L ')
ap.add_argument('--joint', default='Sword')
ap.add_argument('--clamp', type=float, default=0.0, help='m: handle vertices (new frame, |y| <= --clamp-y) farther than this '
                'from the handle axis are pulled in to it (knobs left on the handle by the Meshy hand that held it)')
ap.add_argument('--clamp-y', type=float, default=0.06)
ap.add_argument('--keep-roll', action='store_true', help='keep the blade width where the smallest turn leaves it '
                '(default: roll the blade about its handle so its width lies along h, the edge in line with the knuckles)')
a = ap.parse_args(); s0, s1 = (float(x) for x in a.span.split(','))
unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
g = Glb(a.src); doc = g.json; m = Model(g)
names = [n.get('name') for n in doc['nodes']]; ni = {n: i for i, n in enumerate(names)}
skin = doc['skins'][0]; joints = skin['joints']; k = [names[j] for j in joints].index(a.joint); ks = ni[a.joint]
IBM = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
W0 = m.world({}); S0 = W0[ks]; par = next(i for i, n in enumerate(doc['nodes']) if ks in n.get('children', []))
H0 = W0[par]
assert np.abs(S0 @ IBM[k] - np.eye(4)).max() < 1e-4, 'the sword joint is not at its bind pose at rest'
# the sword's bind vertices and surface samples (in world = bind space) and the handle
masks, allp = {}, []
for mi, mesh in enumerate(doc['meshes']):
    for pi, prim in enumerate(mesh['primitives']):
        at = prim['attributes']
        if 'JOINTS_0' not in at: continue
        J = g.accessor(at['JOINTS_0']).astype(int); Wt = g.accessor(at['WEIGHTS_0']).astype(float)
        full = np.where(J == k, Wt, 0).sum(1) >= 0.99
        if full.any():
            masks[(mi, pi)] = full; X_ = g.accessor(at['POSITION']).astype(float)
            tri = g.accessor(prim['indices']).astype(int).reshape(-1, 3); tri = tri[full[tri].all(1)]
            u = np.random.default_rng(0).random((len(tri), 24, 2)); f_ = u.sum(2) > 1; u[f_] = 1 - u[f_]
            smp = X_[tri[:, 0]][:, None] * (1 - u.sum(2))[..., None] + X_[tri[:, 1]][:, None] * u[..., 0, None] \
                + X_[tri[:, 2]][:, None] * u[..., 1, None]
            allp.append(np.concatenate([X_[full], smp.reshape(-1, 3)]))
P = np.concatenate(allp); Pl = (np.c_[P, np.ones(len(P))] @ IBM[k].T)[:, :3]  # socket-local surface samples
c = Pl.mean(0); ax, b1, b2 = np.linalg.svd(Pl - c, full_matrices=False)[2]
if (Pl @ ax).max() + (Pl @ ax).min() < 0: ax = -ax
s = Pl @ ax; hs = (s >= s0) & (s <= s1)
# the handle line, robust to quillon tips that reach into the span and to an off-centre start: per 1 cm slice of the
# span the bounding-box centre of the points within 3.5 cm of the current line (the cross-section's middle, not the
# vertex mean), a least-squares line through those centres; three rounds from the sword's axis through the median
hc = np.median(Pl[hs], 0); hax = ax.copy()
for _ in range(3):
    q = Pl - hc; al = q @ hax; rad = np.linalg.norm(q - np.outer(al, hax), axis=1)
    cs_ = []
    for y in np.arange(s0 - hc @ ax, s1 - hc @ ax, 0.01):
        sl = hs & (al >= y) & (al < y + 0.01) & (rad < 0.035)
        if sl.sum() >= 3:
            cs_.append(0.5 * (Pl[sl].min(0) + Pl[sl].max(0)))
    cs_ = np.array(cs_); hc = cs_.mean(0); hax = np.linalg.svd(cs_ - hc, full_matrices=False)[2][0]
    hax = hax if hax @ ax > 0 else -hax
q = Pl - hc; hs = hs & (np.linalg.norm(q - np.outer(q @ hax, hax), axis=1) < 0.035)
hc = hc + hax * (0.5 * (s0 + s1) - hc @ ax) / (hax @ ax)  # the span's midpoint on the handle axis
mid = hs & (np.abs((Pl - hc) @ hax) < 0.35 * (s1 - s0))  # the middle 70 % of the handle, clear of guard and pommel
r = np.linalg.norm((Pl[mid] - hc) - np.outer((Pl[mid] - hc) @ hax, hax), axis=1)
# hand frame at rest
wr = W0[ni[a.hand + 'Hand']][:3, 3]
mcp = np.array([W0[ni[a.hand + f]][:3, 3] for f in ('Index1', 'Middle1', 'Ring1', 'Pinky1')])
kn = mcp.mean(0); h = unit(kn - wr); av = mcp[0] - mcp[-1]; av = unit(av - h * (av @ h)); n = np.cross(av, h)
th, tn = np.radians(a.tilt_h), np.radians(a.tilt_n)
T = unit(av * np.cos(th) * np.cos(tn) + h * np.sin(th) + n * np.sin(tn) * np.cos(th))
A0 = unit(S0[:3, :3] @ hax); C0 = S0[:3, :3] @ hc + S0[:3, 3]
v = np.cross(A0, T); sn = np.linalg.norm(v); cs = A0 @ T
K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
Rm = np.eye(3) + K + K @ K * ((1 - cs) / max(sn * sn, 1e-12))
M = np.eye(4); M[:3, :3] = Rm; M[:3, 3] = C0 - Rm @ C0
Bw = unit(Rm @ S0[:3, :3] @ b1); X = unit(Bw - T * (Bw @ T))
if not a.keep_roll:  # roll about T (pivot C0) so the width runs along h, keeping which side leads
    Xh = unit(h - T * (h @ T)); Xh = Xh if Xh @ X > 0 else -Xh
    ang = np.arctan2(np.cross(X, Xh) @ T, X @ Xh); Kt = np.array([[0, -T[2], T[1]], [T[2], 0, -T[0]], [-T[1], T[0], 0]])
    Rr = np.eye(3) + np.sin(ang) * Kt + (1 - np.cos(ang)) * Kt @ Kt
    Rm = Rr @ Rm; M[:3, :3] = Rm; M[:3, 3] = C0 - Rm @ C0; X = Xh
    print(f'ROLL {np.degrees(ang):+.1f} deg about the handle')
Z = np.cross(X, T)
S1 = np.eye(4); S1[:3, 0], S1[:3, 1], S1[:3, 2], S1[:3, 3] = X, T, Z, C0
print(f'SEAT handle span {s0:+.3f}..{s1:+.3f} radius median {np.median(r) * 100:.2f} cm p90 {np.percentile(r, 90) * 100:.2f}; '
      f'axis was a {np.degrees(np.arccos(np.clip(A0 @ av, -1, 1))):.1f} deg (h {A0 @ h:+.2f} n {A0 @ n:+.2f}), '
      f'turned {np.degrees(np.arccos(np.clip(cs, -1, 1))):.1f} deg; width.h {abs(X @ h):.2f}')
# write: bind vertices, normals, tangents of the sword; the IBM; the node rest; the clip keys
for (mi, pi), full in masks.items():
    at = doc['meshes'][mi]['primitives'][pi]['attributes']
    X0 = g.accessor(at['POSITION']).astype(np.float64).copy(); X0[full] = X0[full] @ Rm.T + M[:3, 3]
    if a.clamp > 0:
        L_ = (X0[full] - S1[:3, 3]) @ S1[:3, :3]  # new socket frame
        rr = np.hypot(L_[:, 0], L_[:, 2]); cl = (np.abs(L_[:, 1]) <= a.clamp_y) & (rr > a.clamp)
        L_[cl, 0] *= a.clamp / rr[cl]; L_[cl, 2] *= a.clamp / rr[cl]
        X0[full] = L_ @ S1[:3, :3].T + S1[:3, 3]
        print(f'CLAMP {int(cl.sum())} handle vertices pulled to {a.clamp * 100:.1f} cm (|y| <= {a.clamp_y * 100:.1f} cm), '
              f'worst was {rr[cl].max() * 100 if cl.any() else 0:.1f} cm')
    at['POSITION'] = g.append_accessor(X0.astype(np.float32), 'VEC3')
    if 'NORMAL' in at:
        N0 = g.accessor(at['NORMAL']).astype(np.float64).copy(); N0[full] = N0[full] @ Rm.T
        at['NORMAL'] = g.append_accessor(N0.astype(np.float32), 'VEC3')
    if 'TANGENT' in at:
        T0 = g.accessor(at['TANGENT']).astype(np.float64).copy(); T0[full, :3] = T0[full, :3] @ Rm.T
        at['TANGENT'] = g.append_accessor(T0.astype(np.float32), 'VEC4')
IBM[k] = np.linalg.inv(S1)
skin['inverseBindMatrices'] = g.append_accessor(IBM.transpose(0, 2, 1).reshape(-1, 16).astype(np.float32), 'MAT4')
L1 = np.linalg.inv(H0) @ S1
q = matrix_quaternion(L1[:3, :3]); q = q / np.linalg.norm(q); t = L1[:3, 3]
nd = doc['nodes'][ks]; nd['rotation'] = [float(x) for x in q]; nd['translation'] = [float(x) for x in t]; nd['scale'] = [1.0, 1.0, 1.0]
old_t = m.rest[ks][0]; old_q = m.rest[ks][1]
for an in doc['animations']:
    for ch in an['channels']:
        if ch['target']['node'] != ks: continue
        path = ch['target']['path']; smp = an['samplers'][ch['sampler']]
        out = g.accessor(smp['output']).astype(float)
        ref = {'translation': old_t, 'rotation': old_q, 'scale': np.ones(3)}[path]
        dev = np.abs(out - ref).max() if path != 'rotation' else np.abs(np.abs(out @ ref) - 1).max()
        assert dev < 1e-3, f"{an['name']} {path} keys differ from the rest ({dev:.4f}): not a rigid socket"
        new = {'translation': t, 'rotation': q, 'scale': np.ones(3)}[path]
        smp['output'] = g.append_accessor(np.tile(np.asarray(new, np.float32), (len(out), 1)),
                                          {'translation': 'VEC3', 'rotation': 'VEC4', 'scale': 'VEC3'}[path])
g.write(a.dst)
lo = (Pl[s < s0] - hc) @ hax; hi = (Pl[s > s1] - hc) @ hax
print(f'SEATED {a.dst}: socket at the handle centre, +Y to the blade; handle {(s0 - 0.5 * (s0 + s1)):+.3f}..'
      f'{(s1 - 0.5 * (s0 + s1)):+.3f} m about it (pommel to {lo.min():+.3f}, blade to {hi.max():+.3f})')
