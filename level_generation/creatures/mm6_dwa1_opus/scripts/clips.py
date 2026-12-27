"""Step 2d: the dwarf's clips. Trunk and arms from the donors (LoMM DWARF / DWARFKING, or the installed model), legs by IK with planted feet and
knees forward, the axe hand solved from the forearm and a chosen haft direction, beard, plaits and hair simulated against the armour, the skirt
solved against the legs. Reads work/rig.npz and donor_*.npz, writes work/clips.npz (30 fps, world matrices). Run with claude_shared/gltf_venv."""
import json, math, sys, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent'].copy(); par[[ix[k_] for k_ in ('Beard1', 'HairTail1')]] = ix['B_Head']; par[ix['Beard3']] = ix['Beard2']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = g['part']; PN = np.array(PARTS)[part]
_h = (P / 'scripts/helpers.py').read_text(); exec(_h[_h.index('YC = '):_h.index('def bump')])                    # trunk(z, off, phi): the outline of the armour
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
rv = lambda a: Ro.from_rotvec(a).as_matrix()
D = {k: np.load(P / f'work/donor_{k}.npz') for k in ('dwarf', 'king')}; DN = {k: [str(x) for x in d['names']] for k, d in D.items()}
BIP = {'Pelvis': 'Bip01 Spine', 'Spine1': 'Bip01 Spine1', 'Neck': 'Bip01 Neck', 'Head': 'Bip01 Head'}
def dj(src, n):                                            # our joint name (without B_) in the donor
    a = BIP.get(n) or 'Bip01 ' + n.replace('_', ' ')
    if src == 'king' and n == 'Spine1': a = 'Bip01 Spine2'
    if src == 'king' and n == 'Neck': a = 'Bip01 Spine2'
    return DN[src].index(a)
REF = {'dwarf': 'stand', 'king': 'stand'}; ROLE = json.loads((P / 'work/donor_clips.json').read_text())      # donor clip names stay out of git: roles here, names there
TR, LI = ('Pelvis', 'Spine1', 'Neck', 'Head'), [f'{s}_{x}' for s in 'LR' for x in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0')]
# (in the clips themselves the strands start at the chin, so here their parent is the head; the file keeps the neck)
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
L1 = {s: np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Thigh']]) for s in 'LR'}; L2 = {s: np.linalg.norm(Bp[ix[f'B_{s}_Foot']] - Bp[ix[f'B_{s}_Calf']]) for s in 'LR'}
def sample(src, clip, warp=None, close=0, dur=None):
    """Donor joints at 30 fps: {name: (n,3,3)}, hip and ankle paths. warp [(new, donor)], close: seconds from the last key to the first (loops)."""
    clip = ROLE.get(src, {}).get(clip, clip); d = D[src]; R, p, t = d[clip + '|R'], d[clip + '|p'], d[clip + '|t']
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); q = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: q = gf(q, 1.0, mode='nearest'); q[0], q[-1] = warp[0][1], warp[-1][1]
    q = np.clip(q, 0, t[-1]); O = {k: Slerp(t, Ro.from_matrix(R[:, dj(src, k)]))(q).as_matrix() for k in (*TR, *LI)}
    for k in (*TR, *(f'{s}_{x}' for s in 'LR' for x in ('Thigh', 'Foot'))): O[k + '.p'] = np.stack([np.interp(q, t, p[:, dj(src, k), c]) for c in range(3)], 1)
    return O, tn
S0 = {k: sample(k, REF[k])[0] for k in D}
LEAN = .05
def body(src, O, lean=0.0, headup=0.0, trunk_gain=1.0):
    """Trunk by its change against the donor's stand, arms as the donor holds them. Returns world rotations and the root path."""
    n = len(O['Pelvis']); R = np.zeros((n, NJ, 3, 3)); R[:] = BR; r0 = S0[src]; lean = np.broadcast_to(lean, n) + LEAN
    T = {k: O[k] @ r0[k][0].T for k in TR}
    if trunk_gain != 1: T = {k: rv(Ro.from_matrix(x).as_rotvec() * trunk_gain) for k, x in T.items()}
    bend = lambda f: rv(np.outer(lean * f, (1, 0, 0)))
    M = lambda a, b, w: np.array([Slerp([0, 1], Ro.from_matrix(np.stack([x, y])))(w).as_matrix() for x, y in zip(a, b)])
    T['Spine'] = M(T['Pelvis'], T['Spine1'], .5); F = {'Pelvis': 0, 'Spine': .5, 'Spine1': 1, 'Neck': .75, 'Head': .4}
    for k, f in F.items(): R[:, ix['B_' + k]] = bend(f) @ T[k] @ BR[ix['B_' + k]]
    if np.any(headup): R[:, ix['B_Head']] = rv(np.outer(-np.broadcast_to(headup, n), (1, 0, 0))) @ R[:, ix['B_Head']]; R[:, ix['B_Neck']] = rv(np.outer(-np.broadcast_to(headup, n) * .5, (1, 0, 0))) @ R[:, ix['B_Neck']]
    for s in 'LR':
        for x in ('UpperArm', 'Forearm'): R[:, ix[f'B_{s}_{x}']] = bend(1) @ O[f'{s}_{x}']
    K = (L1['L'] + L2['L']) / (np.linalg.norm(D[src]['bind_p'][dj(src, 'L_Thigh')] - D[src]['bind_p'][dj(src, 'L_Calf')]) + np.linalg.norm(D[src]['bind_p'][dj(src, 'L_Calf')] - D[src]['bind_p'][dj(src, 'L_Foot')]))
    return R, (O['Pelvis.p'] - r0['Pelvis.p'][0]) * K, K
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def aim(d, y): x = -unit(d); y = unit(y - x * (y * x).sum(-1, keepdims=True)); return np.stack([x, y, np.cross(x, y)], -1)
def ik(R, root, A, F, pole):
    """Legs: ankles at A[s] (n,3), feet turned as F[s], knees towards pole[s]. The hips come down when a leg would be too short."""
    p = fk(R, root); root = root.copy()
    for _ in range(4):
        dz = np.zeros(len(R))
        for s in 'LR': H = p[:, ix['B_Pelvis']] * 0 + root + np.einsum('nij,j->ni', R[:, 0], loc[ix[f'B_{s}_Thigh']]); v = A[s] - H; m = (L1[s] + L2[s]) * .992; h = np.linalg.norm(v[:, :2], axis=1); need = np.sqrt(np.maximum(m * m - h * h, .01)); dz = np.maximum(dz, -v[:, 2] - need)
        root[:, 2] -= np.maximum(dz, 0)
    for s in 'LR':
        H = root + np.einsum('nij,j->ni', R[:, 0], loc[ix[f'B_{s}_Thigh']]); v = A[s] - H; l = np.linalg.norm(v, axis=1); e = v / l[:, None]; q = unit(pole[s] - e * (pole[s] * e).sum(1)[:, None]); c = np.clip((L1[s] ** 2 + l ** 2 - L2[s] ** 2) / (2 * L1[s] * l), -1, 1); kn = H + e * (c * L1[s])[:, None] + q * (np.sqrt(1 - c * c) * L1[s])[:, None]
        for x, d in (('Thigh', kn - H), ('Calf', A[s] - kn)): R[:, ix[f'B_{s}_{x}']] = aim(d, np.cross(unit(d), pole[s]))
        R[:, ix[f'B_{s}_Foot']] = F[s]; R[:, ix[f'B_{s}_Toe0']] = F[s] @ BR[ix[f'B_{s}_Foot']].T @ BR[ix[f'B_{s}_Toe0']]
    return R, root
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
rx = lambda a: rv(np.outer(a, (1, 0, 0)))
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
CARRY = unit(np.array([-.12, -.80, -.42]))                 # where the axe head is at rest: ahead and low, a little out to his right
SLANT = math.asin(float(np.dot(*(lambda a_, f_: (a_ / np.linalg.norm(a_), f_ / np.linalg.norm(f_)))(*[np.array(json.loads((P / 'work/grip.json').read_text())[k_]) for k_ in ('axis', 'along')])))); print('haft slant in the fist deg', round(math.degrees(SLANT), 1))      # the haft lies aslant in the fist, head towards the fingers
def rollof(R, s):
    f, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); return a - 2 * math.pi * round(a.mean() / 2 / math.pi)
WLIM = [-.44, .35]                                         # how far the wrist may tip the haft, radians
def wield(R, b, lo=None, hi=None):
    """The axe hand from the forearm and the wanted haft direction b: the hand stays in line with the forearm, the forearm rolls, the wrist only tips the haft."""
    lo, hi = WLIM[0] if lo is None else lo, WLIM[1] if hi is None else hi; e = R[:, ix['B_R_Forearm']][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = soft(np.arcsin(np.clip(s, -1, 1)) + SLANT, lo, hi)[:, None]; y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, ix['B_R_Hand']] = np.stack([x, y, np.cross(x, y)], -1); return R
