"""The dead man on his back, as the sprite's last frame: trunk flat, both knees drawn up with the soles on the floor, arms fallen out to the sides, head rolled a little. lie() takes one frame of the fall and
lays every part down on the real vertices; clips.py blends into this pose after the impact."""
import math
import numpy as np
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Ro
B = 'Bip01 '; GAP = .0015; unit = lambda x: np.asarray(x, float) / np.linalg.norm(x)
def lie(g, fk, feet, R, root, fill):
    N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; Bp, BR, par, V, W = g['pos'], g['R'], g['parent'], g['v'], g['w']; PT = np.array([str(x) for x in g['parts']])[g['part']]; own = np.array(N)[W.argmax(1)]; R, root = R.copy(), root.copy(); out = {}
    is_ = lambda *k: np.isin(own, [B + x for x in k]) & ~np.isin(PT, ('Cloak', 'Dagger.L', 'Dagger.R'))
    def pos(): return fk(R[None], root[None])[0]
    def low(m): p = pos(); A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, Bp); return float((np.einsum('vj,jc,vc->v', W[m], A[:, 2], V[m]) + W[m] @ t[:, 2]).min())
    def below(j):
        o = {j}
        for i in range(len(N)):
            if par[i] in o: o.add(i)
        return sorted(o)
    def turn(n, ax, a): R[below(ix[B + n])] = Ro.from_rotvec(np.asarray(ax, float) * a).as_matrix() @ R[below(ix[B + n])]
    def touch(n, tip, m, lim=1.3, at=GAP):
        p = pos(); d = unit(p[ix[B + tip]] - p[ix[B + n]]); ax = unit(np.cross(d, [0, 0, 1.])); keep = R.copy()
        def f(a): R[:] = keep; turn(n, ax, a); return low(m) - at
        a = np.linspace(-lim, lim, 81); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): R[:] = keep; print('corpse: no contact for', n); return 0.
        k = k[np.abs(a[k]).argmin()]; r = brentq(f, a[k], a[k + 1], xtol=1e-5); f(r); return math.degrees(r)
    p = pos(); d = p[ix[B + 'Neck']] - p[ix[B + 'Pelvis']]; yaw = math.atan2(d[0], d[1]); flat = Ro.from_euler('z', -yaw * .6).as_matrix() @ Ro.from_euler('x', -math.pi / 2).as_matrix()      # rest pose tipped onto its back, head away from the viewer's side he faced
    for n, k in (('Pelvis', .12), ('Spine', .06), ('Spine1', .02), ('Spine2', -.02), ('Spine3', -.05), ('Neck', .02), ('Head', .12)): R[ix[B + n]] = flat @ Ro.from_rotvec([k, 0, 0]).as_matrix() @ BR[ix[B + n]]
    R[ix[B + 'Head']] = flat @ Ro.from_rotvec([0, 0, .28]).as_matrix() @ BR[ix[B + 'Head']]
    for s, k, u, f, el in (('L', 1, 62, 40, .10), ('R', -1, 48, 78, .10)):      # upper arm and forearm: degrees out from the body
        for x in ('Clavicle',): R[ix[f'{B}{s} {x}']] = flat @ BR[ix[f'{B}{s} {x}']]
        for x, a in (('UpperArm', u), ('Forearm', f)):
            i = ix[f'{B}{s} {x}']; dr = unit([k * math.sin(math.radians(a)), 0, -math.cos(math.radians(a))]); xax = -dr; y = unit(np.cross([0, -1., 0], dr)); y = unit(y - xax * (y @ xax)); R[i] = flat @ np.c_[xax, y, np.cross(xax, y)]
        h = ix[f'{B}{s} Hand']; q = ix[f'{B}{s} Forearm']; R[h] = R[q] @ BR[q].T @ BR[h]
    R[:] = fill(R[None].copy())[0]; root[:2] = p[ix[B + 'Pelvis']][:2]; root[2] += 0; trunk = is_('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Spine3'); root[2] -= low(trunk) - GAP; hd = is_('Head') & (PT != 'Hood') | (PT == 'Cap'); out['head'] = touch('Neck', 'Head', is_('Head'))
    for s, k, dx, dy, ya in (('L', 1, .185, -.44, .20), ('R', -1, -.20, -.50, -.26)):      # soles flat, knees up
        q = pos(); a = flat @ np.array([dx, 0, 0]); f = flat @ np.array([0, 0, -1.]); A = q[0] * [1, 1, 0] + a * [1, 1, 0] + unit(f * [1, 1, 0]) * -dy; base = math.atan2(-f[0], -f[1]) * -1; Y = Ro.from_euler('z', math.atan2(f[0], -f[1]) + ya).as_matrix(); A[2] = Bp[ix[f'{B}{s} Foot']][2] + GAP
        near = np.linalg.norm(V - Bp[ix[f'{B}{s} Forearm']], axis=1) < .10; th, ca = ix[f'{B}{s} Thigh'], ix[f'{B}{s} Calf']; H = q[th]; l1, l2 = np.linalg.norm(Bp[ca] - Bp[th]), np.linalg.norm(Bp[ix[f'{B}{s} Foot']] - Bp[ca]); D = A - H; l = np.linalg.norm(D); D /= l; c = (l1 * l1 + l * l - l2 * l2) / (2 * l1 * l); e = np.array([k * .22, 0, 1.]); e = unit(e - D * (e @ D)); kn = H + D * l1 * c + e * l1 * math.sqrt(1 - c * c)
        for i, dr in ((th, unit(kn - H)), (ca, unit(A - kn))): x = -dr; y = unit(np.cross(unit(A - kn), unit(kn - H))); y = unit(y - x * (y @ x)); R[i] = np.c_[x, y, np.cross(x, y)]
        for n in ('Foot', 'Toe0'): R[ix[f'{B}{s} {n}']] = Y @ BR[ix[f'{B}{s} {n}']]
        R[:] = fill(R[None].copy())[0]; out[s + ' upper'] = touch(f'{s} UpperArm', f'{s} Forearm', is_(f'{s} UpperArm', f'{s} UpperArmTwist') | is_(f'{s} Forearm', f'{s} ForearmTwist') & near); R[:] = fill(R[None].copy())[0]; out[s + ' fore'] = touch(f'{s} Forearm', f'{s} Hand', is_(f'{s} Forearm', f'{s} ForearmTwist') & ~near); R[:] = fill(R[None].copy())[0]; out[s + ' hand'] = touch(f'{s} Hand', f'{s} Middle1', np.isin(PT, (f'Hand.{s}',)) , at=GAP)
    print('corpse deg', {k: round(v, 1) for k, v in out.items()}, 'pelvis', root.round(3)); return R, root
