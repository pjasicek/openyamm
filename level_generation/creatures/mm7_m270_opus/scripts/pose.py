"""Posing tools for the staff lich: forward kinematics, donor tracks (trunk turns against the donor's own stand, limb directions), two-bone limbs, a
hand that holds the staff as a wrist can, finger poses. World matrices per joint, 30 fps, facing -Y."""
import json, math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d as gf
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent'].astype(int); Bp, BR = g['pos'], g['R']; NJ = len(NM); V, W, F, part = g['v'], g['w'], g['f'], g['part']; PARTS = [str(x) for x in g['parts']]
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); rel0 = np.array([BR[par[i]].T @ BR[i] if par[i] >= 0 else BR[i] for i in range(NJ)]); MX = np.diag([-1., 1, 1]); FPS = 30
unit = lambda x: np.asarray(x, float) / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rv(v): return Ro.from_rotvec(v).as_matrix()
def ax(k, a): a = np.atleast_1d(np.asarray(a, float)); q = np.zeros((len(a), 3)); q[:, k] = a; return rv(q)
def about(u, a): return rv(unit(u) * np.asarray(a)[..., None])
def ypr(yaw, pitch, roll): """Degrees: yaw to his left, pitch forward, roll to his right shoulder down... all about world axes."""; return ax(2, np.radians(yaw)) @ ax(0, np.radians(pitch)) @ ax(1, np.radians(roll))
def K(t, pts, s=0.0, loop=False):
    """Smooth curve through [(time, value or vector)]: natural cubic with monotone steps (no overshoot past the keys)."""
    x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float); r = PchipInterpolator(x, y, axis=0)(np.clip(t, x[0], x[-1])); return gf(r, s, axis=0, mode='nearest') if s else r
def KC(t, pts, s=0.0):
    """Cubic through the keys with free speed at them (a flowing path), at rest at both ends."""
    x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float); r = CubicSpline(x, y, axis=0, bc_type='clamped')(np.clip(t, x[0], x[-1])); return gf(r, s, axis=0, mode='nearest') if s else r
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)): A = np.einsum('njab,jcb->njac', R, BR); t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def limb(d, h): x = -unit(d); y = unit(h - x * (h * x).sum(-1, keepdims=True)); return np.stack([x, y, np.cross(x, y)], -1)
def smooth_R(R, s, loop=False):
    q = Ro.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(R.shape[:-2] + (4,)); sg = np.sign((q[1:] * q[:-1]).sum(-1)); sg[sg == 0] = 1; q[1:] *= np.cumprod(sg, 0)[..., None]
    if loop: e = np.sign((q[-1] * q[0]).sum(-1))[..., None]; m = len(q) - 1; q3 = np.concatenate([q[:-1] * e, q[:-1], q[:-1] * e]); q = gf(q3, s, axis=0)[m:2 * m]; q = np.concatenate([q, q[:1] * e])
    else: q = gf(q, s, axis=0, mode='nearest')
    return Ro.from_quat(unit(q).reshape(-1, 4)).as_matrix().reshape(R.shape)