def haftof(R): return R[:, ix['B_R_Hand']] @ (BR[ix['B_R_Hand']].T @ BR[ix['Axe']][:, 1])      # where the haft points now: wield(R, haftof(R)) changes nothing within the limits
FIST = {}
def solve_thumb():
    """The closed left fist: the thumb lies over the bent fore and middle finger. Rotation vectors of its three joints at full curl, in the frames of their parents' rest."""
    from scipy.optimize import least_squares
    n = lambda i, t: ix[f'B_L_Finger{i}{t}']; h = ix['B_L_Hand']; vt = lambda k: V[W[:, k] > .5]
    def pose(x):                                           # joint frames and places with the hand at rest
        R, p = {h: BR[h]}, {h: Bp[h]}
        for i in range(1, 6):
            for t in range(1, 4):
                k = n(i, t); q = par[k]; d = R[q] @ BR[q].T; p[k] = p[q] + d @ (Bp[k] - Bp[q]); a = (.95, 1.0, .8)[t - 1]
                R[k] = d @ BR[k] @ rv(np.array([0, -a, 0])) if i > 1 else (d @ rv(x[:3]) @ BR[k] if t == 1 else d @ BR[k] @ rv(np.array([0, -x[1 + t], 0])))
        return R, p
    def cloud(R, p, ks): return np.concatenate([p[k] + (vt(k) - Bp[k]) @ (R[k] @ BR[k].T).T for k in ks])
    R, p = pose(np.zeros(5)); F = cloud(R, p, [n(i, t) for i in (2, 3) for t in (1, 2, 3)]); mid = (p[n(2, 2)] + p[n(2, 3)] + p[n(3, 2)] + p[n(3, 3)]) / 4; pal = unit(PALM_L); out = unit(mid - p[n(2, 1)] * .5 - p[n(3, 1)] * .5); tgt = mid + pal * .010 + out * .006; T3 = vt(n(1, 3)); far = T3[np.argmax(np.linalg.norm(T3 - Bp[n(1, 1)], axis=1))]; tr = cKDTree(np.concatenate([F, V[W[:, h] > .6]]))
    def cost(x):
        R, p = pose(x); tip = p[n(1, 3)] + R[n(1, 3)] @ BR[n(1, 3)].T @ (far - Bp[n(1, 3)]); ax = np.array([p[n(1, 2)] * (1 - u) + p[n(1, 3)] * u for u in (.4, .7, 1)] + [p[n(1, 3)] * (1 - u) + tip * u for u in (.35, .7, 1)]); d = tr.query(ax)[0]; pad = (p[n(1, 3)] + tip) / 2; return np.r_[(pad - tgt) * 40, 60 * np.maximum(0, .0115 - d), .10 * x[:3], .05 * x[3:]]
    b = min((least_squares(cost, x0, bounds=([-1.6] * 3 + [-.1, -.1], [1.6] * 3 + [1.3, 1.3])) for x0 in ([.01] * 5, [.5, 0, .5, .4, .4], [-.5, 0, -.5, .4, .4], [.5, .5, 0, .4, .4], [-.5, -.5, 0, .4, .4], [0, .6, -.6, .4, .4], [0, -.6, .6, .4, .4])), key=lambda r: r.cost); print('thumb', b.x.round(2), 'cost %.4f' % b.cost); return b.x
def lefthand(R, roll=0.0, tip=0.0, curl=0.0):
    """The free hand in line with its forearm: roll from its rest hold, tip of the wrist, curl (radians a joint) to a fist."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; n = len(R); rel = BR[f].T @ BR[h]; roll, tip, curl = (np.broadcast_to(x, n) for x in (roll, tip, curl)); R[:, h] = R[:, f] @ rx(roll) @ rel @ rv(np.outer(tip, (0, 1, 0)))
    if 'x' not in FIST: FIST['x'] = solve_thumb()
    for i in range(1, 6):
        for t in range(1, 4):
            if i == 1: k = ix[f'B_L_Finger1{t}']; x = FIST['x']; R[:, k] = R[:, par[k]] @ BR[par[k]].T @ (rv(np.outer(curl, x[:3])) @ BR[k] if t == 1 else BR[k] @ rv(np.outer(-curl * x[1 + t], (0, 1, 0)))); continue
            k = ix[f'B_L_Finger{i}{t}']; a = curl * ((.45, .80, .75) if i == 1 else (.95, 1.0, .8))[t - 1]; R[:, k] = R[:, par[k]] @ BR[par[k]].T @ BR[k] @ rv(np.outer(-a, (0, 1, 0)))
    return R
def finish(R):
    """Clavicle, the helper of the shoulder (half of the arm's turn), roll joints, axe."""
    T = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T
    for s in 'LR':
        u = np.einsum('nji,nj->ni', T, -R[:, ix[f'B_{s}_UpperArm']][:, :, 0]); u0 = -BR[ix[f'B_{s}_UpperArm']][:, 0]; ax = np.cross(u0, u); sn = np.linalg.norm(ax, axis=1); an = np.arctan2(sn, u @ u0); w = ax / np.maximum(sn, 1e-6)[:, None]
        cl = an * .12 + .24 * np.maximum(an - .7, 0); pa = cl + (an - cl) * .5; R[:, ix[f'B_{s}_Clavicle']] = T @ rv(w * cl[:, None]) @ BR[ix[f'B_{s}_Clavicle']]; R[:, ix[f'B_{s}_Deltoid']] = T @ rv(w * pa[:, None]) @ BR[ix[f'B_{s}_Deltoid']]
        full = T @ rv(w * an[:, None]) @ BR[ix[f'B_{s}_UpperArm']]; a = np.unwrap(twist(np.einsum('nji,njk->nik', full, R[:, ix[f'B_{s}_UpperArm']]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); ROLLU[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
        R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, ix[f'B_{s}_UpperArm']] @ rx(-.65 * a); r = rollof(R, s); ROLL[s] = (round(math.degrees(r.min())), round(math.degrees(r.max()))); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, ix[f'B_{s}_Forearm']] @ rx(.7 * r)
    R[:, ix['Axe']] = R[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T @ BR[ix['Axe']]; return R
ROLL, ROLLU = {}, {}
# ---------------------------------------------------------------- hanging parts
def _armour():                                             # tunic and collar of the trunk as they are: farthest point per height and direction
    F_ = g['f'][np.isin(PN[g['f'][:, 0]], ('Tunic', 'Collar'))]; F_ = F_[(np.abs(V[F_][:, :, 0]).max(1) < .20) & (V[F_][:, :, 2].max(1) < 1.075)]; k = 24; b_ = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)]) / k; q = np.einsum('bi,fic->fbc', b_, V[F_]).reshape(-1, 3); r = np.hypot(q[:, 0], q[:, 1] - YC); iz = np.round((q[:, 2] - .60) / .01).astype(int); ia = np.round(np.degrees(np.arctan2(q[:, 1] - YC, q[:, 0])) / 4).astype(int) % 90; T_ = np.zeros((50, 90)); ok = (iz >= 0) & (iz < 50); np.maximum.at(T_, (iz[ok], ia[ok]), r[ok])
    return np.maximum.reduce([np.roll(T_, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)])
ARM_T = _armour()
def armour(z, a):
    o = trunk(z, 0, a); iz = (z - .60) / .01; ia = np.degrees(a) / 4 % 90; i0, j0 = np.floor(iz).astype(int), np.floor(ia).astype(int); u, w = iz - i0, ia - j0; G = lambda i, j: ARM_T[np.clip(i, 0, 49), j % 90]; return np.maximum(np.hypot(o[:, 0], o[:, 1] - YC), (G(i0, j0) * (1 - w) + G(i0, j0 + 1) * w) * (1 - u) + (G(i0 + 1, j0) * (1 - w) + G(i0 + 1, j0 + 1) * w) * u)
