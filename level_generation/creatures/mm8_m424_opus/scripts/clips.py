"""Step 2d: the clips. Donor world rotations (all donors use the 3ds Biped axes) on our joints, roll spread on twist joints, feet held by leg IK,
hair simulated, skirt quarters driven by the thighs, the dagger tossed in the fidget. Reads work/rig.npz, donor.npz and grip.json, writes
work/clips.npz (30 fps, world matrices per joint) and prints the measurements. Run with claude_shared/gltf_venv."""
import json, math, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/donor.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']
dn = [str(x) for x in d['names']]; DJ = [dn.index(str(x)) if str(x) else -1 for x in g['donor']]; V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = g['part']; VH = np.c_[V, np.ones(len(V))]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def resample(R, p, src, tq):
    """Rotations (n,J,3,3) and positions at new source times."""
    return np.stack([Slerp(src, Ro.from_matrix(R[:, j]))(tq).as_matrix() for j in range(R.shape[1])], 1), np.stack([[np.interp(tq, src, p[:, j, c]) for c in range(3)] for j in range(p.shape[1])], 0).transpose(2, 0, 1)
def donor(name, warp=None, close=0, dur=None):
    """Donor clip at 30 fps. warp: [(new time, donor time), ...]; close: seconds from the last key back to the first (loops)."""
    R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']
    RIGN[0] = name.rsplit('/', 1)[0]
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    return (*resample(R, p, t, np.clip(src, 0, t[-1])), tn)
RIGN = [None]
def twist(q, axis=0):
    r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def rx(a): return Ro.from_rotvec(np.outer(a, (1, 0, 0))).as_matrix()
SP, TH, CA, FO = (dn.index(x) for x in ('Bip01 Spine', 'Bip01 L Thigh', 'Bip01 L Calf', 'Bip01 L Foot'))
leg = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']])
RIG = {}
import json; DCLIP = json.loads((P / 'work/donor_clips.json').read_text())      # the donors' own clip names, kept out of git: attack, hit, death, stands
for rg, st in DCLIP['stands']:
    bp = d[rg + '|bind_p']; k_ = leg('L') / (np.linalg.norm(bp[TH] - bp[CA]) + np.linalg.norm(bp[CA] - bp[FO])); SR = d[f'{rg}/{st}|R']; pt = math.asin(SR[0, dn.index('Bip01 Head')][2, 2]); RIG[rg] = (k_, d[f'{rg}/{st}|p'][0, SP], .03 - pt); print(rg, 'leg ratio', round(k_, 3), 'stand head pitch', round(math.degrees(pt), 1), 'chest', d[f'{rg}/{st}|R'][0, dn.index('Bip01 Spine2')][:, 2].round(2))
off = np.array([Ro.from_matrix(BR[c]).inv().as_matrix() @ np.zeros(3) for c in range(len(NM))])
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(len(NM))])
SOLE = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith("Boot") and "cuff" not in n]); FLAT = V[SOLE][:, 2] < .035
FOOTR = SOLE & (V[:, 0] < 0) & (W[:, ix['B_R_Foot']] + W[:, ix['B_R_Toe0']] > .9)
def fk(R, root):
    p = np.zeros((len(R), len(NM), 3))
    for i in range(len(NM)): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = np.einsum('nij,kj->nik', R.reshape(-1, 3, 3), np.eye(3)).reshape(R.shape) @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]
    return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def ry(a): return Ro.from_rotvec([0, a, 0]).as_matrix()
