# shared clip functions; clips.py runs this text in its own namespace (needs g, d, SRC, NM, ix, par, Bp, BR, V, W, part, PARTS, CARRY, ROLL)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def resample(R, p, src, tq):
    """Rotations (n,J,3,3) and positions at new source times."""
    return np.stack([Slerp(src, Ro.from_matrix(R[:, j]))(tq).as_matrix() for j in range(R.shape[1])], 1), np.stack([[np.interp(tq, src, p[:, j, c]) for c in range(3)] for j in range(p.shape[1])], 0).transpose(2, 0, 1)
def donor(name, warp=None, close=0, dur=None):
    """Donor clip at 30 fps. warp: [(new time, donor time), ...]; close: seconds from the last key back to the first (loops)."""
    name = SRC[name]; R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    return (*resample(R, p, t, np.clip(src, 0, t[-1])), tn)
def twist(q, axis=0):
    r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def rx(a): return Ro.from_rotvec(np.outer(a, (1, 0, 0))).as_matrix()
def fk(R, root):
    p = np.zeros((len(R), len(NM), 3))
    for i in range(len(NM)): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = np.einsum('nij,kj->nik', R.reshape(-1, 3, 3), np.eye(3)).reshape(R.shape) @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]
    return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.62, hi=.30):
    """The sword hand from the forearm and the wanted blade direction b (n,3): the hand stays in line with the forearm, the forearm rolls,
    and the wrist only tips the blade towards the fingers (38 degrees) or back (17), as a sword is held. Then the roll joint and the sword."""
    f, h, tw, sw = (ix[x] for x in ('B_R_Forearm', 'B_R_Hand', 'B_R_ForearmTwist', 'Sword')); e = R[:, f][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = np.arcsin(soft(s, lo, hi))[:, None]
    y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); Q = lambda i: R[:, i] @ BR[i].T
    a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, tw] = R[:, f] @ rx(.8 * a); R[:, sw] = R[:, h] @ BR[h].T @ BR[sw]; ROLL['R'] = (round(math.degrees(a.min())), round(math.degrees(a.max()))); return R
def wield_roll(R, w, end):
    """Blade by the forearm's roll (degrees from the thumb-up hold) instead of a direction: from the first frame's hold to `end`."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; u = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = unit(u - (u * e).sum(1)[:, None] * e); s0 = CARRY @ e[0]; p0 = CARRY - s0 * e[0]; r0 = math.atan2(np.cross(nu[0], p0) @ e[0], nu[0] @ p0); r = (r0 + (math.radians(end) - r0) * w)[:, None]
    return wield(R, np.cos(r) * nu + np.sin(r) * np.cross(e, nu) + e * (s0 * (1 - w))[:, None])
def settle(R, root, t, end=-102):
    """The death's forearm roll: the smoothest path over the whole clip (Viterbi) that keeps the sword above the floor and out of the body."""
    G = np.arange(-116, 74, 3.0); n = len(R); p = fk(R, root); pts = np.array([[0, y, 0] for y in np.linspace(.1, .68, 14)] + [[.0885, .066, 0], [-.0885, .066, 0], [0, -.1, 0]]); w0 = ss(0, .3, t); C = np.zeros((n, len(G)))
    caps = [('B_Pelvis', 'B_Neck', .19), ('B_Neck', 'B_Head', .13), ('B_L_Thigh', 'B_L_Calf', .11), ('B_R_Thigh', 'B_R_Calf', .11), ('B_L_Calf', 'B_L_Foot', .09), ('B_R_Calf', 'B_R_Foot', .09)]
    for k, r in enumerate(G):
        q = wield_roll(R.copy(), np.ones(n), r); X = np.einsum('nij,kj->nki', q[:, ix['Sword']], pts) + p[:, ix['Sword']][:, None]; C[:, k] += 4e4 * np.maximum(0, .012 - X[..., 2]).max(1) + 60 * np.maximum(0, .012 - X[..., 2]).max(1) ** .5
        for a_, b_, rad in caps:
            A, B = p[:, ix[a_]][:, None], p[:, ix[b_]][:, None]; ab = B - A; u = np.clip(((X - A) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1); C[:, k] += 6e3 * np.maximum(0, rad - np.linalg.norm(X - A - ab * u[..., None], axis=-1)).max(1)
    e = R[0, ix['B_R_Forearm']][:, 0]; u_ = R[0, ix['B_R_UpperArm']][:, 0]; nu = unit(u_ - (u_ @ e) * e); p0 = CARRY - (CARRY @ e) * e; r0 = math.degrees(math.atan2(np.cross(nu, p0) @ e, nu @ p0)); C[0] += 1e3 * np.abs(G - r0); C[-14:] += 1e3 * np.abs(G - end); D = (G[:, None] - G[None]) ** 2 * .35 + 1e4 * (np.abs(G[:, None] - G[None]) > 21); J = C[0].copy(); back = []
    for f in range(1, n): T = J[None] + D; back.append(T.argmin(1)); J = T.min(1) + C[f]
    k = [int(J.argmin())]; [k.append(int(b[k[-1]])) for b in back[::-1]]; r = gaussian_filter1d(G[k[::-1]], 1.3, mode='nearest'); r[0] = r0; print('death roll', r.round().astype(int).tolist())
    e = R[:, ix['B_R_Forearm']][:, :, 0]; u = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = unit(u - (u * e).sum(1)[:, None] * e); q = np.radians(r)[:, None]; return wield(R, np.cos(q) * nu + np.sin(q) * np.cross(e, nu) + e * ((CARRY @ e[0]) * (1 - w0))[:, None])
ARM_R = [ix[x] for x in ('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand', 'Sword')]
def swing(R, fwd=0, out=0):
    """The whole right arm about the shoulder (radians): forwards, and away from the body."""
    n = len(R); q = Ro.from_rotvec(np.c_[-np.broadcast_to(fwd, n), np.broadcast_to(out, n), np.zeros(n)]).as_matrix(); R[:, ARM_R] = np.einsum('nij,nkjl->nkil', q, R[:, ARM_R]); return R
def floor(R, root, mode, sig=1.0):
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root = root.copy()
    if mode == 'feet': root[:, 2] -= gaussian_filter1d(z, sig, mode='nearest') if sig else z
    elif mode == 'loop': root[:, 2] -= gaussian_filter1d(z, sig, mode='wrap')
    elif mode == 'low': root[:, 2] -= np.percentile(z, 4)
    return root
def blend(R, root, R0, r0, w):
    """w (n): share of the pose R0."""
    for j in range(R.shape[1]):
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