def chest_push(X, A, t, off, side):
    """Points X (k,3) out of the breastplate: A, t is the chest's movement from the rest pose."""
    if len(A) == 2:                                        # chest and spine, shared by height as the plate's own weights are
        s_ = ss(.735, .840, np.einsum('ki,ij->kj', X - t[0], A[0])[:, 2])[:, None, None]; Ab = A[0] * s_ + A[1] * (1 - s_); tb = t[0] * s_[:, 0] + t[1] * (1 - s_[:, 0]); q = np.linalg.solve(Ab, (X - tb)[..., None])[..., 0]
    else: Ab, tb, q = np.repeat(A[None], len(X), 0), t, (X - t) @ A
    z = np.clip(q[:, 2], .60, 1.07); a = np.arctan2(q[:, 1] - YC, q[:, 0]); lim = armour(z, a) + off; r = np.hypot(q[:, 0], q[:, 1] - YC); hi_ = 1.18 if side > 0 else 1.10; lim = lim * (1 - .7 * ss(1.085, 1.18, q[:, 2])) if side > 0 else lim; k = np.maximum(1, lim / np.maximum(r, 1e-4)); k = np.where((q[:, 2] < .60) | (q[:, 2] > hi_), 1, k)      # behind, the leather ends in a slope and not in a ledge: a tail thrown up slides back down
    lift = (lim - r) * (k > 1); q2 = q.copy(); q2[:, 1] += side * lift * 1.0; ok = np.hypot(q2[:, 0], q2[:, 1] - YC) >= lim - 1e-3; q[:, 0] = np.where(ok, q2[:, 0], q[:, 0] * k); q[:, 1] = np.where(ok, q2[:, 1], YC + (q[:, 1] - YC) * k); return np.einsum('kij,kj->ki', Ab, q) + tb
HW = {'Beard': np.array([0, .080, .070, .052, .015]), 'HairTail': np.array([0, .030, .034, .010])}
def gap0(B0, side, hw, off):                               # room of every joint, and of the strand's edges, over the breastplate at rest
    out = np.zeros((len(B0), 3))
    for j, s_ in enumerate((-1, 0, 1)):
        q = B0 + np.outer(hw * s_, (1, 0, 0)); z = np.clip(q[:, 2], .60, 1.07); a = np.arctan2(q[:, 1] - YC, q[:, 0]); out[:, j] = np.minimum(off, np.hypot(q[:, 0], q[:, 1] - YC) - armour(z, a))
    return out
def armpush(X, caps):
    for A, B, r in caps:
        ab = B - A; s = np.clip((X - A) @ ab / (ab @ ab), 0, 1); e = X - A - ab * s[:, None]; l = np.linalg.norm(e, axis=1); m = l < r
        if m.any(): k = e[m] + np.array([0, -.03, 0]); X[m] += k / np.linalg.norm(k, axis=1)[:, None] * (r - l[m])[:, None]
    return X
def beardpush(X, bp, xl, side, r):
    """Plait points out of the beard: across the beard an ellipse about its bones, half as wide as the mass, .046 deep; out to the plait's own side and forwards."""
    for i in range(len(X)):
        best = None
        for k in range(len(bp) - 1):
            ab = bp[k + 1] - bp[k]; s = np.clip((X[i] - bp[k]) @ ab / (ab @ ab), 0, 1); c = bp[k] + ab * s; l = np.linalg.norm(X[i] - c)
            if best is None or l < best[0]: best = (l, k + s, c, ab / np.linalg.norm(ab))
        _, u, c, t = best; x_ = unit(xl - t * (xl @ t)); n_ = np.cross(x_, t); n_ = n_ if n_[1] < 0 else -n_; q = X[i] - c; a, b = np.interp(u, np.arange(5), HW['Beard'] + .006) + r, .012 + r; px, pn = q @ x_, q @ n_; back = pn < 0; bb = b + (.030 if back else 0); e = math.hypot(px / a, pn / bb)
        if e < 1 and u < 3.98: px2 = px + side * a * .02; k_ = 1 / max(math.hypot(px2 / a, pn / bb), .05); X[i] = X[i] + x_ * (px2 * k_ - px) + n_ * (pn * k_ - pn)
    return X
