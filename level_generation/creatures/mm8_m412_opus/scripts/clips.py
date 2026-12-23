"""Step 2d: the pirate's clips from the donor's (LoMM BANDIT): the donor's world rotations on our joints, roll spread on twist
joints, feet on the floor, hanging cloth simulated. Reads work/rig.npz, donor.npz and
donor_clips.json (which source clip is which; source names stay out of git), writes work/clips.npz (30 fps, world
matrices per joint) and prints the measurements. Run with claude_shared/gltf_venv."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import plant, corpse, calm; g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/donor.npz'); SRC = json.loads((P / 'work/donor_clips.json').read_text()); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']
dn = [str(x) for x in d['names']]; DJ = [dn.index(str(x)) if str(x) else -1 for x in g['donor']]; V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = g['part']; VH = np.c_[V, np.ones(len(V))]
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
SP, TH, CA, FO = (dn.index(x) for x in ('Bip01 Spine', 'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot')); bp = d['bind_p']; seg = lambda a, b: np.linalg.norm(bp[a] - bp[b])
leg = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']]); K = leg('L') / (seg(TH, CA) + seg(CA, FO)); print('leg ratio', round(K, 3))
SR = d[SRC['stand'] + '|R']; hz = SR[0, dn.index('Bip01 Head')][:, 2]; pitch = math.asin(hz[2]); P0 = d[SRC['stand'] + '|p'][0, SP]; print('stand head pitch deg', round(math.degrees(pitch), 1))
off = np.array([Ro.from_matrix(BR[c]).inv().as_matrix() @ np.zeros(3) for c in range(len(NM))])
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(len(NM))])
SOLE = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Boot') and 'cuff' not in n])
FOOTR = SOLE & (V[:, 0] < 0) & (W[:, ix['B_R_Foot']] + W[:, ix['B_R_Toe0']] > .9)
def fk(R, root):
    p = np.zeros((len(R), len(NM), 3))
    for i in range(len(NM)): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = np.einsum('nij,kj->nik', R.reshape(-1, 3, 3), np.eye(3)).reshape(R.shape) @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]
    return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def ry(a): return Ro.from_rotvec([0, a, 0]).as_matrix()
def pose(R, p, lean=0.0, spread=6.5, up=.13):
    n = len(R); out = np.zeros((n, len(NM), 3, 3))
    for i, k in enumerate(DJ):
        if k >= 0: out[:, i] = R[:, k]
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): out[:, ix[n_]] = out[:, ix[n_]] @ Ro.from_rotvec([0, -up * k, 0]).as_matrix()      # the donor looks down; ours looks level (radians upwards)
    lean = np.broadcast_to(lean, n) - .055                  # the donor hangs his head forward; stand up a little
    for s, k in (('L', 1), ('R', -1)):                     # wider stance, soles stay level
        for x in ('Thigh', 'Calf'): i = ix[f'B_{s}_{x}']; out[:, i] = ry(-k * math.radians(spread)) @ out[:, i]
    if True:                                               # extra bend forward (radians), growing up the spine; the head keeps half
        for i, n_ in enumerate(NM):
            f = .5 if n_ == 'B_Spine' else .55 if n_ == 'B_Head' else 1 if n_ in ('B_Spine1', 'B_Neck') or any(x in n_ for x in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else 0
            if f: out[:, i] = rx(lean * f) @ out[:, i]
    BLADE['donor'] = out[:, ix['B_R_Hand']][:, :, 1].copy()      # the blade runs along the hand's y axis
    for s in 'LR':
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); Q = lambda i: out[:, i] @ BR[i].T
        rel = lambda a, b: np.einsum('nji,njk,nkl->nil', out[:, a], Q(b) @ Q(par[b] if b != h else f).transpose(0, 2, 1), out[:, a])
        a = np.unwrap(twist(rel(u, u))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); out[:, ix[f'B_{s}_UpperArmTwist']] = out[:, u] @ rx(-.55 * a)
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', out[:, f], Q(h) @ Q(f).transpose(0, 2, 1), out[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); out[:, ix[f'B_{s}_ForearmTwist']] = out[:, f] @ rx(.8 * a); ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    sw = ix['Sword']; out[:, sw] = out[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T @ BR[sw]
    for i, n_ in enumerate(NM):
        if n_.startswith(('SashTail', 'ScarfTail')): out[:, i] = out[:, par[i]] @ BR[par[i]].T @ BR[i]
    root = (p[:, SP] - P0) * K + np.array([0, 0, 0]) + [Bp[0, 0], Bp[0, 1], K * P0[2]]
    return out, root
HIT_OUT, SASH_R, REST, CUTLASS = .15, .150, 55, corpse.cutlass()
ROLL, BLADE = {}, {}
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
CARRY = unit(np.array([-.30, -.60, .74]))                  # where the blade points at rest: ahead, up, a little out to his right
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
    """The death's forearm roll: the smoothest path over the whole clip (Viterbi) that keeps the cutlass above the floor and out of the body."""
    G = np.arange(-116, 74, 3.0); n = len(R); p = fk(R, root); pts = np.array([[0, y, 0] for y in np.linspace(.1, .75, 14)] + [[.10, .74, 0], [.158, .823, 0], [0, -.1, 0], [.05, -.05, 0], [-.06, .08, 0]]); w0 = ss(0, .3, t); C = np.zeros((n, len(G)))
    caps = [('B_Pelvis', 'B_Neck', .19), ('B_Neck', 'B_Head', .13), ('B_L_Thigh', 'B_L_Calf', .11), ('B_R_Thigh', 'B_R_Calf', .11), ('B_L_Calf', 'B_L_Foot', .09), ('B_R_Calf', 'B_R_Foot', .09)]
    for k, r in enumerate(G):
        q = wield_roll(R.copy(), np.ones(n), r); X = np.einsum('nij,kj->nki', q[:, ix['Sword']], pts) + p[:, ix['Sword']][:, None]; C[:, k] += 4e4 * np.maximum(0, .012 - X[..., 2]).max(1) + 60 * np.maximum(0, .012 - X[..., 2]).max(1) ** .5
        for a_, b_, rad in caps:
            A, B = p[:, ix[a_]][:, None], p[:, ix[b_]][:, None]; ab = B - A; u = np.clip(((X - A) * ab).sum(-1) / (ab * ab).sum(-1), 0, 1); C[:, k] += 6e3 * np.maximum(0, rad - np.linalg.norm(X - A - ab * u[..., None], axis=-1)).max(1)
    e = R[0, ix['B_R_Forearm']][:, 0]; u_ = R[0, ix['B_R_UpperArm']][:, 0]; nu = unit(u_ - (u_ @ e) * e); p0 = CARRY - (CARRY @ e) * e; r0 = math.degrees(math.atan2(np.cross(nu, p0) @ e, nu @ p0)); C[0] += 1e3 * np.abs(G - r0); C[-14:] += 1e3 * np.abs(G - end); D = (G[:, None] - G[None]) ** 2 * .35 + 1e4 * (np.abs(G[:, None] - G[None]) > 21); J = C[0].copy(); back = []
    for f in range(1, n): T = J[None] + D; back.append(T.argmin(1)); J = T.min(1) + C[f]
    k = [int(J.argmin())]; [k.append(int(b[k[-1]])) for b in back[::-1]]; r = gaussian_filter1d(G[k[::-1]], 1.3, mode='nearest'); r[0] = r0; print('death roll', r.round().astype(int).tolist())
    e = R[:, ix['B_R_Forearm']][:, :, 0]; u = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = unit(u - (u * e).sum(1)[:, None] * e); q = np.radians(r)[:, None]; return wield(R, np.cos(q) * nu + np.sin(q) * np.cross(e, nu) + e * ((CARRY @ e[0]) * (1 - w0))[:, None])