def powR(R, k): """Part k of a turn (k number or per frame)."""; return rv(Ro.from_matrix(R).as_rotvec() * (np.asarray(k)[..., None] if np.ndim(k) else k))
CLIP = json.loads((P / 'work/donor_clips.json').read_text()); DN = {}
def donor(role, T=None, warp=None, mirror=True, loop=False, sm=.5):
    """Tracks of a donor clip (role -> work/donor_clips.json): D[bone] turns against its stand, d[...] limb directions, root shift in our size."""
    rig, clip, ref, pre, face = CLIP[role]; d = DN.setdefault(rig, np.load(P / f'work/donor_{rig}.npz')); n = [str(x) for x in d['names']]; t = d[clip + '|t']; R, p = d[clip + '|R'], d[clip + '|p']; T = T or t[-1]; m = round(T * FPS) + 1; tn = np.arange(m) / FPS; s = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / tn[-1]; s = np.clip(s, 0, t[-1])
    i = lambda b: n.index(pre + b); has = lambda b: pre + b in n; Fm = np.diag([-1., -1, 1]) if face < 0 else np.eye(3); M = MX if mirror else np.eye(3); out = {'D': {}, 't': tn, 'n': m}; r0, p0 = d[ref + '|R'][0], d[ref + '|p'][0]
    for b, c in (('pelvis', ('Pelvis',)), ('spine', ('Spine1', 'Spine')), ('chest', ('Spine3', 'Spine2', 'Spine1')), ('neck', ('Neck',)), ('head', ('Head',))):
        b_ = i(next(x for x in c if has(x))); q = R[:, b_] @ r0[b_].T; q = M @ Fm @ q @ Fm.T @ M; q = Slerp(t, Ro.from_matrix(q))(s).as_matrix(); out['D'][b] = smooth_R(q[:, None], sm, loop)[:, 0] if sm else q
    leg = lambda q: np.linalg.norm(q[i('L Thigh')] - q[i('L Calf')]) + np.linalg.norm(q[i('L Calf')] - q[i('L Foot')]) if has('L Thigh') else np.linalg.norm(q[i('L_Thigh')] - q[i('L_Calf')]) + np.linalg.norm(q[i('L_Calf')] - q[i('L_Foot')])
    k = (np.linalg.norm(Bp[ix['B_L_Thigh']] - Bp[ix['B_L_Calf']]) + np.linalg.norm(Bp[ix['B_L_Calf']] - Bp[ix['B_L_Foot']])) / leg(p0); at = lambda q: np.stack([np.interp(s, t, (q @ Fm.T @ M.T)[:, c]) for c in range(3)], -1); out['root'] = at(p[:, i('Pelvis')] - p0[i('Pelvis')]) * k; out['k'] = k; sep = ' ' if has('L Thigh') else '_'
    for S in 'LR':
        o = S if not mirror else 'RL'['LR'.index(S)]; j = lambda b: p[:, i(f'{o}{sep}{b}')]; hand = 'Hand' if has(f'{o}{sep}Hand') else 'Finger0'; out[S] = dict(u=unit(at(j('Forearm') - j('UpperArm'))), f=unit(at(j(hand) - j('Forearm'))), th=unit(at(j('Calf') - j('Thigh'))), sh=unit(at(j('Foot') - j('Calf'))), ankle=at(j('Foot')) * k)
    for b in ('Bone01', 'Ystaff'):
        if b in n: out['staff'] = Slerp(t, Ro.from_matrix(M @ R[:, n.index(b)]  @ (np.diag([-1., 1, 1]) if mirror else np.eye(3))))(s).as_matrix(); out['staff_p'] = at(p[:, n.index(b)]) * k
    return out