STR, SKST, DEATH, BEARD = {}, {}, [False], {}; ROOM = {}; NOW = ['']      # ROOM: extra metres between a skirt strip and the leg; at 30 fps the lifting left thigh came through the mail between two keys
def strands(R, p, loop):
    ch = [('Beard', .120, -1, .035, .88), ('HairTail', .030, 1, .05, .88)]; n = len(R); S = 4; dt = 1 / 30 / S; hd = ix['B_Head']; c1 = ix['B_Spine1']; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n))
    fr_ = lambda b: (lambda A_: (A_, p[:, b] - np.einsum('nij,j->ni', A_, Bp[b])))(R[:, b] @ BR[b].T); AC, tC = (np.stack(x, 1) for x in zip(fr_(c1), fr_(ix['B_Spine'])))      # (frames, chest | spine, ..)
    LIE = ss(.52, .80, np.arange(n) / (n - 1)) if DEATH[0] else np.zeros(n)      # the corpse: the head's hold on beard and plaits goes, they roll flat onto the breastplate
    for pre, off, side, stiff, drag in ch:
        lie = LIE if pre == 'Beard' else LIE * 0
        ids = [i for i, m in enumerate(NM) if re.fullmatch(pre + r'\d', m)]; K = len(ids); ends = [Bp[i] for i in ids]; tipv = {'Beard': (0, -.224, .880), 'HairTail': (0, .166, .918)}[pre]; B0 = np.array(ends + [np.array(tipv)]); L = np.linalg.norm(np.diff(B0, axis=0), axis=1); rest = R[:, hd] @ BR[hd].T; an = p[:, ids[0]]
        up_ = rest[:, :, 2]; ax_ = np.cross(up_, (0, 0, 1.)); sn_ = np.linalg.norm(ax_, axis=1); back_ = np.arctan2(sn_, up_[:, 2]) * (.65 if pre == 'Beard' else .35) * (1 - LIE); hang = rv(ax_ / np.maximum(sn_, 1e-6)[:, None] * back_[:, None]) @ rest      # weight: when the head tips, the hair keeps only a part of the tilt
        chx = AC[:, 0, :, 0]; WX = np.stack([unit(rest[:, :, 0] * (1 - (lie * a_)[:, None]) + chx * (lie * a_)[:, None]) for a_ in np.interp(np.arange(K + 1), [0, 1, 2], [.35, .75, 1.])], 1)      # across the strand, per frame and joint: the head's side, lying the chest's
        tgt = lambda f, u, g_: None; x = an[order[0]] + (B0 - B0[0]) @ rest[order[0]].T; xo = x.copy(); OUT = np.zeros((n, K + 1, 3)); st = stiff * np.r_[0, np.linspace(1, .35, K)]; hw = HW.get(pre, np.zeros(K + 1)); G0 = gap0(B0, side, hw, off); G0 = np.maximum(G0, np.array([0, .012, .020, .016])[:, None]) if pre == 'HairTail' else G0; arms_ = [(ix[f'B_{s}_{a}'], ix[f'B_{s}_{b}'], r) for s in 'LR' for a, b, r in (('UpperArm', 'Forearm', .064), ('Forearm', 'Hand', .070))] if pre == 'Beard' else []; PAC = [p[:, ix[f'B_{s}_Deltoid']] + np.einsum('nij,j->ni', R[:, ix[f'B_{s}_Deltoid']] @ BR[ix[f'B_{s}_Deltoid']].T, np.array([k_ * .215, .010, .995]) - Bp[ix[f'B_{s}_Deltoid']]) for s, k_ in (('L', 1), ('R', -1))]
        def step(f0, f1, u, x, xo):
            a = an[f0] * (1 - u) + an[f1] * u; Q = hang[f1] if u > .5 else hang[f0]; Ac = AC[f1] if u > .5 else AC[f0]; tc = tC[f0] * (1 - u) + tC[f1] * u; v = (x - xo) * drag; m = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, .02 / np.maximum(m, 1e-9)); xn = x + v + np.array([0, 0, -9.8]) * dt * dt; hw_ = np.linspace(0, 1, K + 1)[:, None]; T = a + ((B0 - B0[0]) @ Q.T) * hw_ + ((B0 - B0[0]) @ (rest[f1] if u > .5 else rest[f0]).T) * (1 - hw_); xn += (T - xn) * st[:, None] * (1 - lie[f1]); xo = x.copy(); xn[0] = a
            for _ in range(5):
                for k in range(K): e = xn[k + 1] - xn[k]; xn[k + 1] = xn[k] + e / np.linalg.norm(e) * L[k]
                lo_ = 2 if pre.startswith('Braid') else 1; best = np.zeros_like(xn[lo_:])
                for j, s_ in enumerate((-1, 0, 1)):
                    if s_ and not hw.any(): continue
                    q_ = xn[lo_:] + (hw[lo_:] * s_)[:, None] * WX[f1][lo_:]; d_ = chest_push(q_.copy(), Ac, tc, G0[lo_:, j], side) - q_; m_ = np.linalg.norm(d_, axis=1) > np.linalg.norm(best, axis=1); best[m_] = d_[m_]
                xn[lo_:] += best
                if arms_:
                    gr_ = 0 if hw.any() else .028; caps_ = [(p[f0, a_] * (1 - u) + p[f1, a_] * u, p[f0, b_] * (1 - u) + p[f1, b_] * u, r_ + gr_) for a_, b_, r_ in arms_] + [(c_[f1], c_[f1] + 1e-4, .090) for c_ in PAC]; best = np.zeros_like(xn[1:])
                    for s_ in ((-1, 0, 1) if hw.any() else (0,)): q_ = xn[1:] + (hw[1:] * s_)[:, None] * WX[f1][1:]; d_ = armpush(q_.copy(), caps_) - q_; m_ = np.linalg.norm(d_, axis=1) > np.linalg.norm(best, axis=1); best[m_] = d_[m_]
                    xn[1:] += best
                if pre.startswith('Braid'): xn[2:] = beardpush(xn[2:], BEARD['p'][f0] * (1 - u) + BEARD['p'][f1] * u, BEARD['x'][f1], 1 if pre[-1] == 'L' else -1, .014)
                xn[1:, 2] = np.maximum(xn[1:, 2], .055 if DEATH[0] else .03)
            return xn, xo
        for _ in range(60 * S): x, xo = step(order[0], order[0], 0, x, xo)
        for c, f in enumerate(order):
            if c:
                for s in range(S): x, xo = step(order[c - 1] % (n - 1) if loop else order[c - 1], f, (s + 1) / S, x, xo)
            OUT[f] = x - x[0]
        if loop: OUT[-1] = OUT[0]; OUT = gf(OUT[:-1], 1.0, axis=0, mode='wrap')[np.r_[0:n - 1, 0]]
        else: OUT = gf(OUT, 1.0, axis=0, mode='nearest')
        if True:                                  # what the smoothing pressed back into the plate comes out again
            D_ = np.zeros_like(OUT)
            for f in range(n):
                for _ in range(3):
                    q0 = an[f] + OUT[f, 1:] + D_[f, 1:]; best = np.zeros_like(q0)
                    for j, s_ in enumerate((-1, 0, 1)):
                        if s_ and not hw.any(): continue
                        q_ = q0 + (hw[1:] * s_)[:, None] * WX[f][1:]; d_ = chest_push(q_.copy(), AC[f], tC[f], G0[1:, j], side) - q_; m_ = np.linalg.norm(d_, axis=1) > np.linalg.norm(best, axis=1); best[m_] = d_[m_]
                    D_[f, 1:] += best
            OUT = OUT + (gf(D_[:-1], .6, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(D_, .6, axis=0, mode='nearest'))
        rel_ = np.einsum('nji,nkj->nki', rest, OUT)            # in the head's own frame: every clip begins and ends with the standing fall
        S_ = np.diff(rel_, axis=1); D0_ = np.diff(B0, axis=0); acc_ = np.zeros_like(rel_)      # no strand swings farther than this from its rest line in the head's frame (more would tear the hair at its root)
        for k in range(K):
            a0, d_, lim = unit(D0_[k]), unit(S_[:, k]), math.radians((16, 32, 46, 55)[k] if pre == 'Beard' else 85); an_ = np.arccos(np.clip(d_ @ a0, -1, 1)); lk = lim * np.tanh(an_ / lim) if pre == 'Beard' else np.minimum(an_, lim); q_ = np.where((an_ > 1e-4)[:, None], (d_ * np.sin(lk)[:, None] + a0 * np.sin(an_ - lk)[:, None]) / np.maximum(np.sin(an_), 1e-6)[:, None], d_); acc_[:, k + 1] = acc_[:, k] + unit(q_) * L[k]
        w_ = 1 - np.outer(lie, np.linspace(.35, 1, K + 1))[..., None]; rel_ = rel_ * (1 - w_) + acc_ * w_; OUT = np.einsum('nij,nkj->nki', rest, rel_)
        if pre not in STR: STR[pre] = rel_[0].copy()
        elif not loop: u_ = 1 - ss(0, .12, np.arange(n) / 30); u_ = u_ if DEATH[0] else np.maximum(u_, 1 - ss(0, .12, np.arange(n)[::-1] / 30)); rel_ = rel_ * (1 - u_[:, None, None]) + STR[pre] * u_[:, None, None]; OUT = np.einsum('nij,nkj->nki', rest, rel_)
        if pre == 'HairTail' and NOW[0] == 'Attack':          # bent over the blow, his head bends back over the trunk: the tail then lies along the back as it does in the stand, its root lifted out of the leather
            cb_ = np.einsum('nji,njk->nik', AC[:, 0], rest); be_ = np.degrees(-np.arctan2(cb_[:, 2, 1], cb_[:, 2, 2])); wl_ = gf(ss(3., 14., be_), 1.5, mode='nearest')
            LI = np.einsum('nij,kj->nki', AC[:, 0], (B0 - B0[0]) + np.outer(np.array([0, .010, .012, .008]), (0, 1., 0))); acc2 = np.zeros_like(OUT)
            for k in range(K): d2 = unit(unit(OUT[:, k + 1] - OUT[:, k]) * (1 - wl_)[:, None] + unit(LI[:, k + 1] - LI[:, k]) * wl_[:, None]); acc2[:, k + 1] = acc2[:, k] + d2 * L[k]
            OUT = acc2; print('tail lies on the back: head bent back deg', be_.round().astype(int)[::3].tolist(), 'share', wl_.round(1)[::3].tolist())
        if pre == 'Beard': BEARD['p'] = an[:, None] + OUT; BEARD['x'] = WX[:, 2]
        for k, i in enumerate(ids):
            d_ = unit(OUT[:, k + 1] - OUT[:, k]); bx = rest @ BR[i] if k == 0 else R[:, ids[k - 1]] @ BR[ids[k - 1]].T @ BR[i]; ax = np.cross(-bx[:, :, 0], d_); s_ = np.linalg.norm(ax, axis=1); an_ = np.arctan2(s_, (-bx[:, :, 0] * d_).sum(1)); R[:, i] = rv(ax / np.maximum(s_, 1e-9)[:, None] * an_[:, None]) @ bx
            if lie.any():                                      # roll about its own length until its side is the wanted side
                w0 = np.einsum('nij,j->ni', R[:, i] @ BR[i].T, (1., 0, 0)); w1 = WX[:, k + 1]; w0, w1 = (unit(x - d_ * (x * d_).sum(1)[:, None]) for x in (w0, w1)); tw_ = np.arctan2((np.cross(w0, w1) * d_).sum(1), (w0 * w1).sum(1)); R[:, i] = rv(d_ * (tw_ * np.minimum(1, lie * 1.0))[:, None]) @ R[:, i]
    return R
NS = 10; TH = np.radians(np.arange(-60, 117, 4.0)); from scipy.spatial import cKDTree
def dense(names, k=3):                                     # points and normals spread over the skin of some parts: (vertex ids, weights)
    F = g['f'][np.isin(np.char.partition(PN[g['f'][:, 0]].astype(str), '.')[:, 0], names) | np.isin(PN[g['f'][:, 0]], names)]; bc = np.array([(i, j, k - i - j) for i in range(k + 1) for j in range(k + 1 - i)]) / k; return F, bc
LEGF, LEGB = dense(('Leg', 'Boot', 'BootCuff')); _n = np.cross(V[LEGF[:, 1]] - V[LEGF[:, 0]], V[LEGF[:, 2]] - V[LEGF[:, 0]]); LEGF = LEGF[~((unit(_n)[:, 2] > .8) & (V[LEGF][:, :, 2].min(1) > .58))]      # without the lid on top of the thigh
def legcloud(X): t_ = X[LEGF]; n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); return np.einsum('bi,fic->fbc', LEGB, t_).reshape(-1, 3), np.repeat(unit(n_), len(LEGB), 0)
def sdist(q, cloud):                                       # signed distance to the legs, + outside
    P_, N_ = cloud; d_, i = cKDTree(P_).query(q, k=4, distance_upper_bound=.09, workers=4); bad = ~np.isfinite(d_[..., 0]); i = np.where(np.isfinite(d_), i, np.where(bad, 0, i[..., 0])[..., None]); v = q[..., None, :] - P_[i]; s = (v * N_[i]).sum(-1); s = np.where((s < 0).mean(-1) >= .5, -d_[..., 0], d_[..., 0]); return np.where(bad, .09, s)
def viterbi(C, step=3, w=.35):
    n, G = C.shape; ga = np.arange(G); Dm = w * (ga[:, None] - ga[None]) ** 2 + 1e4 * (np.abs(ga[:, None] - ga[None]) > step); J = C[0].copy(); back = []
    for f in range(1, n): T = J[None] + Dm; back.append(T.argmin(1)); J = T.min(1) + C[f]
    k = [int(J.argmin())]; [k.append(int(b[k[-1]])) for b in back[::-1]]; return np.array(k[::-1])