def ends(b, t, k=.15): w = (ss(0, k, t) * (1 - ss(t[-1] - k, t[-1], t)))[:, None]; return unit(CARRY * (1 - w) + b * w)      # every clip starts and ends in the standing hold
def sway(share, base=None, loop=False):
    """The carry direction plus a share of the donor's own blade movement."""
    q = BLADE['donor']; q = gaussian_filter1d(q[:-1], 1.5, axis=0, mode='wrap')[np.r_[0:len(q) - 1, 0]] if loop else gaussian_filter1d(q, 1.5, axis=0, mode='nearest'); return unit((CARRY if base is None else base) + share * (q - (q.mean(0) if loop else q[0])))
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
def hang(R, p, pre, par_name, loop, radius):
    """Verlet chain for a hanging strip: gravity, drag, stays outside the leg or back capsules. Bones keep their length."""
    ids = [i for i, n in enumerate(NM) if n.startswith(pre)]; pi = ix[par_name]; L = [np.linalg.norm(loc[i]) for i in ids[1:]]; L.append(L[-1]); n = len(R); S = 4; rep = 3 if loop else 1; order = list(range(n - 1)) * rep + [n - 1] if loop else list(range(n)); dt = 1 / 30 / S
    rest = R[:, pi] @ BR[pi].T; an = p[:, ids[0]]; tgt = [an[order[0]]]
    for l, i in zip(L, ids): tgt.append(tgt[-1] + rest[order[0]] @ (-BR[i][:, 0]) * l)
    x = np.array(tgt); xo = x.copy(); res = np.zeros((n, len(ids), 3, 3)); TR = np.zeros((n, len(ids) + 1, 3)); caps = [('B_L_Thigh', 'B_L_Calf', .098), ('B_R_Thigh', 'B_R_Calf', .098), ('B_L_Calf', 'B_L_Foot', .085), ('B_R_Calf', 'B_R_Foot', .085)] if pre == 'SashTail' else [('B_Spine1', 'B_Neck', .125), ('B_Neck', 'B_Head', .075)]
    def step(f0, f1, u, x, xo):
        a = an[f0] * (1 - u) + an[f1] * u; Q = rest[f1]; v = (x - xo) * (.90 if pre == 'SashTail' else .93); xn = x + v + np.array([0, 0, -9.8]) * dt * dt; q = a
        for k, i in enumerate(ids): xn[k + 1] += (q + Q @ (-BR[i][:, 0]) * L[k] - xn[k + 1]) * (.05 if k == 0 else .02); q = xn[k + 1]          # cloth stiffness at the knot
        xo = x.copy(); xn[0] = a
        for _ in range(6):
            for k in range(len(ids)):
                e = xn[k + 1] - xn[k]; e /= np.linalg.norm(e)
                if k:                                      # cloth bends, it does not fold back on itself: at most 32 degrees per joint
                    q = xn[k] - xn[k - 1]; q /= np.linalg.norm(q); c_ = e @ q
                    if c_ < .85: o_ = e - q * c_; e = q * .85 + o_ / (np.linalg.norm(o_) + 1e-9) * .5268
                xn[k + 1] = xn[k] + e * L[k]
            if pre == 'SashTail':                              # always in front of the thighs and of the gap between them
                fr = R[f1, pi] @ BR[pi].T @ np.array([0, -1., 0]); th = [(p[f0, ix[f'B_{s_}_Thigh']] * (1 - u) + p[f1, ix[f'B_{s_}_Thigh']] * u, p[f0, ix[f'B_{s_}_Calf']] * (1 - u) + p[f1, ix[f'B_{s_}_Calf']] * u) for s_ in 'LR']
                for k in range(1, len(ids) + 1):
                    best = -9
                    for w_ in (0, .25, .5, .75, 1):
                        A0 = th[0][0] * (1 - w_) + th[1][0] * w_; B0 = th[0][1] * (1 - w_) + th[1][1] * w_; ab = B0 - A0; s = np.clip((xn[k] - A0) @ ab / (ab @ ab), 0, 1); e = xn[k] - A0 - ab * s; lat = e - fr * (e @ fr); rr = .130 if w_ in (0, 1) else .110
                        if np.linalg.norm(lat) < rr and s < 1: best = max(best, math.sqrt(rr ** 2 - lat @ lat) - e @ fr)
                    if best > 0: xn[k] += fr * best
            for A, B, r in caps:
                pa = p[f0, ix[A]] * (1 - u) + p[f1, ix[A]] * u; pb = p[f0, ix[B]] * (1 - u) + p[f1, ix[B]] * u; ab = pb - pa
                for k in range(1, len(ids) + 1):
                    s = np.clip((xn[k] - pa) @ ab / (ab @ ab), 0, 1); e = xn[k] - pa - ab * s; l = np.linalg.norm(e)
                    if l < r: xn[k] += e / l * (r - l)
            xn[1:, 2] = np.maximum(xn[1:, 2], .012 if pre == 'SashTail' else .022)
        return xn, xo
    for _ in range(90 * S): x, xo = step(order[0], order[0], 0, x, xo)
    for c, f in enumerate(order):
        if c:
            for s in range(S): x, xo = step(order[c - 1] if order[c - 1] != n - 1 else 0, f if f or not loop else n - 1, (s + 1) / S, x, xo)
        TR[f] = x - x[0]
    TR[:] = gaussian_filter1d(TR[:-1], 1.6, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(TR, 1.6, axis=0, mode='nearest')
    if pre == 'SashTail':
        for _ in range(3):
            push = np.zeros_like(TR)
            for f in range(n):
                fr = R[f, pi] @ BR[pi].T @ np.array([0, -1., 0]); X = TR[f] + an[f]
                for s_ in 'LR':
                    A0, B0 = p[f, ix[f'B_{s_}_Thigh']], p[f, ix[f'B_{s_}_Calf']]; ab = B0 - A0; ax = ab / np.linalg.norm(ab); fn = fr - ax * (fr @ ax); fn /= np.linalg.norm(fn)      # the thigh's own front
                    side = R[f, pi] @ BR[pi].T @ np.array([-1., 0, 0])
                    for k, off_ in [(k, 0) for k in range(1, len(ids) + 1)] + [(1, .035), (1, .07), (2, .035), (2, .07), (3, .05)]:      # the short end hangs beside the long one
                        Xk = X[k] + side * off_; s = (Xk - A0) @ ab / (ab @ ab)
                        if -.1 < s < 1.12:
                            e = Xk - A0 - ab * s; la = e - fn * (e @ fn); w_ = np.linalg.norm(la); need = SASH_R * math.sqrt(max(0, 1 - (w_ / .16) ** 2)) - e @ fn
                            if need > 0 and w_ < .15: push[f, k] = np.maximum(np.abs(push[f, k]), np.abs(fn * need)) * np.sign(fn)
            TR = TR + (gaussian_filter1d(push[:-1], 1.0, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(push, 1.0, axis=0, mode='nearest')) * 1.15
    for f in range(n):
        x = TR[f]
        for k, i in enumerate(ids):
            dr = x[k + 1] - x[k]; bx = R[f, pi] @ BR[pi].T @ BR[i] if k == 0 else res[f, k - 1] @ BR[ids[k - 1]].T @ BR[i]; q, _ = Ro.align_vectors([dr / np.linalg.norm(dr)], [-bx[:, 0]]); res[f, k] = q.as_matrix() @ bx                 # least turn from the piece above, so the strip does not twist
    if loop: res[-1] = res[0]
    for k, i in enumerate(ids): R[:, i] = res[:, k]
    return R
def blend(R, root, R0, r0, w):
    """w (n): share of the pose R0."""
    for j in range(R.shape[1]):
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
CL, INFO = {}, {}
FEET = plant.Planter(g, fk); STAND = {}; PUSH = dict(Walking=(24., 7), Running=(8., 3)); STRIDE = dict(Walking=1.66, Running=3.2, Sprint=3.2)      # strides as bound in actors.yml: the planted foot runs back at exactly stride / length
def steps(name, n):
    """Contacts of every clip in frames (plant.py). A foot that has to come back to the stand takes a step there, it does not slide."""
    S = STAND; e = n - 1
    return {'Standing': dict(L=[(0, e, None)], R=[(0, e, None)]), 'Fidget': dict(L=[(0, e, S.get('L'))], R=[(0, e, S.get('R'))]), 'Look': dict(L=[(0, e, S.get('L'))], R=[(0, e, S.get('R'))]),
            'Attack': dict(L=[(0, 0, S.get('L')), (28, 37, 28, .05), (46, e, S.get('L'))], R=[(0, e, S.get('R'))]), 'Hit': dict(L=[(0, 0, S.get('L'), .05), (4, 13, 5, .045), (22, e, S.get('L'))], R=[(0, e, S.get('R'))]),
            'Death': dict(L=[(0, 6, S.get('L')), (12, e, 'free')], R=[(0, 1, S.get('R')), (4, e, 'free')]),
            'Walking': dict(L=[(24, 42, None)], R=[(8, 26, None)]), 'Running': dict(L=[(12, 18, None)], R=[(25, 32, None)]), 'Sprint': dict(L=[(7, 10, None)], R=[(15, 18, None)])}[name]
ONLY = sys.argv[1:]; wanted = lambda n: not ONLY or n in ONLY or n == 'Standing'      # clips.py Attack Hit: only these, the rest of clips.npz stays
if ONLY: CL.update({k: v for k, v in np.load(P / 'work/clips.npz').items()})
def put(name, R, root, loop=False):
    if not wanted(name): return
    R, root = FEET.apply(name, R, root, steps(name, len(R)), STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=12).get(name, plant.FADE))
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)      # head movement
    p = fk(R, root); R = hang(R, p, 'SashTail', 'B_Pelvis', loop, 0); p = fk(R, root); R = hang(R, p, 'ScarfTail', 'B_Head', loop, 0); p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p
    s = skin(R, p); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
