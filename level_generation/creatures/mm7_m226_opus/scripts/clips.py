"""Step 2d: the bandit's clips from the donor's: the donor's world rotations on our joints, roll spread on twist
joints, feet on the floor, the ponytail simulated. Reads work/rig.npz, donor.npz and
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
SOLE = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Boot') and 'cuff' not in n and 'buckle' not in n]) & (W[:, [i for n, i in ix.items() if 'Foot' in n or 'Toe0' in n]].sum(1) > .9)
BODY = ~np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith(('Sword', 'Tail', 'Sheath', 'Knife'))])      # what lies on the floor: not the blade, the hair or what hangs at the belt
FOOTR = SOLE & (V[:, 0] < 0) & (W[:, ix['B_R_Foot']] + W[:, ix['B_R_Toe0']] > .9)
def fk(R, root):
    p = np.zeros((len(R), len(NM), 3))
    for i in range(len(NM)): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = np.einsum('nij,kj->nik', R.reshape(-1, 3, 3), np.eye(3)).reshape(R.shape) @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]
    return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def ry(a): return Ro.from_rotvec([0, a, 0]).as_matrix()
SPREAD, WALK, ELBOW = 2.2, 0., -.24                                    # degrees: how much wider than the donor he stands and walks (his feet on the sprite: .36 m apart)
def palm(out):
    """The donor stands with the left palm held out to the front; ours hangs with the palm to the thigh. The turn of hand against forearm fades as the hand leaves the standing hold."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; rel = np.einsum('nji,njk->nik', out[:, f], out[:, h])
    if 'palm' not in STAND:
        e = -out[0, f][:, 0]; z = np.array(PALM) - (np.array(PALM) @ e) * e; z = z / np.linalg.norm(z); d_ = e + .16 * z; d_ = d_ / np.linalg.norm(d_); z = z - (z @ d_) * d_; z = z / np.linalg.norm(z); T = np.stack([-d_, np.cross(z, -d_), z], -1); STAND['palm'] = (rel[0].copy(), out[0, f].T @ T); print('left hand turned by deg', round(math.degrees(np.linalg.norm(Ro.from_matrix(STAND['palm'][1] @ rel[0].T).as_rotvec()))))
    a, b = STAND['palm']; w = np.exp(-(np.linalg.norm(Ro.from_matrix(rel @ a.T).as_rotvec(), axis=1) / math.radians(40)) ** 2); out[:, h] = out[:, f] @ Ro.from_rotvec(Ro.from_matrix(b @ a.T).as_rotvec() * w[:, None]).as_matrix() @ rel; return out