UV_ = [(u, s) for u in (.3, .55, .8, 1.0) for s in (-.5, 0, .5)]; WID = (.112, .124)
SW = np.where(np.arange(NS) == 0, .35, 1.)              # the front strip only feels what is right behind it: it hangs between the thighs
def strip_pts(c, lv): i = ix[f'Skirt{c}_{lv + 1}']; d0 = -BR[i][:, 0]; tg = BR[i][:, 1]; L_ = (.123, .118)[lv]; s0 = -1 if np.cross(tg, d0) @ (Bp[i] - [0, YC, Bp[i][2]]) < 0 else 1; return i, d0, tg, L_, s0
FREE = [[None] * NS, [None] * NS]; _c = legcloud(V)
for lv in (0, 1):
    for c in range(NS): i, d0, tg, L_, s0 = strip_pts(c, lv); FREE[lv][c] = np.minimum(.017, sdist(np.array([Bp[i] + d0 * L_ * u + tg * WID[lv] * SW[c] * s for u, s in UV_]), _c) - .001)
print('skirt room at rest mm', [[round(float(x.min()) * 1000) for x in y] for y in FREE])
def skirt(R, p, loop):
    """Every strip takes the angle of least energy (cloth stiffness, weight) that clears the skinned legs and the floor."""
    n = len(R); Q = R[:, 0] @ BR[0].T; acc = np.zeros((n, 3)); v = gf(p[:, 0], 1.5, axis=0, mode='wrap' if loop else 'nearest'); acc[1:-1] = (v[2:] - 2 * v[1:-1] + v[:-2]) * 900; gv = np.array([0, 0, -9.8]) - np.clip(acc, -12, 12) * .5; gv /= 9.8; A = np.zeros((2, NS, n)); XS = skin(R, p); CLD = [legcloud(x) for x in XS]
    pad = n + 16 if loop else n; wr = (np.arange(pad) - 8) % (n - 1) if loop else np.arange(n); p1 = None
    lie = ss(.45, .95, 1 - Q[:, 2, 2])[:, None]            # lying down: gravity beats the stiffness and the cloth falls on the legs
    QC = []                                                # the side strips are carried fore and aft by their thigh; only then do they swing outward
    for c in range(NS):
        o_ = Bp[ix[f'Skirt{c}_1']] - [0, YC, 0]; o_ = o_[:2] / np.hypot(*o_[:2]); s_ = 'L' if o_[0] > 0 else 'R'; d_ = np.einsum('nji,nj->ni', Q, -R[:, ix[f'B_{s_}_Thigh']][:, :, 0]); r_ = -BR[ix[f'B_{s_}_Thigh']][:, 0]; th_ = np.arctan2(-d_[:, 1], -d_[:, 2]) - math.atan2(-r_[1], -r_[2]); th_ = np.clip(gf(th_[:-1], .8, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(th_, .8, mode='nearest'), -.8, 1.4) * 1.; az_ = math.degrees(math.atan2(abs(o_[0]), -o_[1])); th_ = np.maximum(th_, 0) * np.interp(az_, [0, 36, 72, 108, 144, 180], [0, .85, .95, .55, .10, 0]) + np.minimum(th_, 0) * np.interp(az_, [0, 36, 72, 108, 144, 180], [0, .10, .45, .85, .75, 0]); QC.append(Q @ rv(np.outer(-th_, (1, 0, 0))))
    for lv in (0, 1):
        E = np.zeros((NS, n, len(TH)))
        for c in range(NS):
            i, d0, tang, len_, s0 = strip_pts(c, lv); o0 = p[:, i] if lv == 0 else p1[c]; base = QC[c] if lv == 0 else R[:, ix[f'Skirt{c}_1']] @ BR[ix[f'Skirt{c}_1']].T
            dirs = np.einsum('nij,kj->nki', base, np.array([rv(tang * s0 * t) @ d0 for t in TH])); tw = np.einsum('nij,j->ni', base, tang); E[c] = (.40 if lv == 0 else .55) * TH ** 2 * (1 - .75 * lie) + ((12 * np.maximum(0, TH - 1.1) ** 2) if lv == 0 else 9 * np.maximum(0, TH - .45) ** 2 * (1 - lie)) - ((.35 if lv == 0 else .60) + 1.5 * lie) * np.einsum('nki,ni->nk', dirs, gv)
            X = o0[:, None, None] + dirs[:, :, None] * (len_ * np.array([u for u, s in UV_]))[None, None, :, None] + tw[:, None, None] * (WID[lv] * SW[c] * np.array([s for u, s in UV_]))[None, None, :, None]; E[c] += 700 * np.maximum(0, .010 - X[..., 2]).max(-1)
            for s_ in 'LR':                                # the forearms push the skirt away as the legs do
                e_, h_ = p[:, ix[f'B_{s_}_Forearm']], p[:, ix[f'B_{s_}_Hand']]; ax_ = h_ - e_; u_ = np.clip(np.einsum('ntkj,nj->ntk', X - e_[:, None, None], ax_) / (ax_ * ax_).sum(1)[:, None, None], 0, 1.25); dd_ = np.linalg.norm(X - e_[:, None, None] - u_[..., None] * ax_[:, None, None], axis=-1); E[c] += 320 * np.maximum(0, .078 - .014 * u_ - dd_).max(-1)
            for f in range(n): E[c, f] += 320 * np.maximum(0, FREE[lv][c] + ROOM.get(NOW[0], {}).get(c, 0) - sdist(X[f], CLD[f])).max(-1)
        for c in range(NS): A[lv, c] = TH[viterbi(E[c][wr], 3, .025)][8:8 + n] if loop else TH[viterbi(E[c], 3, .025)]
        a = A[lv]; m = np.maximum(a, .35 * (np.roll(a, 1, 0) + np.roll(a, -1, 0)) * .5 + .65 * a); a = np.where(a > .05, m, a); a = gf(a[:, :-1], 1.2, axis=1, mode='wrap')[:, np.r_[0:n - 1, 0]] if loop else gf(a, 1.1, axis=1, mode='nearest')
        if lv not in SKST: SKST[lv] = a[:, 0].copy()
        elif not loop: u_ = 1 - ss(0, .10, np.arange(n) / 30); u_ = u_ if DEATH[0] else np.maximum(u_, 1 - ss(0, .10, np.arange(n)[::-1] / 30)); a = a * (1 - u_) + SKST[lv][:, None] * u_
        A[lv] = a
        for c in range(NS): i, d0, tang, len_, s0 = strip_pts(c, lv); base = QC[c] if lv == 0 else R[:, ix[f'Skirt{c}_1']] @ BR[ix[f'Skirt{c}_1']].T; R[:, i] = base @ rv(np.outer(a[c] * s0, tang)) @ BR[i]
        if lv == 0: p1 = [p[:, ix[f'Skirt{c}_1']] + np.einsum('nij,j->ni', R[:, ix[f'Skirt{c}_1']], loc[ix[f'Skirt{c}_2']]) for c in range(NS)]
    return R, np.degrees(A.max(2)).round().astype(int).tolist()
def cloud_of(names, keep=None, out=False):
    F, bc = dense(names, 5); F = F if keep is None else F[keep(V[F].mean(1))]
    if out: c_ = V[F].mean(1); n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F[(unit(n_) * unit(c_ - np.array([0, -.005, .90]))).sum(1) > .15]      # only the side that looks outward: linings confuse the sign
    def at(X): t_ = X[F]; n_ = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); return np.einsum('bi,fic->fbc', bc, t_).reshape(-1, 3), np.repeat(unit(n_), len(bc), 0)
    return at