def pose(R, p, lean=0.0, spread=-3.0, up=0.0):
    K, P0, u0 = RIG[RIGN[0]]; up = up + u0
    n = len(R); out = np.zeros((n, len(NM), 3, 3))
    for i, k in enumerate(DJ):
        if k >= 0: out[:, i] = R[:, k]
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): out[:, ix[n_]] = out[:, ix[n_]] @ Ro.from_rotvec([0, -up * k, 0]).as_matrix()      # the donor looks down; ours looks level (radians upwards)
    lean = np.broadcast_to(lean, n)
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
    sw = ix['Dagger']; out[:, sw] = out[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T @ BR[sw]
    follow(out)
    root = (p[:, SP] - P0) * K + np.array([0, 0, 0]) + [Bp[0, 0], Bp[0, 1], K * P0[2]]
    return out, root
GRIPJ = json.loads((P / 'work/grip.json').read_text()); FING = [i for i, n in enumerate(NM) if 'Finger' in n]; OPENQ = {i: Ro.from_matrix(np.array(GRIPJ['open'][f"finger{int(NM[i].split('Finger')[1][0]) + 1}-{int(NM[i].split('Finger')[1][1:] or 0) + 1}.R"])).as_rotvec() for i in FING if '_R_' in NM[i]}
CLOSE = json.loads((P / 'work/grip_close.json').read_text())['turn'] if (P / 'work/grip_close.json').exists() else {}; CLOSEQ = {i: np.array(CLOSE.get(NM[i], (0, 0, 0))) for i in FING if '_R_' in NM[i]}      # the fingers closed round the grip (grip_fit.py)
_h, _y = BR[ix['B_R_Hand']], BR[ix['Dagger']][:, 1]; _x = _h[:, 0] - _y * (_y @ _h[:, 0]); _x /= np.linalg.norm(_x); HELD = np.c_[_x, _y, np.cross(_x, _y)].T @ _h      # the hand seen from the blade: the grip lies a little across the palm
def follow(R, opened=None):
    """Fingers, skirt and hair keep their place on the parent; opened (n): how far the right hand opens from the fist (0 to 1)."""
    for i, n_ in enumerate(NM):
        if i in FING:
            h = ix[f'B_{n_[2]}_Hand']; Q = R[:, h] @ BR[h].T
            if '_R_' in n_: o_ = np.zeros(len(R)) if opened is None else np.asarray(opened); Q = Q @ Ro.from_rotvec(np.outer(o_, OPENQ[i]) + np.outer(1 - o_, CLOSEQ[i])).as_matrix()
            R[:, i] = Q @ BR[i]
        elif n_.startswith(('Skirt', 'Hair')): R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
    return R
def skirt(R, loop):
    """Each quarter of the skirt is pushed by its thigh: the front ones forwards, the back ones backwards, all outwards."""
    Qp = R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T
    for t, k in (('L', 1), ('R', -1)):
        d_ = np.einsum('nji,nj->ni', Qp, -R[:, ix[f'B_{t}_Thigh']][:, :, 0]); d0 = -BR[ix[f'B_{t}_Thigh']][:, 0]; fw = np.arctan2(-d_[:, 1], np.maximum(-d_[:, 2], .05)) - math.atan2(-d0[1], -d0[2]); ou = np.arcsin(np.clip(k * d_[:, 0], -1, 1)) - math.asin(k * d0[0]); sm = lambda x: gaussian_filter1d(x[:-1], 1.0, mode='wrap')[np.r_[0:len(x) - 1, 0]] if loop else gaussian_filter1d(x, 1.0, mode='nearest')
        for q, a in (('F', .96 * np.logaddexp(0, fw * 14) / 14), ('B', -.90 * np.logaddexp(0, -fw * 14) / 14)):
            i = ix[f'Skirt{q}{t}']; e = Ro.from_rotvec(np.c_[-sm(a), np.zeros(len(R)), np.zeros(len(R))]) ; o_ = Ro.from_rotvec(np.outer(-k * sm(np.maximum(ou, 0)) * .8, (0, 1, 0))); R[:, i] = Qp @ (o_ * e).as_matrix() @ BR[i]
    return R
def align(a, b):
    """Least rotation from unit vectors a to b (n,3)."""
    c = np.cross(a, b); s_ = np.linalg.norm(c, axis=1); an = np.arctan2(s_, (a * b).sum(1)); return Ro.from_rotvec(c / np.maximum(s_, 1e-9)[:, None] * an[:, None]).as_matrix()
def ik(R, root, chain_, target, carry=()):
    """Two-bone IK: joints chain_ = (upper, lower, end) keep their bend plane, the end joint reaches target (n,3). carry: joints that turn with the upper or lower bone."""
    p = fk(R, root); A, B_, C_ = (p[:, ix[x]] for x in chain_); u, v = B_ - A, C_ - B_; L1, L2 = np.linalg.norm(u[0]), np.linalg.norm(v[0]); n = np.cross(u, v); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; T = target - A; D_ = np.linalg.norm(T, axis=1); dd = np.clip(D_, .1, (L1 + L2) * .9995); T = T / D_[:, None]
    q = align(unit(C_ - A), T); n = np.einsum('nij,nj->ni', q, n); al = np.arccos(np.clip((L1 ** 2 + dd ** 2 - L2 ** 2) / (2 * L1 * dd), -1, 1)); nu_ = np.einsum('nij,nj->ni', Ro.from_rotvec(-n * al[:, None]).as_matrix(), T); nv = unit(T * dd[:, None] - nu_ * L1)
    Q1 = align(np.einsum('nij,nj->ni', q, unit(u)), nu_) @ q; Q2 = align(np.einsum('nij,nj->ni', q, unit(v)), nv) @ q
    for x in (chain_[0], *[c for c, w in carry if w == 0]): R[:, ix[x]] = Q1 @ R[:, ix[x]]
    for x in (chain_[1], *[c for c, w in carry if w == 1]): R[:, ix[x]] = Q2 @ R[:, ix[x]]
    return R
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
ROLL, BLADE = {}, {}
OUT_, TURNS = .06, 2
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
CARRY = unit(np.array([-.12, -.62, .78]))                  # where the blade points at rest: up and ahead, ready, as in the sprite
LEVEL = unit(np.array([-.20, -.94, -.07]))                 # and while he walks or runs: level beside the thigh
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.47, hi=.30):
    """The sword hand from the forearm and the wanted blade direction b (n,3): the hand stays in line with the forearm, the forearm rolls,
    and the wrist only tips the blade towards the fingers (28 degrees) or back (17), as a sword is held. Then the roll joint and the sword."""
    f, h, tw, sw = (ix[x] for x in ('B_R_Forearm', 'B_R_Hand', 'B_R_ForearmTwist', 'Dagger')); e = R[:, f][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = np.arcsin(soft(s, lo, hi))[:, None]
    y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1) @ HELD; Q = lambda i: R[:, i] @ BR[i].T
    a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, tw] = R[:, f] @ rx(.8 * a); R[:, sw] = R[:, h] @ BR[h].T @ BR[sw]; ROLL['R'] = (round(math.degrees(a.min())), round(math.degrees(a.max()))); return R
def hold(R): return np.einsum('nij,j->ni', R[:, ix['B_R_Forearm']], R[0, ix['B_R_Forearm']].T @ CARRY)      # the blade keeps the standing hold on the forearm
def swivel(R, root, a):
    """The right elbow turns about the line from shoulder to hand (radians, positive: elbow down and in); the hand stays where it is."""
    p = fk(R, root); ax = unit(p[:, ix['B_R_Hand']] - p[:, ix['B_R_UpperArm']]); q = Ro.from_rotvec(ax * np.asarray(a)[:, None]).as_matrix()
    for x in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist'): R[:, ix['B_R_' + x]] = q @ R[:, ix['B_R_' + x]]
    e = fk(R, root)[:, ix['B_R_Forearm'], 2] - p[:, ix['B_R_Forearm'], 2]; print('elbow moves down by mm', (-e * 1000).round().astype(int).tolist()[::3]); return R
def cut_blade(R, root, t, T0, T1, tilt=.30, lean=.47):
    """Blade of a level cut: between T0 and T1 the edge leads (the blade trails the hand, a little raised, thumb side back); before and
    after, the forearm rolls smoothly from and to the standing hold. Everything is an angle about the forearm, so nothing can flip."""
    f = ix['B_R_Forearm']; F = R[:, f]; e = F[:, :, 0]; p = fk(R, root); h = gaussian_filter1d(p[:, ix['B_R_Hand']] - .15 * e, 1.0, axis=0, mode='nearest'); v = unit(np.gradient(h, axis=0) + 1e-9)
    want = -v + np.array([0, 0, tilt]); pr = unit(want - (want * e).sum(1)[:, None] * e); a = np.unwrap(np.arctan2((pr * F[:, :, 2]).sum(1), (pr * F[:, :, 1]).sum(1))); c = F[0].T @ CARRY; a0 = math.atan2(c[2], c[1]); m = (t >= T0) & (t <= T1); a -= 2 * math.pi * round((a[m].mean() - a0) / 2 / math.pi)
    s0 = c[0]; tk = np.r_[0, .10, t[m], t[-1] - .10, t[-1]]; ak = np.r_[a0, a0, a[m], a0, a0]; from scipy.interpolate import PchipInterpolator as PI
    A = gaussian_filter1d(PI(tk, ak)(t), 1.2, mode='nearest'); S = gaussian_filter1d(PI([0, .10, T0, T1, t[-1] - .10, t[-1]], [s0, s0, -lean, -lean, s0, s0])(t), 1.0, mode='nearest'); print('cut roll', np.degrees(a0).round(), np.degrees(A).round().astype(int).tolist())
    q = np.sqrt(1 - S ** 2)[:, None]; return q * (np.cos(A)[:, None] * F[:, :, 1] + np.sin(A)[:, None] * F[:, :, 2]) + S[:, None] * e