PALM = (-1, .10, -.10)                                     # where the left palm looks when he stands: inwards, a little back
def pose(R, p, lean=0.0, spread=SPREAD, up=.13, face=.55, turn=0.0, hang_hand=True):
    n = len(R); out = np.zeros((n, len(NM), 3, 3))
    for i, k in enumerate(DJ):
        if k >= 0: out[:, i] = R[:, k]
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): out[:, ix[n_]] = out[:, ix[n_]] @ Ro.from_rotvec([0, -up * k, 0]).as_matrix()      # the donor looks down; ours looks level (radians upwards)
    lean = np.broadcast_to(lean, n) - .055                  # the donor hangs his head forward; stand up a little
    for s, k in (('L', 1), ('R', -1)):                     # wider stance, soles stay level
        for x in ('Thigh', 'Calf'): i = ix[f'B_{s}_{x}']; out[:, i] = ry(-k * math.radians(spread)) @ out[:, i]
    if True:                                               # extra bend forward (radians), growing up the spine; the head keeps half
        for i, n_ in enumerate(NM):
            f = .5 if n_ == 'B_Spine' else face if n_ == 'B_Head' else 1 if n_ in ('B_Spine1', 'B_Neck') or any(x in n_ for x in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else 0
            if f: out[:, i] = rx(lean * f) @ out[:, i]
    turn = np.broadcast_to(turn, n)                       # the hips work: pelvis and trunk turn about the vertical, the head keeps looking ahead
    if np.abs(turn).max() > 0:
        for i, n_ in enumerate(NM):
            f = .6 if n_ == 'B_Pelvis' else .8 if n_ == 'B_Spine' else 1 if n_ == 'B_Spine1' or any(x in n_ for x in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else .3 if n_ == 'B_Neck' else 0
            if f: out[:, i] = Ro.from_rotvec(np.outer(turn * f, (0, 0, 1))).as_matrix() @ out[:, i]
    T_ = out[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T     # a stiff collar lies on his shoulders: no elbow goes much above level, the forearm keeps its direction
    for s in 'LR':
        u = ix[f'B_{s}_UpperArm']; d_ = np.einsum('nji,nj->ni', T_, -out[:, u][:, :, 0]); el = np.arcsin(np.clip(d_[:, 2], -1, 1)); want = np.where(el > ELBOW - .25, ELBOW - .25 + .25 * np.tanh((el - ELBOW + .25) / .25), el); h_ = unit(np.c_[-d_[:, 1], d_[:, 0], np.zeros(n)]); q_ = Ro.from_rotvec(np.einsum('nij,nj->ni', T_, h_) * (el - want)[:, None]).as_matrix(); out[:, u] = q_ @ out[:, u]; f_ = ix[f'B_{s}_Forearm']; out[:, f_] = Ro.from_rotvec(np.einsum('nij,nj->ni', T_, h_) * ((el - want) * .6)[:, None]).as_matrix() @ out[:, f_]      # the forearm goes a good half of the way with it, so that the elbow does not fold shut
    if hang_hand: out = palm(out)
    BLADE['donor'] = out[:, ix['B_R_Hand']][:, :, 1].copy()      # the blade runs along the hand's y axis
    for s in 'LR':
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); Q = lambda i: out[:, i] @ BR[i].T
        rel = lambda a, b: np.einsum('nji,njk,nkl->nil', out[:, a], Q(b) @ Q(par[b] if b != h else f).transpose(0, 2, 1), out[:, a])
        a = np.unwrap(twist(rel(u, u))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); out[:, ix[f'B_{s}_UpperArmTwist']] = out[:, u] @ rx(-.55 * a)
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', out[:, f], Q(h) @ Q(f).transpose(0, 2, 1), out[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); out[:, ix[f'B_{s}_ForearmTwist']] = out[:, f] @ rx(.8 * a); ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    sw = ix['Sword']; out[:, sw] = out[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T @ BR[sw]
    for i, n_ in enumerate(NM):
        if n_.startswith(('Tail', 'Sheath', 'Knife', 'Collar', 'Wing')) or 'Finger' in n_: out[:, i] = out[:, par[i]] @ BR[par[i]].T @ BR[i]
    root = (p[:, SP] - P0) * K + np.array([0, 0, 0]) + [Bp[0, 0], Bp[0, 1], K * P0[2]]
    return out, root
HIT_OUT, REST, SWORD = .15, 55, corpse.sword_points()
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
    """The death's forearm roll: the smoothest path over the whole clip (Viterbi) that keeps the falchion above the floor and out of the body."""
    G = np.arange(-116, 74, 3.0); n = len(R); p = fk(R, root); pts = np.array([[x, y, 0] for y, x in zip(np.linspace(.1, .80, 14), np.interp(np.linspace(.1, .80, 14), [0, .3, .5, .8], [0, .05, .06, -.02]))] + [[-.097, .842, 0], [.11, .58, 0], [-.06, .66, 0], [0, -.094, 0], [.075, .066, 0], [-.075, .066, 0]]); w0 = ss(0, .3, t); C = np.zeros((n, len(G)))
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
UPPER = np.isin(part, [i for i, n in enumerate(PARTS) if n.split('.')[0] in ('Yoke', 'Rim', 'Cowl', 'Jerkin')]) & (V[:, 1] > -.03) & (np.abs(V[:, 0]) < .30); FN = np.zeros_like(V); _f = np.cross(V[g['f'][:, 1]] - V[g['f'][:, 0]], V[g['f'][:, 2]] - V[g['f'][:, 0]]); [np.add.at(FN, g['f'][:, i], _f) for i in range(3)]
SV, SN = V[UPPER], unit(FN[UPPER]); m_ = SN[:, 1] + .6 * SN[:, 2] > .2; SV, SN = SV[m_], SN[m_]      # the back of plate, roll collar and jerkin, outward side
def hang(R, p, loop):
    """The ponytail: a chain with gravity, drag and springiness from the tie on; it stays off the head, the roll collar and the plate's back."""
    ids = [i for i, n in enumerate(NM) if n.startswith('Tail')]; pi, ch = ix['B_Head'], ix['B_Spine1']; L = [np.linalg.norm(loc[i]) for i in ids[1:]]; L.append(L[-1]); n = len(R); S = 4; order = list(range(n - 1)) * 4 + [n - 1] if loop else list(range(n)); dt = 1 / 30 / S; K_ = (.42, .26, .17, .11); rest = R[:, pi] @ BR[pi].T; an = p[:, ids[0]]
    x = [an[order[0]]]
    for l, i in zip(L, ids): x.append(x[-1] + rest[order[0]] @ (-BR[i][:, 0]) * l)
    x = np.array(x); xo = x.copy(); res = np.zeros((n, len(ids), 3, 3)); TR = np.zeros((n, len(ids) + 1, 3))
    def solid(xn, f0, f1, u):
        cc = ix['Collar']; Q = R[f1, cc] @ BR[cc].T; o = p[f0, cc] * (1 - u) + p[f1, cc] * u; q = (xn - o) @ Q + Bp[cc]
        for k in range(1, len(ids) + 1):
            d = q[k] - SV; r = (d ** 2).sum(1); j = np.argpartition(r, 4)[:4]; h = float(np.max((d[j] * SN[j]).sum(1))) if r[j].min() < .15 ** 2 else 9; need = .046 if k < 4 else .020
            if h < need: xn[k] += Q @ SN[j[np.argmax((d[j] * SN[j]).sum(1))]] * (need - h)
        hc = p[f0, pi] * (1 - u) + p[f1, pi] * u + rest[f1] @ np.array([0, -.005, .055])
        for k in range(1, len(ids) + 1):
            e = xn[k] - hc; l = np.linalg.norm(e)
            if l < .125: xn[k] += e / l * (.125 - l)
        xn[1:, 2] = np.maximum(xn[1:, 2], [.064, .070, .062, .026]); return xn
    def step(f0, f1, u, x, xo):
        a = an[f0] * (1 - u) + an[f1] * u; Q = rest[f1]; v = (x - xo) * .93; xn = x + v + np.array([0, 0, -9.8]) * dt * dt; q = a
        for k, i in enumerate(ids): xn[k + 1] += (q + Q @ (-BR[i][:, 0]) * L[k] - xn[k + 1]) * K_[k]; q = xn[k + 1]
        xo = x.copy(); xn[0] = a
        for _ in range(6):
            for k in range(len(ids)):
                e = xn[k + 1] - xn[k]; e /= np.linalg.norm(e)
                if k:                                      # hair bends, it does not fold back on itself: at most 31 degrees per joint
                    q = xn[k] - xn[k - 1]; q /= np.linalg.norm(q); c_ = e @ q
                    if c_ < .857: o_ = e - q * c_; e = q * .857 + o_ / (np.linalg.norm(o_) + 1e-9) * .515
                xn[k + 1] = xn[k] + e * L[k]
            xn = solid(xn, f0, f1, u)
        return xn, xo
    for _ in range(60 * S): x, xo = step(order[0], order[0], 0, x, xo)
    for c, f in enumerate(order):
        if c:
            for s in range(S): x, xo = step(order[c - 1] if order[c - 1] != n - 1 else 0, f if f or not loop else n - 1, (s + 1) / S, x, xo)
        TR[f] = x - x[0]
    TR[:] = gaussian_filter1d(TR[:-1], 1.2, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gaussian_filter1d(TR, 1.2, axis=0, mode='nearest')
    if not loop and STAND.get('tail') is not None: w = np.exp(-(np.arange(n) / 3.) ** 2)[:, None, None]; TR = TR * (1 - w) + STAND['tail'] * w      # one-shots begin with the standing ponytail
    if loop and STAND.get('tail') is None: STAND['tail'] = TR[0].copy()
    for f in range(n):
        x = TR[f]
        for k, i in enumerate(ids): dr = x[k + 1] - x[k]; bx = R[f, pi] @ BR[pi].T @ BR[i] if k == 0 else res[f, k - 1] @ BR[ids[k - 1]].T @ BR[i]; q, _ = Ro.align_vectors([dr / np.linalg.norm(dr)], [-bx[:, 0]]); res[f, k] = q.as_matrix() @ bx
    if loop: res[-1] = res[0]
    for k, i in enumerate(ids): R[:, i] = res[:, k]
    return R
YK = np.load(P / 'work/yoke.npz'); from scipy.spatial import cKDTree
HNG = {s: Bp[ix[f'Wing_{s}']] for s in 'LR'}; WING = lambda x: ss(.050, .130, np.abs(x)); LOW_ = .0095
GRID = np.array([(u, o, y) for u in np.arange(-15, 25.1, 4.) for o in (-15., -7.5, 0., 7.5, 15.) for y in (-10., 0., 10., 20.)]); PL = {}
SLEEVE = np.isin(part, [i for i, n in enumerate(PARTS) if n == 'Jerkin']) & (np.abs(V[:, 0]) > .10) & (V[:, 2] > 1.16)
_si = np.cumsum(SLEEVE) - 1; _sf = g['f'][SLEEVE[g['f']].all(1)]; SE = np.unique(np.sort(_si[np.concatenate([_sf[:, [0, 1]], _sf[:, [1, 2]], _sf[:, [2, 0]]])], 1), axis=0); SF_ = _si[_sf]
def dense(X): return np.concatenate([X, X[SE].mean(1), X[SF_].mean(1)])
def plate(s, a):
    """Points and normals of one half of the plate in the rest frame of the upper spine; its wing raised by a[0], tilted by a[1] and turned by a[2] degrees."""
    k = 1 if s == 'L' else -1; Y, N = YK['SF'][4:, ::2].reshape(-1, 3), YK['NF'][4:, ::2].reshape(-1, 3); m = Y[:, 0] * k > .04; Y, N = Y[m], N[m]; M = Ro.from_euler('yxz', [-k * a[0], a[1], k * a[2]], degrees=True).as_matrix(); w = WING(Y[:, 0])[:, None]; return Y * (1 - w) + ((Y - HNG[s]) @ M.T + HNG[s]) * w, unit(N * (1 - w) + N @ M.T * w)
def shape(s, a, keep):
    k = (s, *np.round(a, 3)); r = PL.get(k)
    if r is None:
        Y, N = plate(s, a); r = (Y, N, cKDTree(Y))
        if keep: PL[k] = r
    return r
def meet(s, a, q, keep=False):
    """How far every point of the sleeve stands into the plate's underside (metres)."""
    Y, N, t = shape(s, a, keep); h, j = t.query(q, distance_upper_bound=.060); m = np.isfinite(h); d = q[m] - Y[j[m]]; n = N[j[m]]; o = (d * n).sum(1); return np.where(np.linalg.norm(d - o[:, None] * n, axis=1) < .022, np.maximum(0, o + LOW_), 0)
OUTER = {s: np.abs(YK['SF'][4:, ::2].reshape(-1, 3)[YK['SF'][4:, ::2].reshape(-1, 3)[:, 0] * k > .04][:, 0]) > .19 for s, k in (('L', 1), ('R', -1))}
def hover(s, a, T, keep=False): return float(np.minimum(T.query(shape(s, a, keep)[0][OUTER[s]][::3])[0], .12).mean())      # how far the outer plate stands off the cloth, on average
def wings(R, p, loop, floor=False):
    """Each wing of the plate finds, over the whole clip, the smoothest swing that neither cuts the sleeve nor stands off the shoulder (Viterbi over a coarse grid, then fine steps)."""
    b = ix['B_Spine1']; X = skin(R, p, SLEEVE); Q = R[:, b] @ BR[b].T; q = np.einsum('nji,nvj->nvi', Q, X - p[:, b][:, None]) + Bp[b]; n = len(R); V0 = dense(V[SLEEVE])
    for s, k in (('L', 1), ('R', -1)):
        side = V0[:, 0] * k > .10; rest = hover(s, np.zeros(3), cKDTree(V0[side])); q_ = [dense(x)[side] for x in q]; T_ = [cKDTree(x) for x in q_]
        def cost(f, a, keep=False):
            c = 2e6 * (np.sort(meet(s, a, q_[f], keep))[-12:] ** 2).sum() + 3e3 * max(0, hover(s, a, T_[f], keep) - rest - .004) ** 2 + .06 * (a[0] / 5) ** 2 + .10 * (a[1] / 5) ** 2 + .12 * (a[2] / 5) ** 2 + 5 * (max(0, abs(a[1]) - 16) + max(0, a[2] - 21) + max(0, -a[2] - 12) + max(0, a[0] - 25) + max(0, -a[0] - 18)) ** 2
            if floor: z = (shape(s, a, keep)[0] - Bp[b]) @ Q[f][2] + p[f, b, 2]; c += 3e5 * (np.maximum(0, .003 - z) ** 2).sum()
            return c
        C = np.array([[cost(f, a, True) for a in GRID] for f in range(n)])
        if loop: C[-1] = C[0]
        order = np.r_[np.tile(np.arange(n - 1), 3), 0] if loop else np.arange(n); d = np.abs(GRID[:, None] - GRID[None]); D = .08 * (d[..., 0] / 4) ** 2 + .12 * (d[..., 1] / 7.5) ** 2 + .12 * (d[..., 2] / 10) ** 2 + 1e4 * ((d[..., 0] > 8.5) | (d[..., 1] > 8) | (d[..., 2] > 11)); J = C[order[0]].copy(); back = []
        for f in order[1:]: t = J[None] + D; back.append(t.argmin(1)); J = t.min(1) + C[f]
        r = [int(J.argmin())]; [r.append(int(x[r[-1]])) for x in back[::-1]]; a = GRID[r[::-1]]; a = a[n - 1:2 * n - 1].copy() if loop else a.copy(); a = gaussian_filter1d(a, 1.2, axis=0, mode='nearest'); m = n - 1 if loop else n
        for it in range(16):                               # fine: every frame settles between its neighbours
            st = 1.6 if it < 6 else .7
            for f in range(m):
                nb = [a[(f - 1) % m], a[(f + 1) % m]] if loop else [a[max(f - 1, 0)], a[min(f + 1, n - 1)]]; e = lambda x: cost(f, x) + .035 * sum(((x - y) ** 2).sum() for y in nb); best, x0 = e(a[f]), a[f].copy()
                for ax in range(3):
                    for sg in (st, -st): x = x0.copy(); x[ax] += sg; c = e(x); (best, a[f]) = (c, x) if c < best else (best, a[f])
            if loop: a[-1] = a[0]
        dp = np.array([1000 * meet(s, a[f], q_[f]).max() for f in range(n)]); gp = np.array([1000 * (hover(s, a[f], T_[f]) - rest) for f in range(n)]); print('   wing', s, 'up', a[:, 0].min().round(1), a[:, 0].max().round(1), 'tilt', a[:, 1].min().round(1), a[:, 1].max().round(1), 'turn', a[:, 2].min().round(1), a[:, 2].max().round(1), 'step', np.abs(np.diff(a, axis=0)).max().round(1), '; sleeve nearer than wanted by at most mm', dp.max().round(1), 'frame', int(dp.argmax()), '; hovers more than at rest by mm', gp.max().round(1), 'frame', int(gp.argmax()))
        if '-v' in sys.argv: print('   path', s, [(f, *x) for f, x in enumerate(a.round().astype(int).tolist())])
        M = Ro.from_euler('yxz', np.c_[-k * a[:, 0], a[:, 1], k * a[:, 2]], degrees=True).as_matrix(); R[:, ix[f'Wing_{s}']] = Q @ M
    return R
FNV = unit(_vn := FN); LEG = {s: np.isin(part, [i for i, n in enumerate(PARTS) if n == 'Trousers']) & (V[:, 0] * k > .05) & (V[:, 2] < .97) for s, k in (('L', 1), ('R', -1))}
def hip(R, p, name, s, loop):
    """What hangs at the belt swings out sideways as far as the thigh pushes it."""
    i, a = ix[name], ix['B_Pelvis']; H = V[np.isin(part, [k for k, n in enumerate(PARTS) if n.split('_')[0] == name])]; H = H[H[:, 2] < Bp[i][2] - .055]; L = LEG[s]; X = skin(R, p, L); N = np.einsum('nvij,vj->nvi', np.einsum('vj,njab->nvab', W[L], R @ BR.transpose(0, 2, 1)), FNV[L]); k = -1 if s == 'R' else 1; Q = R[:, a] @ BR[a].T; ax = unit(np.cross((R[:, i] @ BR[i].T) @ [0, 0, -1.], Q[:, :, 0] * k)); lat = Q[:, :, 0] * k; o = np.zeros((len(R), 2)); left = np.zeros(len(R))
    G = sorted([(g_, m_) for g_ in np.arange(0, 37, 2.) for m_ in np.arange(0, 41, 5.)], key=lambda q: q[0] / 10 + q[1] / 12)      # swing in degrees, shift in mm: the least that clears the leg
    for f in range(len(R)):
        T = cKDTree(X[f]); base = R[f, i] @ BR[i].T; best = (-9, 0, 0)
        for g_, m_ in G:
            z = (H - Bp[i]) @ (Ro.from_rotvec(math.radians(g_) * ax[f]).as_matrix() @ base).T + p[f, i] + lat[f] * m_ / 1000; h, j = T.query(z, k=3); d = ((z[:, None] - X[f][j]) * N[f][j]).sum(2).max(1).min()
            if d > best[0]: best = (d, g_, m_)
            if d > .002: break
        left[f], o[f] = best[0], best[1:]
    o = maximum_filter1d(o, 3, axis=0, mode='wrap' if loop else 'nearest'); o = gaussian_filter1d(o[:-1], 1.3, axis=0, mode='wrap')[np.r_[0:len(R) - 1, 0]] if loop else gaussian_filter1d(o, 1.3, axis=0, mode='nearest'); R[:, i] = Ro.from_rotvec(np.radians(o[:, :1]) * ax).as_matrix() @ R[:, i]; p[:, i] += lat * o[:, 1:] / 1000; INFO.setdefault('out', []).append((name, 'deg, mm', o.max(0).round(1).tolist(), 'still in, mm', round(max(0, -1000 * left.min()), 1))); return R, p
GC = json.loads((P / 'work/grip_close.json').read_text())['turn']
for f_, a_ in zip('1234', (-24, -19, -14, -9)):          # the left fingers hang half open: straighter at the knuckles than modelled, a little more bent at the tips (degrees)
    for k_, more in (('', 0), ('1', 12), ('2', 22)): i_ = ix[f'B_L_Finger{f_}{k_}']; x_ = np.cross(-BR[i_][:, 0], BR[ix['B_L_Hand']][:, 2]); GC[f'B_L_Finger{f_}{k_}'] = (x_ / np.linalg.norm(x_) * math.radians(a_ + more)).tolist()
def follow(R):
    """Fingers with the hand (the closed grip on the right), the sheath with the right thigh, to which it is strapped, the knife with half of the left thigh's swing."""
    for i, n_ in enumerate(NM):
        if 'Finger' in n_: h = ix[n_[:4] + 'Hand']; R[:, i] = R[:, h] @ BR[h].T @ (Ro.from_rotvec(GC[n_]).as_matrix() if n_ in GC else np.eye(3)) @ BR[i]
    for n_, t_, k in (('Sheath', 'B_R_Thigh', [.96, .96, .96]), ('Knife', 'B_L_Thigh', [.55, .4, .5])):
        a, b, s = ix['B_Pelvis'], ix[t_], ix[n_]; A, B_ = Ro.from_matrix(R[:, a] @ BR[a].T), Ro.from_matrix(R[:, b] @ BR[b].T); R[:, s] = (A * Ro.from_rotvec((A.inv() * B_).as_rotvec() * k)).as_matrix() @ BR[s]
    return R
def blend(R, root, R0, r0, w):
    """w (n): share of the pose R0."""
    for j in range(R.shape[1]):
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
CL, INFO = {}, {}
FEET = plant.Planter(g, fk); STAND = {}; PUSH = dict(Walking=(24., 7), Running=(8., 3)); STRIDE = dict(Walking=1.66, Running=3.1, Sprint=3.4)      # the strides to bind in actors.yml: the planted foot runs back at exactly stride / length
def steps(name, n):
    """Contacts of every clip in frames (plant.py). A foot that has to come back to the stand takes a step there, it does not slide."""
    S = STAND; e = n - 1
    return {'Standing': dict(L=[(0, e, None)], R=[(0, e, None)]), 'Fidget': dict(L=[(0, e, S.get('L'))], R=[(0, e, S.get('R'))]),
            'Attack': dict(L=[(0, 6, S.get('L'), .05), (16, 29, (S['L'][0] - .01, S['L'][1] - .10, S['L'][2]) if S.get('L') else None, .045), (40, e, S.get('L'))], R=[(0, e, S.get('R'))]), 'Hit': dict(L=[(0, 0, S.get('L'), .05), (4, 13, 5, .045), (22, e, S.get('L'))], R=[(0, e, S.get('R'))]),
            'Death': dict(L=[(0, 6, S.get('L')), (12, e, 'free')], R=[(0, 1, S.get('R')), (4, e, 'free')]),
            'Walking': dict(L=[(21, 37, None)], R=[(7, 23, None)]), 'Running': dict(L=[(9, 13, None)], R=[(18, 23, None)]), 'Sprint': dict(L=[(5, 7, None)], R=[(11, 13, None)])}[name]
ONLY = [x for x in sys.argv[1:] if x[0] != '-']; wanted = lambda n: not ONLY or n in ONLY or n == 'Standing'      # clips.py Attack Hit: only these, the rest of clips.npz stays
if ONLY: CL.update({k: v for k, v in np.load(P / 'work/clips.npz').items()})
def put(name, R, root, loop=False):
    if not wanted(name): return
    R, root = FEET.apply(name, R, root, steps(name, len(R)), STRIDE[name] / (len(R) - 1) if name in STRIDE else 0., push=PUSH.get(name, (0., 6)), fade=dict(Walking=12).get(name, plant.FADE))
    if name in calm.CALM: R, root = calm.calm(name, R, root, FEET, fk)      # head movement
    R = follow(R); p = fk(R, root); th_, sh_ = ix['B_R_Thigh'], ix['Sheath']; p[:, sh_] = .3 * p[:, sh_] + .7 * (p[:, th_] + np.einsum('nij,j->ni', R[:, th_] @ BR[th_].T, Bp[sh_] - Bp[th_])); R, p = hip(R, p, 'Sheath', 'R', loop); R, p = hip(R, p, 'Knife', 'L', loop); R = wings(R, p, loop, name == 'Death'); own = [ix['Sheath'], ix['Knife']]; cp = p[:, own].copy(); R = hang(R, p, loop); p = fk(R, root); p[:, own] = cp
    if name == 'Death': z = skin(R, p, BODY)[..., 2].min(1); u = np.maximum(0, .001 - z); u = np.maximum(gaussian_filter1d(maximum_filter1d(u, 5), 1.2), u); u[-10:] = u[-10:].max(); p = p + [0, 0, 1] * u[:, None, None]; print('death: last lift mm', round(1000 * u.max(), 1), 'at rest', round(1000 * u[-1], 1))
    CL[name + '|R'], CL[name + '|p'] = R, p
    s = skin(R, p); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
# --- standing: the donor's pose, breathing layered on it
R, p, t = donor('stand', dur=3.0); br = np.sin(2 * math.pi * t / 3); R, root = pose(R, p, lean=.012 * br); a = rx(-.02 * br); 
for s, k in (('L', 1), ('R', -1)):
    q = Ro.from_rotvec(np.outer(.018 * br * k, (0, -1, 0))).as_matrix()
    for n_ in ('Clavicle',): R[:, ix[f'B_{s}_{n_}']] = q @ R[:, ix[f'B_{s}_{n_}']]
R = wield(R, CARRY); root = floor(R, root, 'feet', 0); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); STAND.update({k: (lambda q: (q[0], q[1], math.radians(q[2])))(FEET.log['Standing', k, 0]) for k in 'LR'})
def once(name, src, warp=None, ein=.12, eout=.2, lean=None, fl='feet', spread=SPREAD, dur=None, out=True, face=.55, turn=None, share=1.):
    R, p, t = donor(src, warp, dur=dur); cv_ = lambda k: gaussian_filter1d(np.interp(t, *zip(*k)), 1.5, mode='nearest'); R, root = pose(R, p, 0.0 if lean is None else cv_(lean), spread, face=face, turn=0.0 if turn is None else cv_(turn)); root = floor(R, root, fl); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; w = np.maximum(w, 1 - share); R, root = blend(R, root, S0, s0, w)
    if fl == 'feet':
        root = floor(R, root, 'feet', .6); m = skin(R, fk(R, root), FOOTR).mean(1)[:, :2]; root[:, :2] -= gaussian_filter1d(m - m[0], .7, axis=0, mode='nearest')      # his right foot carries him: it stays where it stands
    return R, root, t
def loop(name, src, close, dur=None, fl='loop', base=None, share=.3, out=0):
    if not wanted(name): return
    R, p, t = donor(src, close=close, dur=dur); R, root = pose(R, p, spread=WALK, up=.32, hang_hand=False); R = wield(swing(R, out=out), sway(share, base, True)); c = root[:-1].mean(0); root[:, :2] -= c[:2] - s0[:2]; root = floor(R, root, fl, 1.2)
    if fl == 'low': z = gaussian_filter1d(skin(R, fk(R, root), SOLE)[..., 2].min(1), 1.0, mode='wrap'); root[:, 2] -= .55 * np.maximum(z, 0)      # lower flight
    z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += np.maximum(0, gaussian_filter1d(np.maximum(-z, 0), 1.2, mode='wrap').max() * (z.min() < -.004) * ss(.03, 0, z) - .002)      # never through the floor
    R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
loop('Walking', 'walk', .05, dur=1.0); loop('Running', 'run', .033, dur=.8, fl='low', share=.6); loop('Sprint', 'run', .033, dur=.5, fl='low', share=.6)
if wanted('Attack'):
    # the source holds one pose twice (its frames 27 = 28, 45 = 46) and twists the trunk on after the blow (25): its other poses are put on new times and joined by smooth rotation splines; hips, chest, arm and hand are set off against each other
    from scipy.spatial.transform import RotationSpline; from scipy.interpolate import CubicSpline, PchipInterpolator
    AT = dict(pose=[0, 5, 10, 14, 17, 20, 23, 31, 35, 40, 51], time=[0, .275, .400, .515, .608, .690, .777, 1.000, 1.215, 1.41, 1.70],      # frames of the source, and when he passes them
              lead=dict(hips=[0, 0, 0, 0, -.015, -.03, -.05, -.06, -.05, -.02, 0], chest=[0, 0, 0, 0, -.01, -.01, -.02, -.035, -.03, 0, 0], arm=[0, 0, 0, 0, 0, 0, .01, .02, .02, .01, 0], fore=[0, 0, 0, 0, 0, 0, .01, .04, .04, .02, 0], left=[0, 0, 0, 0, 0, .01, .01, .03, .12, 0, 0], head=[0, -.035, -.01, 0, 0, 0, 0, 0, 0, 0, 0]),
              skip=dict(hips=(5, 8), chest=(5, 8), left=(6, 9), arm=(9,), fore=(9,)), eout=.55, up=(.08, .34),
              turn=[(0, 0), (.27, -.08), (.40, -.16), (.50, -.06), (.59, .15), (.68, .12), (.79, -.105), (1.00, -.01), (1.28, 0), (1.70, 0)], lean=[(0, 0), (.30, .20), (.44, .08), (.60, .18), (.75, .36), (.86, .34), (1.03, .17), (1.23, .01), (1.40, 0), (1.70, 0)],
              blade=[(.50, -9, 77), (.533, -6, 54), (.567, -3, 33), (.60, -1, 10), (.633, 4, -8), (.68, 14, -18), (.73, 30, -18), (.765, 38, -9), (.81, 42, 8), (.865, 39, 21), (.955, 29, 32), (1.07, 15, 39), (1.20, 0, 43), (1.34, -13, 43), (1.47, -21, 43), (1.70, -26.6, 47.8)])      # seconds, degrees to his left, degrees above level
    def grp(n): return 'hips' if n.endswith('Spine') or any(x in n for x in ('Thigh', 'Calf', 'Foot', 'Toe', 'Scene')) else 'chest' if n.endswith(('Spine1', 'Spine2')) or 'Clavicle' in n else 'head' if 'Head' in n or 'Neck' in n else 'left' if ' L ' in n or n.startswith('LHand') else 'fore' if any(x in n for x in ('Forearm', 'Hand')) else 'arm'
    def attack_source(*a, **k_):
        K = AT['pose']; m = len(K); Rk, pk = d[SRC['attack'] + '|R'][K], d[SRC['attack'] + '|p'][K]; t = np.arange(52) / 30; ext = np.array([2, 1, *range(m), m - 2, m - 3])      # mirrored ends: at rest in the first and last frame
        def tt(g_): q = np.array(AT['time']) + AT['lead'][g_]; return np.r_[-q[2], -q[1], q, 2 * q[-1] - q[-2], 2 * q[-1] - q[-3]]
        def rot(j, g_): ok = np.array([i for i in range(len(ext)) if i - 2 not in AT['skip'].get(g_, ())]); return RotationSpline(tt(g_)[ok], Ro.from_matrix(Rk[ext[ok], j]))(t).as_matrix()
        return np.stack([rot(j, grp(n)) for j, n in enumerate(dn)], 1), np.stack([CubicSpline(tt('hips'), pk[ext, j])(t) for j in range(pk.shape[1])], 1), t
    fine = lambda k: [(x, float(y)) for x, y in zip(np.linspace(0, 1.7, 103), PchipInterpolator(*zip(*k))(np.linspace(0, 1.7, 103)))]
    donor_, donor = donor, attack_source; R, root, t = once('Attack', 'attack', lean=fine(AT['lean']), face=.12, turn=fine(AT['turn']), ein=.10, eout=AT['eout']); donor = donor_
    th = .52 * np.exp(-((t - .75) / .16) ** 2)      # the follow-through passes in front of the thigh
    k = ss(.44, .74, t) * (1 - ss(.80, 1.25, t)); root = root + np.outer(k, [0, -.02, -.075]); nod = np.exp(-((t - .82) / .13) ** 2); up = np.exp(-((t - .32) / .12) ** 2)
    for n_, a_, u_ in (('B_Neck', -.20, AT['up'][0]), ('B_Head', -.38, AT['up'][1])): R[:, ix[n_]] = rx(a_ * nod + u_ * up) @ R[:, ix[n_]]      # chin out of the roll collar; eyes on the victim in the wind-up
    w0 = ss(0, .24, t)[:, None]; b = unit(CARRY * (1 - w0) + BLADE['donor'] * w0); kt, ks, ke = np.array(AT['blade']).T; s_, e_ = (np.radians(PchipInterpolator(kt, x)(np.maximum(t, AT["blade"][0][0]))) for x in (ks, ke)); own = np.c_[np.sin(s_) * np.cos(e_), -np.cos(s_) * np.cos(e_), np.sin(e_)]      # from the hit on the blade has its own path: down, round to his left, up before him, guard
    w1 = ss(.47, .54, t)[:, None]; b = unit(b * (1 - w1) + own * w1); w2 = ss(1.30, 1.60, t)[:, None]; b = unit(b * (1 - w2) + CARRY * w2)
    R = wield(swing(R, fwd=th - .15 * np.exp(-((t - .58) / .07) ** 2)), gaussian_filter1d(b, .8, axis=0, mode='nearest')); put('Attack', R, root)
if wanted('Hit'): R, root, t = once('Hit', 'hit', dur=.9, share=.72); R = wield(swing(R, out=HIT_OUT * np.exp(-((t - .17) / .12) ** 2)), ends(gaussian_filter1d(sway(.55), 1.2, axis=0, mode='nearest'), t)); put('Hit', R, root)
if wanted('Fidget'): R, root, t = once('Fidget', 'fidget'); R = wield(R, ends(sway(.30), t)); put('Fidget', R, root)
if wanted('Death'):
    R, root, t = once('Death', 'death', fl='none', out=False); R = wield_roll(R, ss(.05, 1.0, t), -102)      # the forearm rolls palm up once as he falls and stays there
    z = skin(R, fk(R, root), BODY)[..., 2].min(1); f = skin(R, fk(R, root), SOLE)[..., 2].min(1); k = ss(.0, .25, t); root[:, 2] -= gaussian_filter1d(np.where(z < .004, z - .004, 0), 1) ; root[:, 2] -= .8 * gaussian_filter1d(np.maximum(skin(R, fk(R, root), BODY)[..., 2].min(1), 0), 1.5)      # knocked over, not thrown
    z = skin(R, fk(R, root), BODY)[..., 2].min(1); root[:, 2] -= gaussian_filter1d(z, 1.0) * ss(1.0, 1.4, t); z = skin(R, fk(R, root), BODY)[..., 2].min(1); root[:, 2] += np.maximum(0, .002 - z); R = settle(R, root, t)
    D, d0 = corpse.rest(g, fk, R[REST], root[REST], math.radians(-45)); R, root = blend(R, root, D, d0, ss(37.5, 49.5, np.arange(len(R)))); sw = ix['Sword']; still = ~np.char.startswith(np.array(PARTS)[part], 'Tail') & ~np.char.startswith(np.array(PARTS)[part], 'Sheath') & ~np.char.startswith(np.array(PARTS)[part], 'Knife')
    p = fk(R, root); z = np.minimum(skin(R, p, still)[..., 2].min(1), np.einsum('nj,vj->nv', R[:, sw][:, 2], SWORD).min(1) + p[:, sw, 2]); up = np.maximum(0, .0015 - z); up = np.maximum(gaussian_filter1d(maximum_filter1d(up, 3), 1.0), up); up[-10:] = 0; root[:, 2] += up; print('death lifted mm', (up * 1000).round().astype(int).tolist()); put('Death', R, root)      # from the impact on he settles into a pose that lies on the floor
n = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
# stride: speed of the planted sole
for c in (x for x in ('Walking', 'Running', 'Sprint') if x in INFO):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); y = s[np.arange(len(s)), i[z.argmin(1)], 1]; k = (lo[:-1] < (.012 if c == 'Walking' else .035)) & (lo[1:] < (.012 if c == 'Walking' else .035)); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((k.mean().round(2), np.median(vy[k]).round(3) if k.any() else None))
    T = (len(s) - 1) / 30; INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * T, 3)
for c in (x for x in ('Attack', 'Hit', 'Fidget') if x in INFO):              # does a planted foot slide?
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; q = s[:, i]; low = q[..., 2].min(1) < .010; m = q.mean(1)[:, :2]; o[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
np.savez_compressed(P / 'work/clips.npz', **CL); print('swung out by the thigh, deg', INFO.pop('out', None)); [print(k, v) for k, v in INFO.items()]; print('feet', FEET.log)