PO = {}
def pushout(R, p, names, bones, obst, loop, floor=False, label='', lim=.055, chain=True, deep=.045):
    """The real mesh of beard or tail against the real leather and cloth, frame by frame: its bones move out (up to a few centimetres) until nothing is deeper in than at rest."""
    key = names[0]; bi = [ix[b] for b in bones]; K = len(bi); n = len(R); vi = np.nonzero(np.isin(PN, names) & (W[:, bi].sum(1) > .12))[0]; Wb = W[vi][:, bi]; c0 = obst(V); s0 = np.minimum(sdist(V[vi], c0), .0015); X0 = skin(R, p); XV = X0[:, vi]; CLD = [obst(x) for x in X0]; TR_ = [cKDTree(c[0]) for c in CLD]; D = np.zeros((n, K, 3)); t = np.arange(n) / 30; win = np.ones(n) if loop else np.minimum(ss(0, .10, t), 1 if DEATH[0] else ss(0, .10, t[::-1]))
    def need(f, d):
        X = XV[f] + Wb @ d; q, i = TR_[f].query(X, k=4, distance_upper_bound=.09); bad = ~np.isfinite(q[:, 0]); i = np.where(np.isfinite(q), i, np.where(bad, 0, i[:, 0])[:, None]); N = CLD[f][1][i]; v = X[:, None] - CLD[f][0][i]; s = (v * N).sum(-1); lat_ = np.sqrt(np.maximum(q[:, 0] ** 2 - s[:, 0] ** 2, 0)); s = np.where(((s < 0).mean(-1) >= .5) & (lat_ < .010 + .5 * np.abs(s[:, 0])), -q[:, 0], q[:, 0]); s = np.where(bad | (s < -deep), .09, s); nd = np.maximum(0, s0 - s); pu = unit(N.mean(1)) * nd[:, None]
        if floor: fl = np.maximum(0, .004 - X[:, 2]); m = fl > nd; pu[m] = np.outer(fl[m], (0, 0, 1)); nd = np.maximum(nd, fl)
        return nd, pu
    b0 = max(need(f, D[f])[0].max() for f in range(n))
    for rnd in range(5):
        D4 = D.copy()
        for f in range(n):
            for _ in range(12):
                nd, pu = need(f, D[f])
                if nd.max() < .0008: break
                for k in range(K):
                    j = (Wb[:, k] * nd).argmax()
                    if nd[j] > .0005 and Wb[j, k] > .05: D[f, k] += pu[j] * .7 * min(1, Wb[j, k] * 2)
                L_ = np.linalg.norm(D[f], axis=1, keepdims=True); D[f] *= np.minimum(1, (np.array([.040, .070, .095]) * lim / .095 if key == 'Hair' else lim)[:K, None] / np.maximum(L_, 1e-6) if key == 'Hair' else lim / np.maximum(L_, 1e-6)); D[f, 1:] = .75 * D[f, 1:] + .25 * D[f, :-1] if chain else D[f, 1:]
        if rnd < 3: D = gf(D[:-1], .9, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(D, .9, axis=0, mode='nearest')
        elif rnd == 4: E_ = D - D4; l_ = np.linalg.norm(E_, axis=2, keepdims=True); D = D4 + E_ * np.minimum(1, .014 / np.maximum(l_, 1e-6))      # last, what the smoothing gave back, a little, unsmoothed
        else: D = gf(D[:-1], .5, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(D, .5, axis=0, mode='nearest')
        D = D * win[:, None, None] + (0 if key not in PO else PO[key] * (1 - win)[:, None, None])
    if floor:                                      # the floor always wins
        for _ in range(3): fl_ = np.maximum(0, .003 - (XV + np.einsum('vk,fkj->fvj', Wb, D))[..., 2].min(1)); D[..., 2] += gf(maximum_filter1d(fl_, 5), 1., mode='nearest')[:, None] * np.linspace(.5, 1, K)
    PO.setdefault(key, D[0].copy())      # Standing is solved first; every one-shot begins and ends with its push
    left = [need(f, D[f])[0].max() * 1000 for f in range(n)]; p = p.copy(); p[:, bi] += D; print('pushout', label, 'deepest before mm', round(b0 * 1000, 1), 'left', round(max(left), 1), 'in frame', int(np.argmax(left)), 'moved by up to', round(float(np.linalg.norm(D, axis=2).max()) * 1000)); return p
OB_F = cloud_of(('Collar', 'Tunic'), lambda c: (c[:, 1] < .03) & (np.abs(c[:, 0]) < .30), True); OB_B = cloud_of(('Collar', 'Tunic'), lambda c: (c[:, 1] > -.01) & (np.abs(c[:, 0]) < .30), True)
SKF = [np.nonzero((PN == 'Skirt') & (np.abs(np.angle(np.exp(1j * (np.arctan2(V[:, 1] - YC, V[:, 0]) - math.radians(-90 + 36 * c))))) < math.radians(20)) & (V[:, 2] < .57))[0] for c in range(NS)]; LEGC = cloud_of(('Leg', 'Boot', 'BootCuff'), lambda c: c[:, 2] < .60)
SKB = [f'Skirt{c}_{l}' for l in (1, 2) for c in range(NS)]
def skirtfit(R, p, loop, name):
    """The skirt hangs by its weight; where a leg still comes through the real mesh, only that strip gives way."""
    R, sk = skirt(R, p, loop); p_ = fk(R, p[:, 0]); keep_ = [i for i, m in enumerate(NM) if m.startswith('Beard') or m.startswith('Hair')]; p_[:, keep_] = p[:, keep_]; p = pushout(R, p_, ('Skirt',), SKB, LEGC, loop, DEATH[0], 'skirt ' + name, lim=.030, chain=False); return R, p, sk
CL, INFO = {}, {}; SOLE = np.char.startswith(PN, 'BootSole')
def kneeflex(R, s): a, b = -R[:, ix[f'B_{s}_Thigh']][:, :, 0], -R[:, ix[f'B_{s}_Calf']][:, :, 0]; y = R[:, ix[f'B_{s}_Thigh']][:, :, 1]; return np.degrees(np.arctan2(-(np.cross(a, b) * y).sum(1), (a * b).sum(1)))
FAV = {s: (W[:, [ix[f'B_{s}_{x}'] for x in ('Forearm', 'ForearmTwist', 'Hand')] + ([ix['Axe']] if s == 'R' else [i for i, m in enumerate(NM) if 'Finger' in m])].sum(1) > .5) | ((PN == f'Arm.{s}')) for s in 'LR'}; AXEP = np.array([[0, y, 0] for y in np.linspace(-.195, .44, 10)]); AXEV = np.load(P / 'work/axe.npz')['v']
def clear(R, root, name, loop):
    """The least swing of each arm away from the body that keeps hand, bracer, elbow and haft out of skirt and plates."""
    F = finish(R.copy()); p = fk(F, root); G = np.radians(np.arange(0, 43, 3.0)); n = len(R); T = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; say = []
    for s, k in (('L', 1), ('R', -1)):
        X = skin(F, p, FAV[s])[:, ::2]
        if s == 'R': X = np.concatenate([X, p[:, ix['Axe']][:, None] + np.einsum('nij,kj->nki', F[:, ix['Axe']], AXEP)], 1)
        S_ = p[:, ix[f'B_{s}_UpperArm']]; C = np.zeros((n, len(G)))
        for gi, a in enumerate(G):
            q = rv(np.einsum('nij,j->ni', T, np.array([0, -k * a, 0]))); Y = S_[:, None] + np.einsum('nij,nkj->nki', q, X - S_[:, None]); C[:, gi] = 1.2 * a * a
            for b_, f_, z0, z1, m in ((0, lambda z, ph: np.hypot(*((lambda A_, D_: (np.cos(ph) * (np.abs(np.cos(ph) / A_) ** 2.3 + np.abs(np.sin(ph) / D_) ** 2.3) ** (-1 / 2.3), np.sin(ph) * (np.abs(np.cos(ph) / A_) ** 2.3 + np.abs(np.sin(ph) / D_) ** 2.3) ** (-1 / 2.3)))(np.interp(z, [.40, .52, .60, .66, .72], [.224, .211, .197, .185, .176]) + .010, np.where(np.sin(ph) < 0, np.interp(z, [.40, .52, .60, .66, .72], [.196, .187, .176, .164, .156]), np.interp(z, [.40, .52, .60, .66, .72], [.178, .169, .160, .150, .142])) + .010))), .43, .73, (.175 if s == 'L' else .175 if name == 'Sprint' else .145) if name in ('Run2', 'Sprint') else .075 if name == 'Walk2' else (.135 if s == 'L' else .048) if name == 'Death' else (.062 if s == 'L' else .048) if name == 'Attack' else .045 if name == 'Fidget' else .026), (ix['B_Spine1'], lambda z, ph: np.hypot(*(trunk(z.ravel(), .012, ph.ravel())[:, :2] - [0, YC]).T).reshape(z.shape), .72, 1.0, .010)):
                q_ = np.einsum('nji,nkj->nki', R[:, b_] @ BR[b_].T, Y - p[:, b_][:, None]) + Bp[b_]; z = q_[..., 2]; ph = np.arctan2(q_[..., 1] - YC, q_[..., 0]); d_ = np.where((z > z0) & (z < z1), f_(z, ph) + m - np.hypot(q_[..., 0], q_[..., 1] - YC), 0); C[:, gi] += 160 * np.maximum(0, d_).max(1)
        wr = (np.arange(n + 16) - 8) % (n - 1) if loop else np.arange(n); a = G[viterbi(C[wr], 3, .02)]; a = a[8:8 + n] if loop else a; a = gf(a[:-1], 1.4, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(a, 1.4, mode='nearest')
        if name not in ('Standing', 'Walk2', 'Run2', 'Sprint'): a = a * ss(0, .06, np.arange(n) / 30) * (1 if name == 'Death' else ss(0, .06, np.arange(n)[::-1] / 30))
        say.append(round(math.degrees(a.max()))); ids = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')] + ([i for i, m in enumerate(NM) if 'Finger' in m] if s == 'L' else []); q = rv(np.einsum('nij,nj->ni', T, np.outer(a, (0, -k, 0)))); R[:, ids] = np.einsum('nij,nkjl->nkil', q, R[:, ids])
    ARMS[name] = say; return R
ARMS = {}
def dense(T, m): b_ = np.array([(i, j, m - i - j) for i in range(m + 1) for j in range(m + 1 - i)]) / m; return np.einsum('bi,...fic->...fbc', b_, T).reshape(T.shape[:-3] + (-1, 3))
def elbowroom(R, root, name, loop, s='L'):
    """The least opening of the elbow at which the bracer no longer touches the sleeve (open sheets: touching is a small distance, not a sign)."""
    F = finish(R.copy()); p = fk(F, root); n = len(R); f, u, q_ = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'UpperArm', 'Deltoid')); part = PN[g['f'][:, 0]]; TB = g['f'][np.char.startswith(part, 'Bracer') & np.char.endswith(part, '.' + s)]; w_, inv = np.unique(TB, return_inverse=True); m_ = np.zeros(len(V), bool); m_[w_] = True; X = skin(F, p, m_); X = dense(X[:, inv.reshape(-1, 3)], 5)
    TR = None; G = np.arange(0, 46, 2.0); ax = unit(np.cross(-R[:, u][:, :, 0], -R[:, f][:, :, 0])); Q = F[:, q_] @ BR[q_].T; E_ = p[:, f]; need = np.zeros(n)
    TM = g['f'][(part == 'Tunic') & (V[g['f'][:, 0], 0] * (1 if s == 'L' else -1) > .21)]; wm, im = np.unique(TM, return_inverse=True); m2 = np.zeros(len(V), bool); m2[wm] = True; SL = [cKDTree(z) for z in dense(skin(F, p, m2)[:, im.reshape(-1, 3)], 4)]      # the sleeve as it lies in each frame
    for a in G:
        Y = E_[:, None] + np.einsum('nij,nkj->nki', rv(ax * -math.radians(a)), X - E_[:, None]); pass
        for i in range(n):
            if np.isfinite(SL[i].query(Y[i], distance_upper_bound=.004)[0]).any(): need[i] = a + 2
    if need.max() == 0: return R
    md = 'wrap' if loop else 'nearest'; x = need[:-1] if loop else need; w = np.arange(-9, 10); a = np.max([np.roll(x, k) * math.exp(-(k / 5.) ** 2) if loop else np.where((np.arange(n) - k >= 0) & (np.arange(n) - k < n), x[np.clip(np.arange(n) - k, 0, n - 1)], 0) * math.exp(-(k / 5.) ** 2) for k in w], axis=0); a = np.maximum(gf(a, 1.0, mode=md), 0); a = np.radians(a[np.r_[0:n - 1, 0]] if loop else a)
    if not loop: a = a * ss(0, .06, np.arange(n) / 30) * (1 if name == 'Death' else ss(0, .06, np.arange(n)[::-1] / 30))
    ids = [f, ix[f'B_{s}_Hand']] + [i for i, m in enumerate(NM) if m.startswith(f'B_{s}_Finger')]; R[:, ids] = np.einsum('nij,nkjl->nkil', rv(-ax * a[:, None]), R[:, ids]); print('skirt/elbow', name, 'touching frames', int((need > 0).sum()), 'needs up to deg', need.max(), 'opened up to', round(math.degrees(a.max())), 'in frame', int(a.argmax())); return R
ONLY = [x for x in __import__('os').environ.get('ONLY', '').split(',') if x]      # ONLY=Run2,Sprint solves these alone, the rest stays as it was
def evenarm(R, root, name, s, lim=12., lead=None):
    """The upper arm turns evenly about its own axis (user, 25 December: the elbow "just twists"). Shoulder and wrist stay where they are; only the elbow moves on its circle between them, so that
    no frame spins more than lim degrees or more than it swings, against the world and against the chest. lead (from, to): in these frames the elbow may fall back by 8 degrees at most, so that it stays
    ahead of the hand at the top of the lift and leads the blow."""
    from scipy.optimize import least_squares
    n = len(R); iu, if_, ih = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); CH = R[:, ix['B_Spine1']]; HD = haftof(R); W_ = fk(finish(R.copy()), root)[:, ih]; a_, b_ = np.linalg.norm(Bp[if_] - Bp[iu]), np.linalg.norm(Bp[ih] - Bp[if_]); hold = R[:, ih].copy(); fore = R[:, if_].copy()
    def spin(M):
        D_ = np.einsum('fij,fkj->fik', M[1:], M[:-1]); w = np.stack([D_[:, 2, 1] - D_[:, 1, 2], D_[:, 0, 2] - D_[:, 2, 0], D_[:, 1, 0] - D_[:, 0, 1]], 1); m = np.linalg.norm(w, axis=1); w = w / np.maximum(m, 1e-9)[:, None] * np.degrees(np.arctan2(m, np.trace(D_, axis1=1, axis2=2) - 1))[:, None]; q = -(w * M[:-1, :, 0]).sum(1); return q, np.sqrt(np.maximum((w ** 2).sum(1) - q ** 2, 1e-6))
    before = spin(R[:, iu].copy())[0]; q0 = None; x = np.zeros(n - 2)
    for _ in range(3):                                     # the collar bone follows the arm: again until the shoulder stands still
        p = fk(finish(R.copy()), root); S_ = p[:, iu]; v = W_ - S_; l = np.minimum(np.linalg.norm(v, axis=1), (a_ + b_) * .9995); e = unit(v); c = np.clip((a_ ** 2 + l ** 2 - b_ ** 2) / (2 * a_ * l), -1, 1); z = np.sqrt(1 - c * c)
        if q0 is None: q0 = p[:, if_] - S_; hs = np.sign((np.cross(unit(W_ - p[:, if_]), unit(p[:, if_] - S_)) * R[:, if_][:, :, 1]).sum(1))[:, None]
        q1 = unit(q0 - e * (q0 * e).sum(1)[:, None]); r1 = np.cross(e, q1)
        def arm(x):
            f_ = np.r_[0, x, 0]; k = S_ + e * (c * a_)[:, None] + (q1 * np.cos(f_)[:, None] + r1 * np.sin(f_)[:, None]) * (z * a_)[:, None]; d1, d2 = unit(k - S_), unit(S_ + e * l[:, None] - k); y = unit(np.cross(d2, d1)) * hs; return aim(d1, y), aim(d2, y)
        def cost(x): M = arm(x)[0]; s1, w1 = spin(M); s2, _w = spin(np.einsum('fji,fjk->fik', CH, M)); f_ = np.degrees(np.r_[0, x, 0]); return np.r_[np.maximum(0, np.abs(s1) - lim) * .3, np.maximum(0, np.abs(s1) - .9 * np.maximum(w1, 7)) * .3, np.maximum(0, np.abs(s2) - lim - 1) * .15, s1 * .02, np.diff(s1) * .03, np.diff(f_, 2) * .01, f_ * .02, np.minimum(0, f_[slice(*lead)] + 8) * .2 if lead else []]
        o = least_squares(cost, x, max_nfev=120); x = o.x; R[:, iu], R[:, if_] = arm(x)
    if s == 'R':
        R = wield(R, HD)
        if lead: d_ = Ro.from_matrix(np.einsum('nij,nkj->nik', hold, R[:, ih])).as_rotvec(); m_ = np.linalg.norm(d_, axis=1); k_ = np.minimum(1, math.radians(24) / np.maximum(m_, 1e-6)); R[:, ih] = rv(d_ * k_[:, None]) @ R[:, ih]; print('hand and axe kept as they were: the wrist bends by up to deg', round(math.degrees((m_ * k_).max()), 1), 'in frame', int(m_.argmax()), 'missing', round(math.degrees((m_ * (1 - k_)).max()), 1))      # the edge leads as before
    else: q = np.einsum('nij,nkj->nik', R[:, if_], fore); ids = [ih] + [i for i, m in enumerate(NM) if m.startswith('B_L_Finger')]; R[:, ids] = np.einsum('nij,nkjl->nkil', q, R[:, ids])      # the free hand goes on in line with its forearm
    af, sw = spin(R[:, iu]); print('elbow evened', name, s, 'spin deg/frame', round(float(np.abs(before).max()), 1), '->', round(float(np.abs(af).max()), 1), 'on its circle by up to', round(float(np.degrees(np.abs(x).max())))); return R