def wield_roll(R, w, end):
    """Blade by the forearm's roll (degrees from the thumb-up hold) instead of a direction: from the first frame's hold to `end`."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; u = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = unit(u - (u * e).sum(1)[:, None] * e); s0 = CARRY @ e[0]; p0 = CARRY - s0 * e[0]; r0 = math.atan2(np.cross(nu[0], p0) @ e[0], nu[0] @ p0); r = (r0 + (math.radians(end) - r0) * w)[:, None]
    return wield(R, np.cos(r) * nu + np.sin(r) * np.cross(e, nu) + e * (s0 * (1 - w))[:, None])
def settle(R, root, t, end=-102):
    """The death's forearm roll: the smoothest path over the whole clip (Viterbi) that keeps the cutlass above the floor and out of the body."""
    G = np.arange(-116, 74, 3.0); n = len(R); p = fk(R, root); pts = np.array([[0, y, 0] for y in np.linspace(.06, .375, 9)] + [[.059, .066, 0], [-.059, .066, 0], [0, -.072, 0]]); w0 = ss(0, .3, t); C = np.zeros((n, len(G)))
    caps = [('B_Pelvis', 'B_Neck', .19), ('B_Neck', 'B_Head', .13), ('B_L_Thigh', 'B_L_Calf', .11), ('B_R_Thigh', 'B_R_Calf', .11), ('B_L_Calf', 'B_L_Foot', .09), ('B_R_Calf', 'B_R_Foot', .09)]
    for k, r in enumerate(G):
        q = wield_roll(R.copy(), np.ones(n), r); X = np.einsum('nij,kj->nki', q[:, ix['Dagger']], pts) + p[:, ix['Dagger']][:, None]; C[:, k] += 4e4 * np.maximum(0, .012 - X[..., 2]).max(1) + 60 * np.maximum(0, .012 - X[..., 2]).max(1) ** .5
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
ARM_R = [ix[x] for x in ('B_R_UpperArm', 'B_R_UpperArmTwist', 'B_R_Forearm', 'B_R_ForearmTwist', 'B_R_Hand', 'Dagger')]
def swing(R, fwd=0, out=0):
    """The whole right arm about the shoulder (radians): forwards, and away from the body."""
    n = len(R); q = Ro.from_rotvec(np.c_[-np.broadcast_to(fwd, n), np.broadcast_to(out, n), np.zeros(n)]).as_matrix(); R[:, ARM_R] = np.einsum('nij,nkjl->nkil', q, R[:, ARM_R]); return R
def floor(R, root, mode, sig=1.0):
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root = root.copy()
    if mode == 'feet': root[:, 2] -= gaussian_filter1d(z, sig, mode='nearest') if sig else z
    elif mode == 'loop': root[:, 2] -= gaussian_filter1d(z, sig, mode='wrap')
    elif mode == 'low': root[:, 2] -= np.percentile(z, 4)
    return root
