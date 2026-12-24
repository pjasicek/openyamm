"""Step 6c2: the death. The donor throws him on his back; he holds the spear until the arms fly up, then it drops beside him. After the impact the body settles into a resting pose in which back (with the
stick under it), head, legs, elbows and hands touch the floor on the real vertices. python death.py -> clips 'death' and 'dead' in work/clips.npz, spear path in '<clip>|S'."""
from scipy.optimize import brentq
from solve import *
from film import SV, spear_frame
PT = np.array([str(x) for x in r_['parts']])[r_['part']]; V, W = r_['V'], r_['W']; own = np.array(N)[W.argmax(1)]; GAP = .004; REL, OPEN = 12, 5      # frame in which the hand opens, frames it takes
is_ = lambda *k: np.isin(own, k) & np.isin(PT, ['skin', 'bracers', 'hair'])
def lowest(R, X, m): return float((np.einsum('vj,jb,vjb->v', W[m], R[:, 2], V[m][:, None] - H[None], optimize=True) + W[m] @ X[:, 2]).min())
def local(R): L = R.copy(); [L.__setitem__((slice(None), j), np.einsum('nji,njk->nik', R[:, PA[j]], R[:, j])) for j in range(1, len(N))]; return L
def world(L): R = L.copy(); [R.__setitem__((slice(None), j), R[:, PA[j]] @ L[:, j]) for j in range(1, len(N))]; return R
def mix(LA, LB, js, w): [LA.__setitem__((slice(None), j), slerp(LA[:, j], LB[:, j], w)) for j in js]
ARM = {s: [IX[f'B_{s}_{k}'] for k in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')] for s in 'LR'}
def rest(R, root):
    """One pose, laid down joint by joint until everything touches."""
    R, root = R.copy(), root.copy(); pos = lambda: fk(R[None], root[None])[0]
    def turn(j, ax, a): q = rv(np.asarray(ax) * a); R[[j] + KIDS[j]] = q @ R[[j] + KIDS[j]]
    def touch(n, tip, m, lim=1.1, at=GAP):
        j = I(n); p = pos(); d = nrm(p[I(tip)] - p[j]); ax = nrm(np.cross(d, [0, 0, 1.])); keep = R.copy()
        def f(a): R[:] = keep; turn(j, ax, a); return lowest(R, pos(), m) - at
        a = np.linspace(-lim, lim, 67); y = np.array([f(x) for x in a]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:]))
        if not len(k): b = a[np.abs(y).argmin()]; f(b); return f'{np.degrees(b):.0f} (open {1000 * np.abs(y).min():.0f} mm)'
        k = k[np.abs(a[k]).argmin()]; x = brentq(f, a[k], a[k + 1], xtol=1e-5); f(x); return round(float(np.degrees(x)), 1)
    trunk = np.isin(own, ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle']) & np.isin(PT, ['skin', 'belt']); o = {}      # the stick under his back presses up to a centimetre into the ground
    # shoulders and hips both on the floor: tilt the whole body about the side axis, then set it down
    def tilt(a): Q = R.copy(); q = rv(np.array([a, 0, 0])); X_ = fk((q @ Q)[None], root[None])[0]; return lowest(q @ Q, X_, trunk & np.isin(own, ['B_Pelvis'])) - lowest(q @ Q, X_, trunk & np.isin(own, ['B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle']))
    g = np.linspace(-.5, .5, 41); y = np.array([tilt(x) for x in g]); k = np.flatnonzero(np.sign(y[:-1]) != np.sign(y[1:])); a = brentq(tilt, g[k[np.abs(g[k]).argmin()]], g[k[np.abs(g[k]).argmin()] + 1]) if len(k) else 0.; R[:] = rv(np.array([a, 0, 0])) @ R; o['tilt'] = round(np.degrees(a), 1)
    root[2] -= lowest(R, pos(), trunk) - .0225;      # he lies on the stick
    o['neck'] = touch('Neck', 'Head', (own == 'B_Head') & np.isin(PT, ['skin', 'hair', 'band']))
    for s in 'LR': o[s + ' leg'] = touch(f'{s}_Thigh', f'{s}_Foot', is_(f'B_{s}_Calf', f'B_{s}_Foot', f'B_{s}_Toe0')); o[s + ' arm'] = touch(f'{s}_UpperArm', f'{s}_Forearm', is_(f'B_{s}_UpperArm', f'B_{s}_UpperArmTwist', f'B_{s}_Forearm')), touch(f'{s}_Forearm', f'{s}_Hand', is_(f'B_{s}_ForearmTwist')), touch(f'{s}_Hand', f'{s}_Finger2', np.char.startswith(own, f'B_{s}_Finger') | (own == f'B_{s}_Hand'))
    print('at rest (degrees turned):', o); return R, root
def death():
    t, R, root = clip('death'); soften(R, ['Spine', 'Spine1', 'Spine2'], .35); n = len(t); f = np.arange(n); _, R0, r0 = clip('stand'); L, L0 = local(R), local(R0[:1]); w0 = 1 - ss(0, 8, f); mix(L, np.repeat(L0, n, 0), range(1, len(N)), w0); L[:, 0] = slerp(L[:, 0], np.repeat(R0[:1, 0], n, 0), w0); root += w0[:, None] * (r0[0] - root[0]); R = world(L); X = fk(R, root)      # out of the standing pose
    # donor arms with straight wrists
    D_ = R.copy()
    for s in 'LR':
        q = SD[s]; Rf = D_[:, I(f'{s}_Forearm')]
        for k, w in (('ForearmTwist', .25), ('Hand', .5)): D_[:, I(f'{s}_{k}')] = Rf @ rv(np.repeat((w * q['f'] * (1 if s == 'R' else -1))[None], n, 0))
    # arms of the standing pose with the spear, carried on while he doubles up
    G, D = carry(t, R, X, .03 + .10 * ss(2, 10, f), 31. - 6 * ss(2, 10, f)); G += ss(2, 11, f)[:, None] * np.array([.05, -.05, .10]); hold('L', G, D, R, X, pin=pin()); put('R', *(lambda F: (F[3], F[4], F[0], F[1], F[2]))(free_arm(t, R, X, 0 * t, False)), R); L, LD = local(R), local(D_); mix(L, LD, ARM['L'], ss(REL - 2, REL + 7, f)); mix(L, LD, ARM['R'], ss(1, 9, f)); R = world(L); fingers('L', R, 1 - ss(REL - 1, REL + OPEN, f)); fingers('R', R, .25 * ss(3, 10, f) * (1 - ss(26, 36, f))); loose(R)
    # floor: the feet or the back carry him, never deeper
    Rr, rr = rest(R[-1], root[-1]); w = ss(23, 41, f); L, Lr = local(R), local(Rr[None]); mix(L, np.repeat(Lr, n, 0), range(1, len(N)), w); L[:, 0] = slerp(L[:, 0], np.repeat(Rr[None, 0], n, 0), w); root = root * (1 - w[:, None]) + rr * w[:, None]; R = world(L); loose(R, 'Loin'); body = np.isin(PT, ['skin', 'hair', 'band', 'bracers', 'belt'])
    for _ in range(3): X = fk(R, root); lo = np.array([lowest(R[i], X[i], body) for i in range(n)]); up = np.maximum(.001 - lo, 0); up[-6:] = 0; up = np.maximum(gaussian_filter1d(up, 1.0), up); root[:, 2] += up
    down = np.where(f < 9, np.array([lowest(R[i], fk(R[i:i + 1], root[i:i + 1])[0], body) for i in range(n)]) - .001, 0); root[:, 2] -= np.maximum(down, 0) * (1 - ss(5, 9, f)); X = fk(R, root); print('lowest mm', (1000 * np.array([lowest(R[i], X[i], body) for i in range(0, n, 3)])).round(0).astype(int).tolist())
    for i in (0, 1):                                        # twigs fold away from the floor, each frame as far as it needs, smoothly
        m = own == f'B_Twig{i}'; j = I(f'Twig{i}'); R[:, j] = R[:, PA[j]]; an, ax = np.zeros(n), np.zeros((n, 3))
        for k in range(n):
            d = nrm(R[k, j] @ (T[j] - H[j])); ax[k] = nrm(np.cross(d, [0, 0, 1.])); q = R[k].copy()
            while lowest(q, X[k], m) < GAP + .003 and an[k] < 1.6: an[k] += .02; q[j] = rv(ax[k] * an[k]) @ R[k, j]
        from scipy.ndimage import maximum_filter1d
        a_ = np.maximum(gaussian_filter1d(maximum_filter1d(an, 5), 1.5), an); R[:, j] = np.array([rv(ax[k] * a_[k]) @ R[k, j] for k in range(n)]); print('twig', i, 'folds', np.degrees(a_[::4]).round(0).astype(int).tolist())
    # the spear: with the hand, then falling freely, turning until it lies flat
    c_ = {'d|R': R, 'd|p': X}; S = np.zeros((n, 3, 4))
    for i in range(REL + 1): g, M = spear_frame(c_, 'd', i); S[i, :, :3], S[i, :, 3] = M, g
    v0 = (S[REL, :, 3] - S[REL - 2, :, 3]) / (2 * (t[1] - t[0])); M0 = S[REL, :, :3]; z = nrm(np.array([.52, .85, 0])); x = np.array([0, 0, 1.]) * (1 if M0[2, 0] >= 0 else -1); M1 = np.stack([x, np.cross(z, x), z], -1); g1 = np.array([S[REL, 0, 3] + .22, S[REL, 1, 3] - .10, 0]); DUR = .40
    for i in range(REL + 1, n):
        s = t[i] - t[REL]; u = min(s / DUR, 1); e = u * u * (3 - 2 * u); M = slerp(M0[None], M1[None], [e])[0]; g = S[REL, :, 3] * (1 - e) + g1 * e; g[2] = S[REL, 2, 3] + min(v0[2], .4) * s - 4.9 * s * s; lo = ((SV - [0, 0, HOLD]) @ M.T)[:, 2].min(); g[2] = max(g[2], .001 - lo); S[i, :, :3], S[i, :, 3] = M, g
    OUT.update({'death|t': t, 'death|R': R, 'death|p': X, 'death|S': S, 'dead|t': np.array([0, 1.0]), 'dead|R': np.repeat(R[-1:], 2, 0), 'dead|p': np.repeat(X[-1:], 2, 0), 'dead|S': np.repeat(S[-1:], 2, 0)})
if __name__ == '__main__': OUT.update(dict(np.load(P / 'work/clips.npz'))); [OUT.pop(k + '|G', None) for k in ('death', 'dead')]; death(); save('clips', OUT)