def thumb_of(n): return FING[n][4] if len(FING[n]) > 4 else (0., 0.)
def THUMB(fan, turn, k): return ax(2, np.radians(gf(fan, 1.2, mode='nearest')) * k) @ ax(0, np.radians(gf(turn, 1.2, mode='nearest')) * k)
class Body:
    """n frames, everything starts in the rest pose; trunk first, then clavicles, arms, legs, fingers."""
    def __init__(s, n): s.n = n; s.t = np.arange(n) / FPS; s.R = np.tile(BR, (n, 1, 1, 1)); s.root = np.tile(Bp[0], (n, 1)); s.jaw = np.zeros(n); s.dirty = True
    def sub(s, j):
        for i in range(NJ):
            if i != j and par[i] >= 0 and s.mark[par[i]]: s.mark[i] = True; s.R[:, i] = s.R[:, par[i]] @ rel0[i]
    def drop(s, name): s.mark = np.zeros(NJ, bool); s.mark[ix[name]] = True; s.sub(ix[name])
    def trunk(s, D, root):
        s.root = Bp[0] + root
        for b, q in (('B_Pelvis', 'pelvis'), ('B_Spine', 'spine'), ('B_Spine1', 'chest'), ('B_Neck', 'neck'), ('B_Head', 'head')): s.R[:, ix[b]] = D[q] @ BR[ix[b]]; s.drop(b)
    def pos(s): return fk(s.R, s.root)
    def clav(s, S, up, fwd):
        i = ix[f'B_{S}_Clavicle']; k = 1 if S == 'L' else -1; c = s.R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; w = ix[f'B_{S}_Wing']; up, fwd = up * .35, fwd * .35; s.R[:, i] = c @ ax(1, -np.radians(up) * k) @ ax(2, -np.radians(fwd) * k) @ BR[i]; s.R[:, w] = c @ ax(1, -np.radians(up) * k * .7) @ ax(2, -np.radians(fwd) * k * .7) @ BR[w]; s.drop(f'B_{S}_Clavicle')      # collar bone and shoulder plate move together: a freer collar bone comes through the plate
    def limb2(s, a, b, c, tip, pole):
        """Two bones a, b to the tip position of joint c; pole: where the middle joint points."""
        p = s.pos(); A = p[:, ix[a]]; l1, l2 = np.linalg.norm(loc[ix[b]]), np.linalg.norm(loc[ix[c]]); v = tip - A; L = np.linalg.norm(v, axis=1); Lc = np.clip(L, abs(l1 - l2) * 1.05, (l1 + l2) * .9985); s.over = max(getattr(s, 'over', 0), float((L - Lc).max())); u = v / L[:, None]; q = unit(pole - u * (pole * u).sum(1)[:, None]); ca = (l1 ** 2 + Lc ** 2 - l2 ** 2) / (2 * l1 * Lc); sa = np.sqrt(np.clip(1 - ca ** 2, 0, 1)); d1 = u * ca[:, None] + q * sa[:, None]; m = A + d1 * l1; d2 = unit(A + u * Lc[:, None] - m); h = np.cross(u, q); s.R[:, ix[a]] = limb(d1, h); s.R[:, ix[b]] = limb(d2, h); return m, d2
    def arm_dir(s, S, u, f, pole=None):
        h = np.cross(f, u) if pole is None else np.cross(u, pole); h = unit(h); s.R[:, ix[f'B_{S}_UpperArm']] = limb(u, h); s.R[:, ix[f'B_{S}_Forearm']] = limb(f, h)
    def hand(s, S, H, k=.85):
        """Sets the hand and rolls the forearm's twist joint after it."""
        f, h, tw, sl, ua = (ix[f'B_{S}_{x}'] for x in ('Forearm', 'Hand', 'ForearmTwist', 'Sleeve', 'UpperArm')); s.R[:, h] = H; q = Ro.from_matrix(np.einsum('nji,njk,lk->nil', s.R[:, f], H, rel0[h])).as_quat(); q = np.where(q[:, 3:] < 0, -q, q); a = np.unwrap(2 * np.arctan2(q[:, 0], q[:, 3])); a -= 2 * math.pi * np.round(np.median(a) / 2 / math.pi); s.R[:, tw] = s.R[:, f] @ ax(0, k * a); s.R[:, sl] = s.R[:, ua]; s.roll = getattr(s, 'roll', {}); s.roll[S] = np.degrees(a)
        for i in range(NJ):
            if NM[i].startswith((f'B_{S}_Finger', 'Socket_Palm_' + ('Left' if S == 'L' else 'Right'))) or (NM[i] == 'Staff' and S == 'L'): s.R[:, i] = s.R[:, par[i]] @ rel0[i]
    def free_hand(s, S, flex=0., side=0., roll=0.):
        """A free hand from the forearm: bends in degrees (flex to the palm, side to the thumb, roll about the forearm)."""
        h = ix[f'B_{S}_Hand']; z = np.zeros(s.n); k = 1 if S == 'L' else -1; s.hand(S, s.R[:, ix[f'B_{S}_Forearm']] @ ax(0, np.radians(roll + z) * k) @ rel0[h] @ ax(1, np.radians(flex + z)) @ ax(2, np.radians(side + z) * k))
    def grip(s, S, g_, d, pole, dev=20., rounds=7):
        """The hand S holds a shaft of direction d (thumb side = d) at the point g_: wrist, elbow and forearm follow."""
        h = ix[f'B_{S}_Hand']; o = HOLD[S]; el = None; A = s.pos()[:, ix[f'B_{S}_UpperArm']]; f = unit(g_ - A)
        for _ in range(rounds):
            c = (f * d).sum(1); e = unit(f - d * c[:, None]); ang = np.arcsin(np.clip(c, -1, 1)); lim = math.radians(dev); left = np.sign(ang) * np.maximum(np.abs(ang) - lim, 0); a = unit(e * np.cos(left)[:, None] + d * np.sin(left)[:, None]); sd = unit(d - a * (d * a).sum(1)[:, None]); y = sd * o['sy']; x = -a; z = np.cross(x, y); w = g_ - a * o['al'] - z * o['pa']; m, f2 = s.limb2(f'B_{S}_UpperArm', f'B_{S}_Forearm', f'B_{S}_Hand', w, pole); f = unit(f * .4 + f2 * .6)
        s.tilt = getattr(s, 'tilt', {}); s.tilt[S] = np.degrees(left); s.hand(S, np.stack([x, y, z], -1))
        if S == 'L': i = ix['Staff']; R0 = s.R[:, i]; y0 = R0[:, :, 1]; c = np.cross(y0, d); sn = np.linalg.norm(c, axis=1); s.R[:, i] = about(c + 1e-9, np.arctan2(sn, (y0 * d).sum(1))) @ R0
    def leg(s, S, ankle, foot, pole, toe=0.):
        s.limb2(f'B_{S}_Thigh', f'B_{S}_Calf', f'B_{S}_Foot', ankle, pole); s.R[:, ix[f'B_{S}_Foot']] = foot @ BR[ix[f'B_{S}_Foot']]; s.R[:, ix[f'B_{S}_Toe0']] = foot @ ax(0, np.zeros(s.n) + toe) @ BR[ix[f'B_{S}_Toe0']]
    def fingers(s, S, pts, lag=.02):
        """pts: [(time, pose)] of FING; bends per phalanx in degrees about the hinge."""
        k = 1 if S == 'L' else -1
        for f in range(5):
            t = s.t - lag * max(f - 1, 0); a = [np.interp(t, [q[0] for q in pts], [FING[q[1]][i][f] for q in pts]) for i in range(3)]; sp = np.interp(t, [q[0] for q in pts], [FING[q[1]][3] for q in pts]) * (0, 1.5, .5, -.5, -1.6)[f]
            for i in range(3):
                j = ix[f'B_{S}_Finger{f}{"" if i == 0 else i}']; q = ax(1, np.radians(gf(a[i], 1.2, mode='nearest'))); q = ax(2, np.radians(gf(sp, 1.2, mode='nearest')) * k) @ q if i == 0 else q; q = THUMB(np.interp(t, [q_[0] for q_ in pts], [thumb_of(q_[1])[0] for q_ in pts]), np.interp(t, [q_[0] for q_ in pts], [thumb_of(q_[1])[1] for q_ in pts]), k) @ q if f == 0 and i == 0 else q; s.R[:, j] = s.R[:, par[j]] @ rel0[j] @ q
    def wings(s):
        """The shoulder wing goes with the upper arm: part of its swing away from the stand, so the sleeve leaves through the opening."""
        c = s.R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T
        for S in WREF: u = np.einsum('nba,nb->na', c, -s.R[:, ix[f'B_{S}_UpperArm'], :, 0]); k = np.cross(WREF[S], u); a = np.arctan2(np.linalg.norm(k, axis=1), u @ WREF[S]); q = about(k + 1e-9, WING[S][1] * np.tanh(a * WING[S][0] / WING[S][1])); w = ix[f'B_{S}_Wing']; s.R[:, w] = c @ q @ c.transpose(0, 2, 1) @ s.R[:, w]
        for S, v in getattr(s, 'wext', {}).items(): w = ix[f'B_{S}_Wing']; s.R[:, w] = c @ rv(np.radians(v)) @ c.transpose(0, 2, 1) @ s.R[:, w]
    def done(s): s.wings(); i = ix['B_Jaw']; s.R[:, i] = s.R[:, ix['B_Head']] @ rel0[i] if False else (s.R[:, ix['B_Head']] @ BR[ix['B_Head']].T) @ ax(0, np.radians(s.jaw)) @ BR[i]; return s