# --- standing: the donor's pose, breathing layered on it
R, p, t = donor('stand', dur=3.0); br = np.sin(2 * math.pi * t / 3); R, root = pose(R, p, lean=.012 * br); a = rx(-.02 * br); 
for s, k in (('L', 1), ('R', -1)):
    q = Ro.from_rotvec(np.outer(.018 * br * k, (0, -1, 0))).as_matrix()
    for n_ in ('Clavicle',): R[:, ix[f'B_{s}_{n_}']] = q @ R[:, ix[f'B_{s}_{n_}']]
R = wield(R, CARRY); root = floor(R, root, 'feet', 0); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); STAND.update({k: (lambda q: (q[0], q[1], math.radians(q[2])))(FEET.log['Standing', k, 0]) for k in 'LR'})
def once(name, src, warp=None, ein=.12, eout=.2, lean=None, fl='feet', spread=6.5, dur=None, out=True):
    R, p, t = donor(src, warp, dur=dur); R, root = pose(R, p, 0.0 if lean is None else np.interp(t, *zip(*lean)), spread); root = floor(R, root, fl); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; R, root = blend(R, root, S0, s0, w)
    if fl == 'feet':
        root = floor(R, root, 'feet', .6); m = skin(R, fk(R, root), FOOTR).mean(1)[:, :2]; root[:, :2] -= gaussian_filter1d(m - m[0], .7, axis=0, mode='nearest')      # his right foot carries him: it stays where it stands
    return R, root, t