from scipy.interpolate import LinearNDInterpolator
BACK = np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Vest', 'Lapel', 'Collar')]) & (V[:, 1] > -.02) & (V[:, 2] > 1.2); GX, GZ = np.linspace(-.2, .2, 41), np.linspace(1.22, 1.58, 37)
SURF = np.nan_to_num(LinearNDInterpolator(V[BACK][:, [0, 2]], V[BACK][:, 1])(*np.meshgrid(GX, GZ)), nan=-1.0)      # the back of vest and collar in the rest pose: y over (x, z)
def surf(x, z): i, k = np.clip((z - 1.22) / .01, 0, 35.99), np.clip((x + .2) / .01, 0, 39.99); a, b = int(i), int(k); u, w = i - a, k - b; return SURF[a, b] * (1 - u) * (1 - w) + SURF[a + 1, b] * u * (1 - w) + SURF[a, b + 1] * (1 - u) * w + SURF[a + 1, b + 1] * u * w
def hang(R, p, pre, loop):
    """Verlet chain for a hanging part of the hair: gravity, drag, its own set, stays outside neck, shoulders and back. Bones keep their length."""
    ids = [i for i, n in enumerate(NM) if n.startswith(pre)]; pi = ix['B_Head']; L = [np.linalg.norm(loc[i]) for i in ids[1:]]; L.append(L[-1]); n = len(R); S = 4; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); dt = 1 / 30 / S
    rest = R[:, pi] @ BR[pi].T; an = p[:, ids[0]]; c0 = [Bp[ids[0]]]
    for l, i in zip(L, ids): c0.append(c0[-1] - BR[i][:, 0] * l)
    c0 = np.array(c0); caps = []
    for A, B, r in (('B_Spine1', 'B_Neck', .16), ('B_Neck', 'B_Head', .10), ('B_L_Clavicle', 'B_L_UpperArm', .10), ('B_R_Clavicle', 'B_R_UpperArm', .10)):
        a_, b_ = Bp[ix[A]], Bp[ix[B]]; q = [np.linalg.norm(x - a_ - (b_ - a_) * np.clip((x - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1)) for x in c0[1:]]; caps.append((ix[A], ix[B], [min(r, x - .003) for x in q]))
    SP1 = ix['B_Spine1']; QS = R[:, SP1] @ BR[SP1].T; clear = [x[1] - surf(x[0], x[2]) - .001 for x in c0[1:]]
    tg = lambda f: an[f] + (c0 - c0[0]) @ rest[f].T; x = tg(order[0]); xo = x.copy(); res = np.zeros((n, len(ids), 3, 3)); TR = np.zeros((n, len(ids) + 1, 3)); G = np.array([0, 0, -9.8])
    def step(f0, f1, u, x, xo):
        a = an[f0] * (1 - u) + an[f1] * u; goal = tg(f0) * (1 - u) + tg(f1) * u; g_ = G - (rest[f1] @ G) * 1.0 if True else G; xn = x + (x - xo) * .88 + g_ * dt * dt
        for k in range(len(ids)): xn[k + 1] += (goal[k + 1] - xn[k + 1]) * (.085, .050, .032)[k]                 # the hair keeps its set
        xo = x.copy(); xn[0] = a
        for _ in range(6):
            for k in range(len(ids)): e = xn[k + 1] - xn[k]; xn[k + 1] = xn[k] + e / np.linalg.norm(e) * L[k]
            for A, B, rr in caps:
                pa = p[f0, A] * (1 - u) + p[f1, A] * u; ab = p[f0, B] * (1 - u) + p[f1, B] * u - pa
                for k, r in enumerate(rr, 1):
                    e = xn[k] - pa - ab * np.clip((xn[k] - pa) @ ab / (ab @ ab), 0, 1); l = np.linalg.norm(e)
                    if l < r: xn[k] += e / l * (r - l)
            ps, Qs = p[f0, SP1] * (1 - u) + p[f1, SP1] * u, QS[f1] if u > .5 else QS[f0]
            for k in range(1, len(xn)):                    # outside the back of vest and collar, as far as it lies there at rest
                q = (xn[k] - ps) @ Qs + Bp[SP1]; e = surf(q[0], q[2]) + min(clear[k - 1], .06) - q[1]
                if 0 < e < .5 and abs(q[0]) < .2 and q[2] < 1.58: xn[k] += Qs[:, 1] * e
            xn[1:, 2] = np.maximum(xn[1:, 2], .020)
        return xn, xo
    for _ in range(60 * S): x, xo = step(order[0], order[0], 0, x, xo)
    for c, f in enumerate(order):
        if c:
            for s in range(S): x, xo = step(order[c - 1] if order[c - 1] != n - 1 else 0, f, (s + 1) / S, x, xo)
        TR[f] = x - x[0]
    TR = gaussian_filter1d(TR[:-1], 1.2, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(TR, 1.2, axis=0, mode='nearest')
    if not loop and RETURN[0]: w = ss(.25, 0, np.arange(n)[::-1] / 30)[:, None, None]; w0 = ss(.2, 0, np.arange(n) / 30)[:, None, None]; TR = TR * (1 - w) + STANDTR[pre] * w; TR = TR * (1 - w0) + STANDTR[pre] * w0
    if pre not in STANDTR: STANDTR[pre] = TR[0].copy()
    for f in range(n):
        for k, i in enumerate(ids): dr = TR[f, k + 1] - TR[f, k]; bx = rest[f] @ BR[i] if k == 0 else res[f, k - 1] @ BR[ids[k - 1]].T @ BR[i]; q, _ = Ro.align_vectors([dr / np.linalg.norm(dr)], [-bx[:, 0]]); res[f, k] = q.as_matrix() @ bx
    if loop: res[-1] = res[0]
    for k, i in enumerate(ids): R[:, i] = res[:, k]
    return R
from scipy.spatial import cKDTree
FACE = g['f']; FPART = np.array(PARTS)[part[FACE[:, 0]]]; HAIRP = [i for i, n in enumerate(NM) if n.startswith('Hair')]
def samples(sel, m):
    """Points spread over chosen triangles: (triangle, weights), m rows per side."""
    b = np.array([(i, k, m - i - k) for i in range(m + 1) for k in range(m + 1 - i)]) / m; t = np.nonzero(sel)[0]; return np.repeat(t, len(b)), np.tile(b, (len(t), 1))
def cloth_sel():
    c = V[FACE].mean(1); n = np.cross(V[FACE[:, 1]] - V[FACE[:, 0]], V[FACE[:, 2]] - V[FACE[:, 0]]); o = c - np.c_[c[:, 0] * .5, np.full(len(c), -.02), c[:, 2] - .08]; return np.isin(FPART, ('Vest', 'Lapel', 'Collar')) & (c[:, 2] > 1.34) & (c[:, 1] > -.10) & ((n * o).sum(1) > 0)
CT_, CB_ = samples(cloth_sel(), 5); HT_, HB_ = samples((FPART == 'Hair') & (V[FACE].mean(1)[:, 2] < 1.60), 3); HV_ = np.unique(FACE[HT_]); CV_ = np.unique(FACE[CT_]); HMAP = np.zeros(len(V), int); HMAP[HV_] = np.arange(len(HV_)); CMAP = np.zeros(len(V), int); CMAP[CV_] = np.arange(len(CV_)); HWT = np.einsum('sc,scj->sj', HB_, W[FACE[HT_]][:, :, HAIRP])
def tri_pts(X, MAP, T, B): q = X[MAP[FACE[T]]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return np.einsum('sc,scd->sd', B, q), n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def lie(R, p, loop, gap=.004, its=24):
    """The hair's real surface stays outside the moving collar and vest: where it would dip in, the chains are lifted, evenly over time."""
    n = len(R); ch = [[NM.index(f'Hair{c}{i}') for i in (1, 2, 3)] for c in 'LBR']; ext = np.zeros((n, 3, 3, 3)); base = R.copy(); X = [tri_pts(skin(R[f:f + 1], p[f:f + 1], CV_)[0], CMAP, CT_, CB_) for f in range(n)]; TREE = [cKDTree(c) for c, _ in X]; worst = []; best = [9, ext.copy()]; STEP = 1.
    def build(e):
        Q = base.copy()
        for a, ids in enumerate(ch):
            acc = np.repeat(np.eye(3)[None], n, 0)
            for k, i in enumerate(ids): acc = Ro.from_rotvec(e[:, a, k]).as_matrix() @ acc; Q[:, i] = acc @ base[:, i]
        return Q
    for it in range(its):
        Q = build(ext); pq = p.copy(); w = []
        for ids in ch:
            for a, b in zip(ids, ids[1:]): pq[:, b] = pq[:, a] + np.einsum('nij,j->ni', Q[:, a], loc[b])
        add = np.zeros_like(ext)
        for f in range(n):
            H, _ = tri_pts(skin(Q[f:f + 1], pq[f:f + 1], HV_)[0], HMAP, HT_, HB_); C, N = X[f]; d, j = TREE[f].query(H, distance_upper_bound=.045); ok = np.isfinite(d); s = np.full(len(H), 1.); s[ok] = ((H[ok] - C[j[ok]]) * N[j[ok]]).sum(1); lat = np.full(len(H), 1.); lat[ok] = np.sqrt(np.maximum(d[ok] ** 2 - s[ok] ** 2, 0)); bad = np.nonzero((s < gap) & (lat < .010))[0]; w.append(max(0, float((gap - s[bad]).max())) if len(bad) else 0)
            if it == its - 1 and w[-1] > .002: k = bad[np.argmin(s[bad])]; q = CT_[j[k]]; print('  left', f, 'mm', round(1000 * s[k], 1), 'hair', H[k].round(3).tolist(), dict(zip([NM[i] for i in HAIRP], HWT[k].round(1))), FPART[q], 'normal', N[j[k]].round(2).tolist(), 'n', len(bad))
            for a, ids in enumerate(ch):
                for k, i in enumerate(ids):
                    c = HWT[bad][:, HAIRP.index(i)]; m = c > .25
                    if not m.any(): continue
                    b = bad[m]; push = (gap - s[b]); top = b[np.argsort(-push)[:12]]; r = H[top] - pq[f, i]; F = N[j[top]] * (gap - s[top])[:, None]; tq = np.cross(r, F) / np.maximum((r * r).sum(1), .02 ** 2)[:, None]; m_ = tq[np.argmax(np.linalg.norm(tq, axis=1))]; add[f, a, k] += (.5 * m_ + .5 * tq.mean(0)) * (.55 if k == 0 else .75) * STEP
        worst.append(max(w)); cost = sum(x for x in w if x > .0035) + (1 if not loop and RETURN[0] and it == 0 else 0)
        if cost < best[0] or it == its - 11: best = [cost, ext.copy()]
        elif it > its - 11: STEP *= .88
        if worst[-1] < .0004: break
        ext = ext + add; an = np.linalg.norm(ext, axis=-1, keepdims=True); ext = ext * np.minimum(1, .60 / np.maximum(an, 1e-9))
        if it < its - 10: ext = gaussian_filter1d(ext[:-1], .8, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(ext, .8, axis=0, mode='nearest')
        if not loop and RETURN[0]: ext[0] = STANDX[0]; ext[-1] = STANDX[0]
    ext = best[1]; print('  kept: sum of dips mm', round(1000 * best[0], 1))
    if not STANDX: STANDX.append(ext[0].copy())
    if loop: ext[-1] = ext[0]
    print('hair on the cloth: dips mm', [round(1000 * x, 1) for x in worst], 'lift at most deg', round(math.degrees(np.linalg.norm(ext, axis=-1).max()))); return build(ext)
sys.path.insert(0, str(P / 'scripts')); from hair_fit import fit
STANDX = []
SKT, SKB = samples((FPART == 'Skirt_front') | (FPART == 'Skirt_back'), 5); _c = V[FACE[SKT]].mean(1); _n = np.cross(V[FACE[SKT, 1]] - V[FACE[SKT, 0]], V[FACE[SKT, 2]] - V[FACE[SKT, 0]]); _k = (_n * (_c - [0, -.022, 0]) * [1, 1, 0]).sum(1) < 0; SKT, SKB = SKT[_k], SKB[_k]      # the skirt's inside
LGT, LGB = samples(np.isin(FPART, ('Trousers', 'Pocket', 'Pocket_flap')) & (V[FACE].mean(1)[:, 2] > .74) & (V[FACE].mean(1)[:, 2] < .99), 3); SKV, LGV = np.unique(FACE[SKT]), np.unique(FACE[LGT]); SMAP, LMAP = np.zeros(len(V), int), np.zeros(len(V), int); SMAP[SKV] = np.arange(len(SKV)); LMAP[LGV] = np.arange(len(LGV))
def room(R, p, loop, gap=.004, its=12):
    """The thighs stay inside the skirt: a quarter they would cut swings further out."""
    n = len(R); q4 = [('F', 'L'), ('F', 'R'), ('B', 'L'), ('B', 'R')]; ids = [ix[f'Skirt{a}{b}'] for a, b in q4]; ext = np.zeros((n, 4, 3)); base = R.copy(); L = np.stack([skin(R[f:f + 1], p[f:f + 1], LGV)[0] for f in range(n)]); worst = []; hem = .15
    for it in range(its):
        Q = base.copy()
        for k, i in enumerate(ids): Q[:, i] = Ro.from_rotvec(ext[:, k]).as_matrix() @ base[:, i]
        add = np.zeros_like(ext); w = []
        for f in range(n):
            C, N = tri_pts(skin(Q[f:f + 1], p[f:f + 1], SKV)[0], SMAP, SKT, SKB); H, _ = tri_pts(L[f], LMAP, LGT, LGB); d, j = cKDTree(C).query(H, distance_upper_bound=.05); ok = np.isfinite(d); s = np.full(len(H), 1.); s[ok] = ((H[ok] - C[j[ok]]) * N[j[ok]]).sum(1); lat = np.full(len(H), 1.); lat[ok] = np.sqrt(np.maximum(d[ok] ** 2 - s[ok] ** 2, 0)); bad = np.nonzero((s < gap) & (lat < .008))[0]; w.append(max(0, float((gap - s[bad]).max())) if len(bad) else 0)
            if not len(bad): continue
            Wq = np.einsum('sc,scj->sj', SKB[j[bad]], W[FACE[SKT[j[bad]]]][:, :, ids])
            for k, i in enumerate(ids):
                m = Wq[:, k] > .2
                if not m.any(): continue
                b = bad[m]; t = b[np.argsort(-(gap - s[b]))[:12]]; r = C[j[t]] - p[f, i]; F = -N[j[t]] * (gap - s[t])[:, None]; tq = np.cross(r, F) / np.maximum((r * r).sum(1), .05 ** 2)[:, None]; add[f, k] += tq[np.argmax(np.linalg.norm(tq, axis=1))] * .8
        worst.append(max(w))
        if worst[-1] < .0015: break
        ext = ext + add; an = np.linalg.norm(ext, axis=-1, keepdims=True); ext = ext * np.minimum(1, .6 / np.maximum(an, 1e-9))
        if it < its - 5: ext = gaussian_filter1d(ext[:-1], .8, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(ext, .8, axis=0, mode='nearest')
        if not loop and RETURN[0]: ext[0] = SKIRT0[0]; ext[-1] = SKIRT0[0]
    if not SKIRT0: SKIRT0.append(ext[0].copy())
    if loop: ext[-1] = ext[0]
    print('thighs in the skirt: mm', [round(1000 * x, 1) for x in worst], 'swing at most deg', round(math.degrees(np.linalg.norm(ext, axis=-1).max())))
    for k, i in enumerate(ids): base[:, i] = Ro.from_rotvec(ext[:, k]).as_matrix() @ base[:, i]
    return base
SKIRT0 = []
STANDTR, RETURN = {}, [False]
def blend(R, root, R0, r0, w):
    """w (n): share of the pose R0."""
    for j in range(R.shape[1]):
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
CL, INFO = {}, {}
def kept(R):
    """The hair of the accepted Death (2026-12-23), carried by the head: lie() lands elsewhere (3 to 17 crossing triangles) after any small change of the mesh. Delete death_hair.npz and call lie() if head, collar or fall change."""
    d = np.load(Path(__file__).with_name('death_hair.npz')); R = R.copy(); R[:, [NM.index(str(x)) for x in d['names']]] = np.einsum('nij,nkjl->nkil', R[:, ix['B_Head']], d['Q']); return R
def put(name, R, root, loop=False, opened=None, fly=None, back=False):
    """fly: (mask, positions, rotations) of the dagger while it is out of the hand."""
    RETURN[0] = back; f_, h_ = ix['B_L_Forearm'], ix['B_L_Hand']; q = np.einsum('nji,njk->nik', R[:, f_], R[:, h_]); ax = np.cross(np.broadcast_to([1.0, 0, 0], q[:, :, 0].shape), q[:, :, 0]); an = np.arctan2(np.linalg.norm(ax, axis=1), q[:, 0, 0]); ex = an - np.minimum(an, np.where(an > .30, .30 + .16 * np.tanh((an - .30) / .16), an))
    R[:, h_] = R[:, f_] @ Ro.from_rotvec(-unit(ax + 1e-12) * ex[:, None]).as_matrix() @ q      # the donor bends the free wrist too far: at most 26 degrees
    follow(R, opened); skirt(R, loop); p = fk(R, root)
    R = room(R, p, loop)
    for h in ('HairL', 'HairB', 'HairR'): R = hang(R, p, h, loop)
    R = fit(g, R, p) if name == 'Attack' else kept(R) if name == 'Death' else lie(R, p, loop); p = fk(R, root)      # head and chest turn too fast against each other for lie()
    if fly is not None: k = ix['Dagger']; R[fly[0], k] = fly[2][fly[0]]; p[fly[0], k] = fly[1][fly[0]]
    if name == 'Death':                                    # hair and skirt too stay above the floor
        z = skin(R, p)[..., 2].min(1); up = gaussian_filter1d(np.maximum.reduce([np.roll(np.maximum(0, .001 - z), k) for k in (-1, 0, 1)]), .8, mode='nearest'); p[..., 2] += up[:, None]
    CL[name + '|R'], CL[name + '|p'] = R, p
    s = skin(R, p); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
# --- standing: the nobleman's relaxed pose, breathing layered on it
N9 = 'mm9/NOBLEMAN/'; ARM = (('B_R_UpperArmTwist', 0), ('B_R_ForearmTwist', 1)); LEGS = {t: (f'B_{t}_Thigh', f'B_{t}_Calf', f'B_{t}_Foot') for t in 'LR'}
R, p, t = donor(N9 + 'stand', dur=3.0); br = np.sin(2 * math.pi * t / 3); R[:] = R[:1]; p[:] = p[:1]; R, root = pose(R, p, lean=.010 * br)
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = Ro.from_rotvec(np.outer(.018 * br * k, (0, -1, 0))).as_matrix() @ R[:, ix[f'B_{s}_Clavicle']]
def outward(R, a):
    """Both arms a little away from the hips (radians), so that sleeves and hands clear the skirt."""
    for s, k in (('L', 1), ('R', -1)):
        q = Ro.from_rotvec(np.outer(np.broadcast_to(a, len(R)) * -k, (0, 1, 0))).as_matrix()
        for x in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand'): R[:, ix[f'B_{s}_{x}']] = q @ R[:, ix[f'B_{s}_{x}']]
    return R
def turn(R, names_, ax_, a): q = Ro.from_rotvec(np.outer(a, ax_)).as_matrix(); idx = [ix[x] for x in names_]; R[:, idx] = np.einsum('nij,nkjl->nkil', q, R[:, idx]); return R
ARMC, FOREC = ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand'), ('Forearm', 'ForearmTwist', 'Hand')
SHOW = math.radians(-42)                                  # the dagger forearm turns out about the blade: the flat shows from the front, as in the sprite, and the blade points where it did
def ready(R, k=1.0, show=1.0):
    """The sprite's stance: both arms off the body, the dagger forearm raised ahead, the free one bent a little."""
    k = np.broadcast_to(k, len(R)); turn(R, ['B_R_' + x for x in ARMC], (0, 1, 0), .20 * k); turn(R, ['B_R_' + x for x in FOREC], (1, 0, 0), -.86 * k); turn(R, ['B_R_' + x for x in FOREC], (0, 0, 1), -.16 * k); turn(R, ['B_R_' + x for x in FOREC], CARRY, SHOW * k * show)
    turn(R, ['B_L_' + x for x in ARMC], (0, 1, 0), -.14 * k); turn(R, ['B_L_' + x for x in FOREC], (1, 0, 0), -.22 * k); return R
def upright(R, root, reach=.988, width=.52):
    """The donor stands with soft knees and wide feet: closer feet, hips as high as the legs allow, soles flat where they were."""
    p = fk(R, root); G = {t: p[:1, ix[f'B_{t}_Foot']] * [width, 1, 1] for t in 'LR'}; hip = [p[0, ix[f'B_{t}_Thigh']] for t in 'LR']; r_ = reach * leg('L')
    up = min(math.sqrt(r_ ** 2 - ((h - G[t][0])[:2] ** 2).sum()) - (h - G[t][0])[2] for h, t in zip(hip, 'LR')); root = root + [0, 0, up]; print('hips up mm', round(up * 1000))
    for t in 'LR': keep = {x: R[:, ix[f'B_{t}_{x}']].copy() for x in ('Foot', 'Toe0')}; R = ik(R, root, LEGS[t], np.repeat(G[t], len(R), 0)); R[:, ix[f'B_{t}_Foot']] = keep['Foot']; R[:, ix[f'B_{t}_Toe0']] = keep['Toe0']
    return R, root
TOSS = ready(outward(R.copy(), OUT_), show=0)[0]; R = ready(outward(R, OUT_)); print('stand: dagger forearm', (-R[0, ix['B_R_Forearm']][:, 0]).round(2), 'left', (-R[0, ix['B_L_Forearm']][:, 0]).round(2)); R = wield(R, CARRY); root = floor(R, root, 'feet', 0); R, root = upright(R, root); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), root[0].copy(); F0 = {t: CL['Standing|p'][0, ix[f'B_{t}_Foot']].copy() for t in 'LR'}
def plant(R, root, move=None):
    """Both feet stay where they stand (plus move[side] (n,3)), flat as in the standing pose; the legs follow by IK."""
    for t in 'LR':
        T = np.repeat(F0[t][None], len(R), 0) + (0 if move is None or t not in move else move[t]); R = ik(R, root, LEGS[t], T); R[:, ix[f'B_{t}_Foot']] = S0[ix[f'B_{t}_Foot']]; R[:, ix[f'B_{t}_Toe0']] = S0[ix[f'B_{t}_Toe0']]
    return R
def once(src, warp=None, ein=.15, eout=.25, lean=None, dur=None, out=True, bend=0.0, amp=1.0, rk=0.0):
    """A donor clip between two standing poses; the pelvis takes the donor's movement from its own first frame."""
    R, p, t = donor(src, warp, dur=dur); R, root = pose(R, p, 0.0 if lean is None else np.interp(t, *zip(*lean))); root = root - root[0] + s0; w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; root[:, 2] -= bend * (1 - w); w = 1 - amp * (1 - w); R = outward(R, OUT_ * 1.0); R = ready(R, rk); return (*blend(R, root, S0, s0, w), t)
def loop(name, src, dur=None, fl='loop', share=.3, base=None, out=0.0, stride=1.0):
    R, p, t = donor(src, dur=dur); R, root = pose(R, p)
    if stride != 1:                                        # shorter steps: the ankles come closer to the hips' plumb line
        p = fk(R, root); y0 = p[:, ix['B_Pelvis'], 1]
        for s in 'LR': T = p[:, ix[f'B_{s}_Foot']].copy(); T[:, 1] = y0 + stride * (T[:, 1] - y0); R = ik(R, root, LEGS[s], T)
    R = wield(outward(R, OUT_ + out), sway(share, LEVEL if base is None else base, True)); c = root[:-1].mean(0); root[:, :2] -= c[:2] - s0[:2]; root = floor(R, root, fl, 1.2)
    if fl == 'low': z = gaussian_filter1d(skin(R, fk(R, root), SOLE)[..., 2].min(1), 1.0, mode='wrap'); root[:, 2] -= .55 * np.maximum(z, 0)      # lower flight
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] += np.maximum(0, gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='wrap').max() * (z.min() < -.004) * ss(.03, 0, z) - .002)
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1)[:-1]; dip = np.maximum(-.001 - z, 0); dip = np.maximum.reduce([np.roll(dip, k) for k in (-2, -1, 0, 1, 2)]); root[:-1, 2] += gaussian_filter1d(dip, 1.0, mode='wrap')
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
loop('Walking', N9 + 'walk', dur=1.2); loop('Running', N9 + 'run', dur=.8667, fl='low', share=.5, stride=.76)
# attack: the highwayman's level cut. The dagger hand is drawn back out to his right while the left arm comes forward, he steps in with the left foot
# and cuts level across to his left; the draw is stretched so that it does not snap, the blow keeps the donor's speed
AT = [(0, 0), (.34, .19), (.46, .265), (.58, .34), (.67, .42), (.76, .515), (.86, .585), (1.40, .80)]; SWIVEL = math.radians(50)
R, root, t = once(DCLIP['attack'], AT, ein=.22, eout=.40, bend=.012); st = ss(.22, .56, t) * (1 - ss(.95, 1.30, t)); lift = .055 * (np.sin(math.pi * np.clip((t - .22) / .34, 0, 1)) + np.sin(math.pi * np.clip((t - .95) / .35, 0, 1))); STEP = .27
root[:, 1] -= .55 * STEP * st; root[:, 2] -= .020 * st; mv = np.c_[0 * st, -STEP * st, lift]; R = plant(R, root, {'L': mv}); yw = math.radians(20) * ss(.44, .76, t) * (1 - ss(.92, 1.32, t))      # the shoulders follow the cut round, so that the blow lands straight ahead
for i, n_ in enumerate(NM):
    f_ = .45 if n_ == 'B_Spine1' else .5 if n_ == 'B_Head' else .8 if n_ == 'B_Neck' else 1 if any(x in n_ for x in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else 0
    if f_: R[:, i] = Ro.from_rotvec(np.outer(yw * f_, (0, 0, 1))).as_matrix() @ R[:, i]
R = swivel(R, root, SWIVEL * ss(.10, .50, t) * (1 - ss(.85, 1.30, t))); R = wield(R, cut_blade(R, root, t, .56, .80, .45), -.80, .45); put('Attack', R, root, back=True)
R, root, t = once(DCLIP['hit'], [(0, 0), (.20, .11), (.34, .24), (1.05, 1.03)], ein=.16, eout=.40, amp=.62, rk=.8); R = plant(R, root); R = wield(R, hold(R)); put('Hit', R, root, back=True)
# fidget: he tosses the dagger. The hand dips, throws, opens, waits under the spinning blade and closes round the grip again; eyes and head follow it
T1, T2, END = .62, 1.30, 2.10; n = round(END * 30) + 1; t = np.linspace(0, END, n); R = np.repeat(S0[None], n, 0); root = np.repeat(s0[None], n, 0); bob = np.interp(t, [0, .34, .62, .80, 1.24, 1.42, 1.75, END], [0, -.030, .004, 0, 0, -.026, -.002, 0]); root[:, 2] += gaussian_filter1d(bob, 2.0, mode='nearest'); root[:, 0] += .012 * np.exp(-((t - .95) / .4) ** 2) * ss(0, .3, t) * ss(END, END - .4, t)
look = gaussian_filter1d(np.interp(t, [0, .30, .55, .80, 1.05, 1.25, 1.5, 1.9, END], [0, -.10, .10, .46, .44, .20, .02, 0, 0]), 1.8, mode='nearest'); UP_ = [x for x in NM if any(k in x for k in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Neck', 'Head', 'Spine1'))]
turn(R, UP_, (1, 0, 0), -.10 * look); turn(R, ['B_Neck'], (1, 0, 0), -.35 * look); turn(R, ['B_Head'], (1, 0, 0), -.90 * look); turn(R, ['B_Neck', 'B_Head'], (0, 0, 1), -.16 * ss(.25, .6, t) * ss(1.9, 1.45, t))
p = fk(R, root); sh = p[:, ix['B_R_UpperArm']]; h0 = p[0, ix['B_R_Hand']]; X0 = sh[0]
wt = (ss(0, .40, t) * ss(END, END - .45, t))[:, None]       # for the toss the elbow comes in under the hand again
for i in [ix['B_R_' + x] for x in ARMC]: q_ = R[:, i] @ S0[i].T; R[:, i] = q_ @ Ro.from_rotvec(wt * Ro.from_matrix(TOSS[i] @ S0[i].T).as_rotvec()).as_matrix() @ S0[i]
KEY = [(0, h0), (.34, X0 + [-.13, -.30, -.30]), (.50, X0 + [-.10, -.37, -.10]), (T1, X0 + [-.085, -.36, .10]), (.72, X0 + [-.08, -.34, .13]), (.98, X0 + [-.09, -.33, .02]), (1.16, X0 + [-.085, -.35, .06]), (T2, X0 + [-.085, -.355, .055]), (1.42, X0 + [-.095, -.34, -.10]), (1.60, X0 + [-.12, -.28, -.27]), (END, h0)]
from scipy.interpolate import PchipInterpolator
H = gaussian_filter1d(PchipInterpolator([k[0] for k in KEY], np.array([k[1] for k in KEY]))(t), 1.0, axis=0, mode='nearest'); H[:, 2] += root[:, 2] - s0[2]; H[0] = h0; H[-1] = h0; R = ik(R, root, ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'), H, ARM)
el = ss(.1, .4, t) * ss(END - .1, END - .5, t)              # the left hand comes up a little for balance
for a_, nm_ in ((.34, ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')), (.50, ('Forearm', 'ForearmTwist', 'Hand'))): turn(R, ['B_L_' + x for x in nm_], (1, 0, 0), -a_ * el)
turn(R, ['B_L_' + x for x in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')], (0, 1, 0), -.10 * el); R = plant(R, root); UPB = unit(np.array([-.10, -.45, .88])); w = (ss(.10, .50, t) * ss(END - .08, 1.50, t))[:, None]; mid = unit(np.array([-.12, -.60, .78])); b = unit(CARRY * (1 - w) ** 2 + 2 * mid * w * (1 - w) + UPB * w * w); R = wield(R, b)
OP = np.interp(t, [0, T1 + .015, T1 + .085, T2 - .10, T2 - .01, END], [0, 0, .62, .62, 0, 0]); OP = gaussian_filter1d(OP, .3); p = fk(R, root); k = ix['Dagger']; f1 = int(math.ceil(T1 * 30 - 1e-6)); f2 = int(math.floor(T2 * 30 + 1e-6)); tf = (np.arange(n) - f1) / 30; TF = (f2 - f1) / 30; COM = np.array([0, .085, 0])
c1 = p[f1, k] + R[f1, k] @ COM; c2 = p[f2, k] + R[f2, k] @ COM; u_ = np.clip(tf / TF, 0, 1)[:, None]; C_ = c1 * (1 - u_) + c2 * u_; C_[:, 2] += 4.9 * np.clip(tf, 0, TF) * (TF - np.clip(tf, 0, TF)); dq = (Ro.from_matrix(R[f2, k]) * Ro.from_matrix(R[f1, k]).inv()).as_rotvec(); FR = np.array([(Ro.from_rotvec([-2 * math.pi * TURNS * u, 0, 0]) * Ro.from_rotvec(dq * u)).as_matrix() @ R[f1, k] for u in u_[:, 0]]); mask = (np.arange(n) > f1) & (np.arange(n) < f2)
INFO_F = {'flight s': round(TF, 2), 'top of flight (m)': round(float(C_[:, 2].max()), 2)}; put('Fidget', R, root, opened=OP, fly=(mask, C_ - np.einsum('nij,j->ni', FR, COM), FR), back=True); INFO['Fidget'].update(INFO_F)
# death: thrown on his back, legs up, then flat (the sprite's fall)
R, root, t = once(DCLIP['death'], dur=1.30, ein=.18, out=False); R = wield_roll(R, ss(.05, .8, t), -102); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(np.where(z < .004, z - .004, 0), 1); root[:, 2] -= .6 * gaussian_filter1d(np.maximum(skin(R, fk(R, root))[..., 2].min(1), 0), 1.5) * ss(.35, .6, t)
z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(z, 1.0) * ss(.9, 1.15, t); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += np.maximum(0, .002 - z); R = settle(R, root, t); put('Death', R, root)
n = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
# stride: speed of the planted sole
for c in ('Walking', 'Running'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); y = s[np.arange(len(s)), i[z.argmin(1)], 1]; k = (lo[:-1] < (.012 if c == 'Walking' else .035)) & (lo[1:] < (.012 if c == 'Walking' else .035)); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((k.mean().round(2), np.median(vy[k]).round(3) if k.any() else None))
    T = (len(s) - 1) / 30; INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * T, 3)
for c in ('Attack', 'Hit', 'Fidget'):              # does a planted foot slide?
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')):
        i = np.nonzero((V[SOLE][:, 0] * sd > 0) & FLAT)[0]; q = s[:, i]; low = q[..., 2].min(1) < .010; m = q.mean(1)[:, :2]; o[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
np.savez_compressed(P / 'work/clips_raised.npz', **CL); [print(k, v) for k, v in INFO.items()]