hf = np.load(P / 'work/hand_frame.npz'); _h = ix['B_L_Hand']; _s = BR[_h].T @ (Bp[ix['Staff']] - Bp[_h]); HOLD = {'L': dict(al=-_s[0], pa=_s[2], sy=float(np.sign((BR[_h].T @ BR[ix['Staff']])[1, 1])))}; HOLD['R'] = dict(HOLD['L'], sy=-HOLD['L']['sy'])
# extra bend (thumb, index .. little) for the three joints, last number: fan of the fingers
FING = {'rest': ([0, 3, 12, 8, 19], [5, 10, 26, 17, 33], [4, 8, 17, 12, 23], 6, (-10., 0.)), 'open': ([-14, -12, -12, -10, -8], [0, 2, 2, 2, 4], [0, 2, 2, 2, 2], 6), 'grip': ([20, 40, 42, 44, 46], [26, 52, 50, 50, 50], [24, 36, 36, 36, 36], 0), 'claw': ([4, 2, 4, 6, 8], [16, 34, 36, 36, 36], [14, 26, 28, 28, 28], 7), 'deadL': ([2, 0, 10, 4, 18], [10, 8, 26, 14, 30], [6, 6, 14, 8, 18], 4), 'deadR': ([8, 12, 2, 14, 4], [4, 28, 10, 24, 12], [6, 16, 6, 14, 8], 3), 'limp': ([4, 8, 10, 12, 14], [6, 14, 16, 16, 18], [4, 10, 10, 10, 10], 1)}

if (P / 'work/grip.json').exists(): _g = json.loads((P / 'work/grip.json').read_text()); FING['grip'] = (_g['a'][0], _g['a'][1], _g['a'][2], 0, tuple(_g['thumb'])); FING['let'] = ([-10, -16, -16, -15, -14], [-4, 6, 6, 6, 6], [-4, 4, 4, 4, 4], 3, tuple(np.array(_g['thumb']) * .9))          # let: the hand opens round a shaft, the thumb still opposite the fingers
WREF, WING = {}, dict(L=(.60, math.radians(50)), R=(.30, math.radians(30)))          # upper arms of the stand in the chest's frame, filled by clips.py
