"""Step 2b: the cleric's body clips. Trunk, head and the legs' timing come from the donors (a robed caster, a robed walker); the arms are authored in the sprite's gestures on that timing (upper arm,
forearm, palm, wrist per key). Feet are solved on the floor. The cloth follows in sim.py. Writes work/body_clips.npz (30 fps, world matrices per body joint). Run with claude_shared/gltf_venv."""
import json, math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.interpolate import PchipInterpolator, CubicSpline
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); g = np.load(P / 'work/base.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
DC = json.loads((P / 'work/donor_clips.json').read_text())      # the donors' own clip names by role; not in git
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = np.array(PARTS)[g['part']]; base_ = np.char.partition(part, '.')[:, 0]; D_ = {n: np.load(P / f'work/donor_{n}.npz') for n in ('CASTER', 'WALKER')}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
def rv(v): return Ro.from_rotvec(np.atleast_2d(v)).as_matrix()
def rx(a): return rv(np.outer(np.atleast_1d(a), (1, 0, 0)))
def mm(a, b): return np.einsum('...ij,...jk->...ik', a, b)
def mv(a, b): return np.einsum('...ij,...j->...i', a, b)
def mix(A, B, w):
    """Rotations A towards B by share w, the short way."""
    a, b = Ro.from_matrix(A), Ro.from_matrix(np.broadcast_to(B, A.shape)); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.broadcast_to(w, len(A))[:, None])).as_matrix()