EVEN = {'Attack': {'R': (14., (10, 17))}, 'Death': {'R': (), 'L': ()}}
def put(name, R, root, loop=False):
    if __import__('os').environ.get('FAST'): R = finish(R); CL[name + '|R'], CL[name + '|p'], INFO[name] = R, fk(R, root), {}; return      # skeleton only, for tuning
    DEATH[0] = name == 'Death'; NOW[0] = name
    if loop: R[-1], root[-1] = R[0], root[0]
    C_, H_ = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T, R[:, ix['B_Head']] @ BR[ix['B_Head']].T; q_ = np.einsum('nji,njk->nik', C_, H_); an_ = np.arctan2(q_[:, 2, 1], q_[:, 2, 2]); ex_ = soft(an_, -9 if name in ('Standing', 'Death') else -.20 if name == 'Attack' else -.34, .10, .06) - an_      # the chin stays off the collar, the tail off the back
    for b_, w_ in (('B_Neck', .5), ('B_Head', 1.)): R[:, ix[b_]] = rv(C_[:, :, 0] * (ex_ * w_)[:, None]) @ R[:, ix[b_]]
    HD_ = haftof(R); R = clear(R, root, name, loop); R = elbowroom(R, root, name, loop); R = elbowroom(R, root, name, loop, 'R'); R = wield(R, HD_)
    for s_, a_ in EVEN.get(name, {}).items(): R = evenarm(R, root, name, s_, *a_)
    R = finish(R); p = fk(R, root); R = strands(R, p, loop); p = fk(R, root); p = pushout(R, p, ('Beard',), [f'Beard{k}' for k in range(1, 5)], OB_F, loop, DEATH[0], 'beard ' + name, lim=.085 if DEATH[0] else .07, deep=.07); p = pushout(R, p, ('Hair', 'HairRings'), [f'HairTail{k}' for k in range(1, 4)], OB_B, loop, DEATH[0], 'tail ' + name, lim=.095, deep=.085); R, p, sk = skirtfit(R, p, loop, name); CL[name + '|R'], CL[name + '|p'] = R, p; s = skin(R, p); z = s[..., 2]
    J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'step mm pel/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL), 'upper roll': dict(ROLLU), 'knee flex min': [round(float(kneeflex(R, s_).min())) for s_ in 'LR'], 'arms out deg': ARMS[name], 'skirt deg': sk}