def loop(name, src, close, dur=None, fl='loop', base=None, share=.3, out=0):
    if not wanted(name): return
    R, p, t = donor(src, close=close, dur=dur); R, root = pose(R, p, spread=2.5, up=.32); R = wield(swing(R, out=out), sway(share, base, True)); c = root[:-1].mean(0); root[:, :2] -= c[:2] - s0[:2]; root = floor(R, root, fl, 1.2)
    if fl == 'low': z = gaussian_filter1d(skin(R, fk(R, root), SOLE)[..., 2].min(1), 1.0, mode='wrap'); root[:, 2] -= .55 * np.maximum(z, 0)      # lower flight
    z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += np.maximum(0, gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='wrap').max() * (z.min() < -.004) * ss(.03, 0, z) - .002)      # never through the floor
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
loop('Walking', 'walk', .05, dur=1.133); loop('Running', 'run', .033, dur=1.1, fl='low', share=.6); loop('Sprint', 'run', .033, dur=.633, fl='low', share=.6)
# attack: the arm's rise is stretched so that it does not snap, the blow keeps the donor's speed, more bend like the sprite
if wanted('Attack'):
    R, root, t = once('Attack', 'attack', [(0, 0), (.36, .20), (.62, .42), (.78, .56), (.94, .72), (1.85, 1.70)], lean=[(0, 0), (.35, -.05), (.62, -.05), (.85, .21), (1.15, .19), (1.7, 0), (1.85, 0)]); th = .52 * np.exp(-((t - .92) / .17) ** 2)      # the follow-through passes in front of the thigh
    b = BLADE['donor']; w = (ss(0, .28, t) * (1 - ss(1.35, 1.75, t)))[:, None]; R = wield(swing(R, fwd=th), gaussian_filter1d(unit(CARRY * (1 - w) + b * w), .8, axis=0, mode='nearest')); put('Attack', R, root)