def minrot(a, b):
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c, axis=-1); w = np.arctan2(s, (a * b).sum(-1)); return Ro.from_rotvec(c / np.maximum(s, 1e-9)[:, None] * w[:, None]).as_matrix()
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + mv(R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = mm(R, BR.transpose(0, 2, 1)[None]); t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def under(i, a):
    while i >= 0:
        if i == a: return True
        i = par[i]
    return False
TRUNK = ('B_Pelvis', 'B_Spine', 'B_Chest', 'B_Neck', 'B_Head'); SOLE = base_ == 'Shoe'; CL = {}; S0 = None; FOOT_Z = Bp[ix['B_L_Foot'], 2]
legl = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']])
def curve(t, K, smooth=False):
    """Keys [(time, values...)]: monotone cubic (no overshoot) or a spline that passes the keys without stopping."""
    K = np.array(K, float); x = np.clip(t, K[0, 0], K[-1, 0]); return CubicSpline(K[:, 0], K[:, 1:], bc_type='clamped')(x) if smooth else PchipInterpolator(K[:, 0], K[:, 1:])(x)
class Clip:
    def __init__(s, src=None, clip=None, warp=None, dur=None, close=0, loop=False, chest=1.0, neck=1.0, head=1.0, hips=1.0):
        """Starts from the standing pose; trunk and head add the donor's turns against ITS standing pose (shares chest, neck, head, hips); root and feet travel by the legs' ratio.
        warp: [(new time, donor time)]; close: seconds from the donor's last key back to its first (loops)."""
        s.loop = loop; s.info = {}; s.name = ''
        if src is None: s.n = round(dur * 30) + 1; s.t = np.linspace(0, dur, s.n); s.R = np.repeat((S0['R'] if S0 else BR)[None], s.n, 0); s.root = np.repeat((S0['root'] if S0 else Bp[0])[None], s.n, 0); return
        d = D_[src]; dn = [str(x) for x in d['names']]; R, p, t = d[clip + '|R'], d[clip + '|p'], d[clip + '|t']; st = 'stand'; T = dur or warp[-1][0]; s.n = n = round(T * 30) + 1; s.t = np.linspace(0, T, n)
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        q = np.clip(PchipInterpolator(*zip(*warp))(s.t) if warp else s.t * t[-1] / T, 0, t[-1]); s.R = np.repeat(S0['R'][None], n, 0); J_ = {k: dn.index('Bip01 ' + k) for k in ('Pelvis', 'Neck', 'Head', 'L Foot', 'R Foot', 'L Thigh', 'L Calf')}; J_['Chest'] = dn.index('Bip01 Spine2'); Rq = lambda j: Slerp(t, Ro.from_matrix(R[:, j]))(q).as_matrix()
        lp = lambda A: (Ro.from_quat((lambda Q: np.concatenate([(x := gaussian_filter1d(Q[:-1], .9, axis=0, mode='wrap')), x[:1]]) if close else gaussian_filter1d(Q, 1.2, axis=0, mode='nearest'))(Clip.cont(Ro.from_matrix(A).as_quat()))).as_matrix())
        for n_, k, w in (('B_Pelvis', 'Pelvis', hips), ('B_Chest', 'Chest', chest), ('B_Neck', 'Neck', neck), ('B_Head', 'Head', head)):
            q0 = R[:-1, J_[k]].mean(0) if close else d[st + '|R'][0, J_[k]]; u_, _, v_ = np.linalg.svd(q0); q0 = u_ @ v_; D = lp(mm(Rq(J_[k]), q0.T[None])); s.R[:, ix[n_]] = mm(mix(np.repeat(np.eye(3)[None], n, 0), D, w), S0['R'][ix[n_]])
        nm = lambda a, b: np.linalg.norm(d['bind_p'][J_[a]] - d['bind_p'][J_[b]]); s.K = legl('L') / (nm('L Thigh', 'L Calf') + nm('L Calf', 'L Foot')); I = lambda j: np.stack([np.interp(q, t, p[:, j, c]) for c in range(3)], 1) * s.K; p0 = d[st + '|p'][0] * s.K; s.root = S0['root'] + I(J_['Pelvis']) - (p[:-1, J_['Pelvis']].mean(0) * s.K if close else p0[J_['Pelvis']]); s.foot = {o: I(J_[f'{o} Foot']) for o in 'LR'}; s.foot0 = {o: p0[J_[f'{o} Foot']] for o in 'LR'}; s.footR = {o: Rq(J_[f'{o} Foot']) for o in 'LR'}; s.ride()
    @staticmethod
    def cont(Q):
        for f in range(1, len(Q)):
            if Q[f] @ Q[f - 1] < 0: Q[f] = -Q[f]
        return Q
    def ride(s, sub=None):
        """Everything but trunk, legs and hands' own turns rides on its parent as in the standing pose."""
        T = S0['R'] if S0 else BR
        for i in range(NJ):
            if NM[i] not in TRUNK and (sub is None or i in sub): s.R[:, i] = mm(s.R[:, par[i]], (T[par[i]].T @ T[i])[None])
        return s
    def pos(s): return fk(s.R, s.root)
    def spine(s):
        """The waist joint shares the bend between hips and chest."""
        T = S0['R'] if S0 else BR; a, b, m = ix['B_Pelvis'], ix['B_Chest'], ix['B_Spine']; s.R[:, m] = mm(mix(mm(s.R[:, a], T[a].T[None]), mm(s.R[:, b], T[b].T[None]), .5) if s.n else 0, T[m][None]); return s
    def turn(s, n, v, w=1.0):
        """Extra turn (rotation vectors in degrees, world axes) of a joint and all under it."""
        q = rv(np.radians(np.broadcast_to(v, (s.n, 3))) * np.broadcast_to(w, s.n)[:, None])
        for i in range(NJ):
            if under(i, ix[n]): s.R[:, i] = mm(q, s.R[:, i])
        return s
    def reach(s, names, T, w=1.0, soft=.995):
        a, b, e = (ix[x] for x in names); p = s.pos(); A, C, E = p[:, a], p[:, b], p[:, e]; T = E + (T - E) * np.broadcast_to(w, s.n)[:, None]; l1, l2 = np.linalg.norm(loc[b]), np.linalg.norm(loc[e]); d = np.linalg.norm(T - A, axis=1); s.info['reach ' + names[2]] = round(float((d / (l1 + l2)).max()), 3); dm = np.minimum(d, soft * (l1 + l2)); u = unit(T - A); q = minrot(E - A, u); v = mv(q, C - A); h = unit(v - (v * u).sum(1)[:, None] * u); x = (l1 ** 2 - l2 ** 2 + dm ** 2) / (2 * dm); c = u * x[:, None] + h * np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))[:, None]; q1 = mm(minrot(v, c), q); q2 = mm(minrot(mv(q1, E - C), u * dm[:, None] - c), q1)
        for i in range(NJ):
            if under(i, a): s.R[:, i] = mm(q2 if under(i, b) else q1, s.R[:, i])
        return s
    def arms(s, K, smooth=False):
        """Authored arms. K[side]: [(time, upper arm dir, forearm dir, palm dir, wrist back in degrees)], directions in the chest's frame (standing chest = world)."""
        s.spine(); C = mm(s.R[:, ix['B_Chest']], (S0['R'] if S0 else BR)[ix['B_Chest']].T[None])
        for o, k_ in K.items():
            if not s.loop and s.t[-1] > .5: k_ = [k_[0], (k_[0][0] + .035, *k_[0][1:]), *k_[1:-1], (k_[-1][0] - .05, *k_[-1][1:]), k_[-1]]      # leaves the stand and comes back to it without a jerk
            q = curve(s.t, [(t, *unit(np.array(a, float)), *unit(np.array(b, float)), *unit(np.array(c, float)), e) for t, a, b, c, e in k_], smooth); U, F, N, e = (mv(C, unit(q[:, i:i + 3])) for i in (0, 3, 6)), None, None, np.radians(q[:, 9]); U, F, N = U
            u, f, h = (ix[f'B_{o}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); y = unit(np.cross(F, U)); s.R[:, u] = np.stack([-U, y, np.cross(-U, y)], -1); s.R[:, f] = np.stack([-F, y, np.cross(-F, y)], -1); N = unit(N - (N * F).sum(1)[:, None] * F); H = F * np.cos(e)[:, None] - N * np.sin(e)[:, None]; N = unit(np.cross(H, np.cross(N, H))); s.R[:, h] = np.stack([-H, np.cross(N, -H), N], -1); s.ride([i for i in range(NJ) if under(i, u) and i not in (u, f, h)])
        return s
    def fingers(s, o, curl, thumb=None, fan=0.0, lag=2.0):
        """curl in degrees per joint added to the modelled open hand (negative opens further), fan spreads the fingers; the little finger lags a little behind the forefinger."""
        curl = np.broadcast_to(curl, s.n).astype(float); curl = curl + 2 * np.maximum(1 - ss(0, .22, s.t), ss(s.t[-1] - .30, s.t[-1], s.t)) if not s.loop else curl
        thumb = curl * .5 if thumb is None else np.broadcast_to(thumb, s.n); fan = np.broadcast_to(fan, s.n); k = 1 if o == 'L' else -1
        for i in range(1, 6):
            c0 = thumb if i == 1 else curl * (1 + .08 * (i - 3)); f = np.arange(s.n); c = c0 if s.loop or s.n < 4 else np.interp(f - lag * (i - 1) / 4, f, c0)
            for x in range(1, 4):
                j = ix[f'B_{o}_Finger{i}{x}']; q = mm(s.R[:, par[j]], (BR[par[j]].T @ BR[j])[None]); a = np.radians(np.c_[0 * c, c * (1 if x < 3 else .7) if i > 1 else c, (k * fan * (3.4 - i) if x == 1 and i > 1 else 0 * c)]); s.R[:, j] = mm(q, Ro.from_rotvec(a).as_matrix())
        return s
    def feet(s, T=None, RT=None, w=1.0):
        for o in 'LR':
            i = ix[f'B_{o}_Foot']; s.reach((f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot'), np.repeat(S0['p'][i][None], s.n, 0) if T is None else T[o], w); s.R[:, i] = np.repeat(S0['R'][i][None], s.n, 0) if RT is None else RT[o]; s.R[:, ix[f'B_{o}_Toe0']] = s.R[:, i] @ (BR[i].T @ BR[ix[f'B_{o}_Toe0']])
        return s
    def knees(s, lie=None):
        """Planted feet: each knee stands over its foot as in the stand, whatever hips and trunk do (the leg turns about its own line from hip to ankle, so the foot stays). lie: 0..1 per frame, a man on his back holds the knees upwards."""
        def off(R, p, o):
            h, n, a = (p[:, ix[f'B_{o}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); u = unit(a - h); q = lambda v: unit(v - (v * u).sum(1)[:, None] * u); i = ix[f'B_{o}_Foot']; return u, q(n - h), q(mv(mm(R[:, i], BR[i].T[None]), np.array([0, -1., 0])[None].repeat(len(R), 0)))
        ang = lambda u, a, b: np.arctan2((u * np.cross(a, b)).sum(1), (a * b).sum(1)); p = s.pos()
        for o in 'LR':
            u, d, f = off(s.R, p, o)
            if lie is not None: up = np.array([(.12 if o == 'L' else -.12), -1., 1.]) - u * (u @ np.array([(.12 if o == 'L' else -.12), -1., 1.]))[:, None]; f = unit(f * (1 - lie[:, None]) + unit(up) * lie[:, None])
            u0, d0, f0 = off(S0['R'][None], S0['p'][None], o); q = rv(u * (ang(u0, f0, d0)[0] - ang(u, f, d))[:, None])
            for x in ('Thigh', 'Calf'): i = ix[f'B_{o}_{x}']; s.R[:, i] = mm(q, s.R[:, i])
        return s
    def ends(s, ein=.12, eout=.25):
        w = 1 - ss(0, ein, s.t) if ein else np.zeros(s.n)
        if eout: w = np.maximum(w, ss(s.t[-1] - eout, s.t[-1], s.t))
        for j in range(NJ): s.R[:, j] = mix(s.R[:, j], S0['R'][j], w)
        s.root = s.root * (1 - w[:, None]) + S0['root'] * w[:, None]; return s
    def donor_limbs(s, src, clip, q_t, legs=True, wrist=30):
        """Arms (and legs) exactly as the donor holds them, at donor times q_t; the wrist bends at most `wrist` degrees sideways."""
        d = D_[src]; dn = [str(x) for x in d['names']]; R, t = d[clip + '|R'], d[clip + '|t']
        for i in range(NJ):
            k = str(g['donor'][i])
            if k in dn and any(x in k for x in (('UpperArm', 'Forearm', 'Hand') + (('Thigh', 'Calf') if legs else ()))): Q = Clip.cont(Slerp(t, Ro.from_matrix(R[:, dn.index(k)]))(np.clip(q_t, 0, t[-1])).as_quat()); s.R[:, i] = Ro.from_quat(gaussian_filter1d(Q, 1.0, axis=0, mode='nearest')).as_matrix()
        for o in 'LR':
            f, h = ix[f'B_{o}_Forearm'], ix[f'B_{o}_Hand']; e, x = s.R[:, f][:, :, 0], s.R[:, h][:, :, 0]; c = np.degrees(np.arccos(np.clip((e * x).sum(1), -1, 1))); k = np.minimum(1, wrist * np.tanh(c / wrist) / np.maximum(c, 1e-6)); q = Ro.from_matrix(minrot(x, e)).as_rotvec() * (1 - k)[:, None]; s.R[:, h] = mm(rv(q), s.R[:, h])
        keep = [ix[f'B_{o}_{x}'] for o in 'LR' for x in ('UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf')]; s.ride([i for i in range(NJ) if i not in keep and not NM[i].endswith('Clavicle')]); return s
    def rolls(s):
        Q = lambda i: mm(s.R[:, i], BR[i].T[None])
        for o in 'LR':
            u, f, h = (ix[f'B_{o}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); c = ix['B_Chest']
            a = np.unwrap(twist(mm(mm(s.R[:, u].transpose(0, 2, 1), mm(Q(u), Q(c).transpose(0, 2, 1))), s.R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_UpperArmTwist']] = mm(s.R[:, u], rx(-.60 * a)); s.info['shoulder roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
            a = np.unwrap(twist(mm(mm(s.R[:, f].transpose(0, 2, 1), mm(Q(h), Q(f).transpose(0, 2, 1))), s.R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_ForearmTwist']] = mm(s.R[:, f], rx(.8 * a)); s.info['roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
        return s
    def put(s, name): s.name = name; s.spine(); s.rolls(); CL[name] = s; return s
# ---------------------------------------------------------------- the stand of the sprite: upright, both arms hanging open and half bent under the mantle
def rest_arm(o):
    u, f, h = (BR[ix[f'B_{o}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); F, H = -f[:, 0], -h[:, 0]; N = h[:, 2]; n = N - (N @ F) * F; n /= np.linalg.norm(n); return tuple(-u[:, 0]), tuple(F), tuple(n), math.degrees(math.atan2(-(H @ n), H @ F))
ARM = {o: rest_arm(o) for o in 'LR'}; print('rest arms', {o: [np.round(x, 2).tolist() for x in ARM[o]] for o in 'LR'})
STAND = lambda o, *ts: [(t, *ARM[o]) for t in ts]
c = Clip(dur=3.0, loop=True); w = 2 * math.pi * c.t / 3; br = np.sin(w); c.root = c.root + np.c_[.004 * np.sin(w + 1), .004 + 0 * br, -.008 + 0 * br]
c.turn('B_Chest', (-1, 0, 0)); c.turn('B_Head', (1, 0, 0)); c.turn('B_Chest', (1, 0, 0), -.9 * br); c.turn('B_Chest', (0, 1, 0), .5 * np.sin(w + 1)); c.turn('B_Head', (1, 0, 0), .7 * np.sin(w - .4))
K = {o: [(t, tuple(np.array(ARM[o][0]) + [0, 0, .014 * math.sin(2 * math.pi * t / 3 - .3)]), tuple(np.array(ARM[o][1]) + [0, -.02 * math.sin(2 * math.pi * t / 3 - .6), .020 * math.sin(2 * math.pi * t / 3 - .6)]), ARM[o][2], ARM[o][3] + 2 * math.sin(2 * math.pi * t / 3 - 1.2)) for t in np.linspace(0, 3, 13)] for o in 'LR'}; c.arms(K)
for o, k in (('L', 1), ('R', -1)): c.turn(f'B_{o}_Clavicle', (0, 1, 0), -k * .7 * br)
F0 = {o: np.repeat((Bp[ix[f'B_{o}_Foot']] * [.80, 1, 1] + [0, dy, 0])[None], c.n, 0) for o, dy in (('L', -.030), ('R', .020))}; S0 = {'R': c.R[0].copy(), 'root': c.root[0].copy(), 'p': c.pos()[0]}; r0 = {o: np.repeat((rv([0, 0, math.radians(a)])[0] @ BR[ix[f'B_{o}_Foot']])[None], c.n, 0) for o, a in (('L', 3), ('R', -5))}; c.feet(F0, r0)
for o in 'LR': c.fingers(o, 2 + 3 * np.sin(w - 1.0), 0, .5)
c.put('Standing'); S0 = {'R': c.R[0].copy(), 'root': c.root[0].copy(), 'p': c.pos()[0]}; print('stand', c.info)
POSES = {}
def head_limits(c, up, down, turn, roll=14):
    """The head against the rigid plate inside what a neck can do (degrees, soft stop); neck and head share the bend."""
    from scipy.spatial.transform import Rotation as Ro
    sp, nk, hd = ix['B_Chest'], ix['B_Neck'], ix['B_Head']; soft = lambda a, l: np.where(np.abs(a) > .6 * l, np.sign(a) * (.6 * l + .4 * l * np.tanh((np.abs(a) - .6 * l) / (.4 * l))), a)
    A = c.R[:, sp] @ BR[sp].T; e = Ro.from_matrix(A.transpose(0, 2, 1) @ c.R[:, hd] @ BR[hd].T).as_euler('zxy', degrees=True); e = np.c_[soft(e[:, 0], turn), np.where(e[:, 1] > 0, soft(e[:, 1], down), soft(e[:, 1], up)), soft(e[:, 2], roll)]; r = Ro.from_euler('zxy', e, degrees=True)
    N = A @ r.as_matrix() @ BR[hd]; q = N @ c.R[:, hd].transpose(0, 2, 1); c.R[:, nk] = A @ Ro.from_rotvec(r.as_rotvec() * .5).as_matrix() @ BR[nk]
    for k in range(NJ):
        if under(k, hd): c.R[:, k] = q @ c.R[:, k]
exec(open(P / 'scripts/acts.py').read())
if __name__ == '__main__':
    for n_, lim_ in (('Attack', (14, 14, 40)), ('Cast', (18, 14, 24)), ('Hit', (16, 10, 9)), ('Fidget', (18, 14, 22))):
        if n_ in CL: head_limits(CL[n_], *lim_)
    out = {}
    for n_ in ('Attack', 'Cast', 'Fidget', 'Hit'): CL[n_].knees()
    CL['Death'].knees(ss(.45, .70, CL['Death'].t))
    for n_, c in CL.items(): c.spine(); out |= {n_ + '|R': c.R, n_ + '|p': c.pos(), n_ + '|s': c.t[-1], n_ + '|v': getattr(c, 'v', 0.), n_ + '|loop': c.loop}; print(n_, c.n, 'frames', c.info)
    np.savez(P / 'work/body_clips.npz', **out)