# ---------------------------------------------------------------- stance: his left foot a little ahead, both flat
FOOT0 = {s: BR[ix[f'B_{s}_Foot']] for s in 'LR'}; ANK = Bp[ix['B_L_Foot']][2]; yawm = lambda a: rv(np.array([0, 0, a]))
FP = {'L': np.array([.142, -.050, ANK]), 'R': np.array([-.142, .055, ANK])}; FR_ = {'L': yawm(math.radians(-4)) @ FOOT0['L'], 'R': yawm(math.radians(-14)) @ FOOT0['R']}; fwd = {'L': np.array([.21, -1, 0]), 'R': np.array([-.47, -1, 0])}      # knees over the feet: 12 and 25 degrees outwards, the boots stand at 10 and 28
HIP0 = np.array([0, .012, Bp[0][2] - .012]); full = lambda n, x: np.repeat(np.asarray(x)[None], n, 0)
def planted(R, root): n = len(R); return ik(R, root, {s: full(n, FP[s]) for s in 'LR'}, {s: full(n, FR_[s]) for s in 'LR'}, {s: full(n, unit(fwd[s])) for s in 'LR'})
def spread(R, s, out=0.0, fw=0.0):
    """The whole arm about the shoulder, in degrees: away from the body, forwards."""
    n = len(R); k = 1 if s == 'L' else -1; q = rv(np.c_[-np.radians(np.broadcast_to(fw, n)), -k * np.radians(np.broadcast_to(out, n)), np.zeros(n)]); ids = [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; R[:, ids] = np.einsum('nij,nkjl->nkil', q, R[:, ids]); return R
def bendarm(R, s, a):
    """Elbow: more (+) or less flexion, in degrees."""
    u, f = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Forearm']; ax = unit(np.cross(-R[:, u][:, :, 0], -R[:, f][:, :, 0])); R[:, f] = rv(ax * np.radians(np.broadcast_to(a, len(R)))[:, None]) @ R[:, f]; return R
def armik(R, root, s, target, elbow, w):
    """The arm reaches its wrist to target (n,3), elbow towards the direction elbow, with the share w (n) over the pose it has."""
    p = fk(finish(R.copy()), root); S_ = p[:, ix[f'B_{s}_UpperArm']]; u, f = ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Forearm']; a_, b_ = np.linalg.norm(Bp[f] - Bp[u]), np.linalg.norm(Bp[ix[f'B_{s}_Hand']] - Bp[f]); W0 = p[:, ix[f'B_{s}_Hand']]; el0 = unit(p[:, f] - (S_ + W0) / 2)
    tg = W0 * (1 - w[:, None]) + target * w[:, None]; v = tg - S_; l = np.linalg.norm(v, axis=1); l2 = np.minimum(l, (a_ + b_) * .985); e = v / l[:, None]; po = unit(el0 * (1 - w[:, None]) + unit(np.asarray(elbow, float)) * w[:, None]); q = unit(po - e * (po * e).sum(1)[:, None]); c = np.clip((a_ ** 2 + l2 ** 2 - b_ ** 2) / (2 * a_ * l2), -1, 1); kn = S_ + e * (c * a_)[:, None] + q * (np.sqrt(1 - c * c) * a_)[:, None]
    d1, d2 = unit(kn - S_), unit(S_ + e * l2[:, None] - kn); hy = np.cross(d2, d1); hy = unit(hy) * np.sign((hy * R[:, f][:, :, 1]).sum(1))[:, None]; R[:, u] = aim(d1, hy); R[:, f] = aim(d2, hy); return R
def palmroll(R, want, w, lim=85):
    """Roll of the left hand (radians) that turns its palm towards want."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; rel = BR[f].T @ BR[h]; z0 = rel @ (BR[h].T @ PALM_L); an = np.radians(np.arange(-lim, lim + 1, 3)); d_ = np.einsum('nij,kj->nki', R[:, f], np.array([rv(np.array([a, 0, 0])) @ z0 for a in an])); return gf(an[(d_ @ unit(np.asarray(want, float))).argmax(1)], 2, mode='nearest') * w
def palmrollv(R, want, w, lim=95):
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; rel = BR[f].T @ BR[h]; z0 = rel @ (BR[h].T @ PALM_L); an = np.radians(np.arange(-lim, lim + 1, 3)); d_ = np.einsum('nij,kj->nki', R[:, f], np.array([rv(np.array([a, 0, 0])) @ z0 for a in an])); C = -(d_ * want[:, None]).sum(-1) + .03 * an ** 2; return gf(an[viterbi(C, 4, .02)], 1.5, mode='nearest') * w
PALM_L = unit(np.array(json.loads((P / 'work/grip.json').read_text())['L_palm']))
def calmrot(R, names, sig, w=1.):
    """Low pass over the turning of some joints; the ends stay."""
    from scipy.ndimage import gaussian_filter1d
    for nm in names:
        i = ix[nm]; q = Ro.from_matrix(R[:, i]).as_quat(); sg = np.sign((q[1:] * q[:-1]).sum(1)); sg[sg == 0] = 1; q[1:] *= np.cumprod(sg)[:, None]; q2 = gaussian_filter1d(q, sig, axis=0, mode='nearest'); u = np.broadcast_to(w, len(R))[:, None]; q2 = q * (1 - u) + q2 * u; R[:, i] = Ro.from_quat(q2).as_matrix()
    return R
def blend(R, root, R0, r0, w):
    for j in range(NJ): a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(full(len(R), R0[j])); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
exec(compile((P / 'scripts/clips_set.py').read_text(), 'clips_set.py', 'exec'))
np.savez_compressed(P / ('work/' + (__import__('os').environ.get('OUT') or ('fast' if __import__('os').environ.get('FAST') else 'clips')) + '.npz'), **{k: v for k, v in CL.items() if not (__import__('os').environ.get('OUT') and k.split('|')[0] not in ONLY + (['Dead'] if 'Death' in ONLY else []))}); [print(k, v) for k, v in INFO.items() if v]