if wanted('Hit'): R, root, t = once('Hit', 'hit', dur=.9); R = wield(swing(R, out=HIT_OUT * np.exp(-((t - .17) / .12) ** 2)), ends(gaussian_filter1d(sway(.55), 1.2, axis=0, mode='nearest'), t)); put('Hit', R, root)
if wanted('Fidget'): R, root, t = once('Fidget', 'fidget', dur=1.6); R = wield(R, ends(sway(.35), t)); put('Fidget', R, root)
if wanted('Look'): R, root, t = once('Look', 'look'); R = wield(R, ends(sway(.30), t)); put('Look', R, root)
if wanted('Death'):
    R, root, t = once('Death', 'death', fl='none', out=False); R = wield_roll(R, ss(.05, 1.0, t), -102)      # the forearm rolls palm up once as he falls and stays there
    z = skin(R, fk(R, root))[..., 2].min(1); f = skin(R, fk(R, root), SOLE)[..., 2].min(1); k = ss(.0, .25, t); root[:, 2] -= gaussian_filter1d(np.where(z < .004, z - .004, 0), 1) ; root[:, 2] -= .6 * gaussian_filter1d(np.maximum(skin(R, fk(R, root))[..., 2].min(1), 0), 1.5)      # knocked over, not thrown
    z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(z, 1.0) * ss(1.0, 1.4, t); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += np.maximum(0, .002 - z); R = settle(R, root, t)
    D, d0 = corpse.rest(g, fk, R[REST], root[REST], math.radians(-45)); R, root = blend(R, root, D, d0, ss(37.5, 49.5, np.arange(len(R)))); sw = ix['Sword']; still = ~np.char.startswith(np.array(PARTS)[part], 'Tail') & ~np.char.startswith(np.array(PARTS)[part], 'Scarf_tail')
    p = fk(R, root); z = np.minimum(skin(R, p, still)[..., 2].min(1), np.einsum('nj,vj->nv', R[:, sw][:, 2], CUTLASS).min(1) + p[:, sw, 2]); up = np.maximum(0, .0015 - z); up = np.maximum(gaussian_filter1d(maximum_filter1d(up, 3), 1.0), up); up[-10:] = 0; root[:, 2] += up; print('death lifted mm', (up * 1000).round().astype(int).tolist()); put('Death', R, root)      # from the impact on he settles into a pose that lies on the floor
n = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
# stride: speed of the planted sole
for c in (x for x in ('Walking', 'Running', 'Sprint') if x in INFO):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); y = s[np.arange(len(s)), i[z.argmin(1)], 1]; k = (lo[:-1] < (.012 if c == 'Walking' else .035)) & (lo[1:] < (.012 if c == 'Walking' else .035)); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((k.mean().round(2), np.median(vy[k]).round(3) if k.any() else None))
    T = (len(s) - 1) / 30; INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * T, 3)
for c in (x for x in ('Attack', 'Hit', 'Fidget', 'Look') if x in INFO):              # does a planted foot slide?
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; q = s[:, i]; low = q[..., 2].min(1) < .010; m = q.mean(1)[:, :2]; o[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]; print('feet', FEET.log)
