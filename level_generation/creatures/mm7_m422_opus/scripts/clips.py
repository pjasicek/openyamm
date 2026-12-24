"""Step 2c: the vampire's clips. Trunk, arms and legs start from the donors (work/donor_clips.json names rig and clip by role); feet, lunge and claw paths are
solved on top of them, so that soles stand still and the blow is one arc. Coat and cape: cloth.py. Writes work/clips.npz (30 fps, world matrices per joint).
ONLY=<clip> does one clip (clips.sh runs all of them at once). Run with claude_shared/gltf_venv."""
import json, math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator, CubicSpline
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
ROLE = json.loads((P / 'work/donor_clips.json').read_text())['role']; D_ = np.load(P / 'work/donor.npz'); DN = [str(x) for x in D_['names']]; DJ = [DN.index(str(x)) if str(x) in DN else -1 for x in g['donor']]
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = np.array(PARTS)[g['part']]; base_ = np.char.partition(part, '.')[:, 0]; SOLE = np.char.startswith(part, 'Shoe')
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
def rv(v): return Ro.from_rotvec(np.atleast_2d(v)).as_matrix()
def rx(a): return rv(np.outer(np.atleast_1d(a), (1, 0, 0)))
def mm(a, b): return np.einsum('...ij,...jk->...ik', a, b)
def mv(a, b): return np.einsum('...ij,...j->...i', a, b)
def minrot(a, b):
    """Least turn taking direction a to b, per frame."""
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c, axis=-1); w = np.arctan2(s, (a * b).sum(-1)); return Ro.from_rotvec(c / np.maximum(s, 1e-9)[:, None] * w[:, None]).as_matrix()
def twist(q):
    r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); follow = np.array([i for i in range(NJ) if str(g['donor'][i]) == ''])
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + mv(R[:, par[i]], loc[i])
    return p
def carry(R, only=None):                                   # joints without a donor ride on their parent
    for i in (follow if only is None else only): R[:, i] = mm(R[:, par[i]], BR[par[i]].T @ BR[i])
    return R
NZ_ = {}
def skin(R, p, sel=slice(None)):
    key = 'all' if isinstance(sel, slice) else np.asarray(sel).tobytes()
    if key not in NZ_: w = W[sel]; v = V[sel]; NZ_[key] = (len(v), [(i := np.flatnonzero(w[:, j] > 0), j, w[i, j][:, None], v[i] - Bp[j]) for j in range(NJ) if (w[:, j] > 0).any()])
    n, L = NZ_[key]; X = np.zeros((len(R), n, 3)); A = mm(R, BR.transpose(0, 2, 1)[None])
    for i, j, w, r in L: X[:, i] += w[None] * (np.matmul(r[None], A[:, j].transpose(0, 2, 1)) + p[:, j][:, None])
    return X
def under(i, a):
    while i >= 0:
        if i == a: return True
        i = par[i]
    return False
SUB = {n: [i for i in range(NJ) if under(i, ix[n])] for n in NM}; LL = {n: float(np.linalg.norm(loc[ix[n]])) for n in NM}; FOOT_Z = Bp[ix['B_L_Foot'], 2]; CL = {}; S0 = None
def spl(t, K, smooth=True):
    """Authored path [(time, x, y, z)]: passes the keys without stopping, zero speed at both ends."""
    K = np.array(K, float); return CubicSpline(K[:, 0], K[:, 1:], bc_type='clamped')(np.clip(t, K[0, 0], K[-1, 0])) if smooth else PchipInterpolator(K[:, 0], K[:, 1:])(np.clip(t, K[0, 0], K[-1, 0]))
def cur(t, K, sg=1.0): K = np.array(K, float); return gaussian_filter1d(PchipInterpolator(K[:, 0], K[:, 1])(np.clip(t, K[0, 0], K[-1, 0])), sg, mode='nearest')
class Clip:
    def __init__(s, src, warp=None, dur=None, loop=False, up=0., sg=1.1):
        """Donor clip at 30 fps. warp: [(new time, donor time)]; up: head and neck turned up (radians), the donors look down."""
        rig = src.rsplit('/', 1)[0]; R, p, t = D_[src + '|R'], D_[src + '|p'], D_[src + '|t']; T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; s.t = np.linspace(0, T, n); q = PchipInterpolator(*zip(*warp))(s.t) if warp else s.t * t[-1] / T; q = np.clip(q, 0, t[-1]); s.n = n; s.R = np.zeros((n, NJ, 3, 3)); s.info = {}; s.loop = loop; s.name = ''
        b = lambda k: DN.index('Bip01 ' + k); bp = D_[rig + '|bind_p']; nm = lambda a, c: np.linalg.norm(bp[b(a)] - bp[b(c)]); s.K = (LL['B_L_Calf'] + LL['B_L_Foot']) / (nm('L Thigh', 'L Calf') + nm('L Calf', 'L Foot')); P0 = D_[rig + '/stand|p'][0, b('Pelvis')]; ip = lambda x: np.stack([np.interp(q, t, x[:, c]) for c in range(3)], 1); s.root = (ip(p[:, b('Pelvis')]) - P0) * s.K + Bp[0]
        s.foot = {o: ip(p[:, b(f'{o} Foot')]) * s.K for o in 'LR'}
        for i in range(NJ):
            if DJ[i] < 0: continue
            Q = Slerp(t, Ro.from_matrix(R[:, DJ[i]]))(q).as_quat(); [Q.__setitem__(f, -Q[f]) for f in range(1, n) if Q[f] @ Q[f - 1] < 0]      # the donors' keys are 15 a second: take the ripple out
            if loop: Q = gaussian_filter1d(Q[:-1], .8, axis=0, mode='wrap'); Q = np.concatenate([Q, Q[:1]])
            elif sg: Q = gaussian_filter1d(Q, sg, axis=0, mode='nearest')
            s.R[:, i] = Ro.from_quat(Q).as_matrix()
        if loop: s.root[-1] = s.root[0]; [s.foot[o].__setitem__(-1, s.foot[o][0]) for o in 'LR']
        for n_, k in (('B_Head', 1), ('B_Neck', .4)): s.R[:, ix[n_]] = s.R[:, ix[n_]] @ rv([0, -up * k, 0])[0]
        s.footR = {o: s.R[:, ix[f'B_{o}_Foot']].copy() for o in 'LR'}; carry(s.R)
    def pos(s): return fk(s.R, s.root)
    def turn(s, names, axis, a, sub=True):
        """Turns joints (with what hangs on them) by a (radians, n or scalar) about a world axis."""
        q = rv(np.outer(np.broadcast_to(a, s.n), axis)); I = sorted({j for n in names for j in (SUB[n] if sub else [ix[n]])}); s.R[:, I] = np.einsum('nij,nkjl->nkil', q, s.R[:, I]); return s
    def bend(s, a, axis=(1, 0, 0), head=.45, pelvis=0.):
        """Bends the trunk by a (radians) about a world axis, spread over pelvis, three spine joints and neck; arms go with the chest, the head keeps a share. Legs stay."""
        a = np.broadcast_to(a, s.n); legs = {j for o in 'LR' for j in SUB[f'B_{o}_Thigh']}
        for i, n in enumerate(NM):
            if i in legs: continue
            f = pelvis if n == 'B_Pelvis' else pelvis + (1 - pelvis) * (.33 if n == 'B_Spine' else .67) if n in ('B_Spine', 'B_Spine1') else head if under(i, ix['B_Head']) else (1 + head) / 2 if n == 'B_Neck' else pelvis if n.startswith('Skirt') else 1
            if f: s.R[:, i] = mm(rv(np.outer(a * f, axis)), s.R[:, i])
        return s
    def toward(s, names, k):
        """These joints keep share (1-k) of their turn away from the standing pose."""
        for n in names: i = ix[n]; a = Ro.from_matrix(s.R[:, i]); b = Ro.from_matrix(np.repeat(S0['R'][i][None], s.n, 0)); s.R[:, i] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.reshape(k, (-1, 1)))).as_matrix()
        carry(s.R); return s
    def steady(s, trunk=.35, head=.35):
        """Loops: each spine bone's own line keeps only this share of its sideways swing about the cycle's mean; collar bones go with the chest."""
        for a, b, k in (('B_Spine', 'B_Spine1', trunk), ('B_Spine1', 'B_Spine2', trunk), ('B_Spine2', 'B_Neck', trunk), ('B_Neck', 'B_Head', trunk), ('B_Head', None, head)):
            i = ix[a]; d = unit(mv(s.R[:, i], loc[ix[b]] if b else BR[i].T @ np.array([0, 0, 1.]))); t = d.copy(); m = d[:-1, 0].mean(); t[:, 0] = m + (d[:, 0] - m) * k; t[:, 1] = (d[:, 1] - d[:-1, 1].mean()) * (1 if b else .55) + d[:-1, 1].mean(); q = minrot(d, t)
            for j in [i] + ([ix['B_L_Clavicle'], ix['B_R_Clavicle']] if a == 'B_Spine2' else []): s.R[:, j] = mm(q, s.R[:, j])
        carry(s.R); return s
    def ends(s, ein=.15, eout=.25):
        w = 1 - ss(0, ein, s.t) if ein else np.zeros(s.n); w = np.maximum(w, ss(s.t[-1] - eout, s.t[-1], s.t)) if eout else w
        for j in range(NJ): a = Ro.from_matrix(s.R[:, j]); b = Ro.from_matrix(np.repeat(S0['R'][j][None], s.n, 0)); s.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
        s.root = s.root * (1 - w[:, None]) + S0['root'] * w[:, None]; return s
    def reach(s, names, T, w=1.0, pole=None, pw=1.0):
        """Two-bone reach: the end joint comes to T (n,3); the bend keeps its side or, with pole (n,3 direction), turns to it by share pw."""
        a, b, e = (ix[x] for x in names); p = s.pos(); A, C, E = p[:, a], p[:, b], p[:, e]; T = E + (T - E) * np.reshape(np.broadcast_to(w, s.n), (-1, 1)); l1, l2 = np.linalg.norm(loc[b]), np.linalg.norm(loc[e]); d = np.linalg.norm(T - A, axis=1); s.info['reach ' + names[2]] = round(float((d / (l1 + l2)).max()), 3); dm = np.minimum(d, .995 * (l1 + l2)); u = unit(T - A); q = minrot(E - A, u); v = mv(q, C - A); h = v - (v * u).sum(1)[:, None] * u; h = unit(h)
        if pole is not None:
            pl = np.broadcast_to(pole, (s.n, 3)); pl = unit(pl - (pl * u).sum(1)[:, None] * u); an = np.arctan2((np.cross(h, pl) * u).sum(1), (h * pl).sum(1)) * np.broadcast_to(pw, s.n); Q = rv(u * an[:, None]); h = mv(Q, h); q = mm(Q, q); v = mv(q, C - A)
        x = (l1 ** 2 - l2 ** 2 + dm ** 2) / (2 * dm); c = u * x[:, None] + h * np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))[:, None]; q1 = mm(minrot(v, c), q); q2 = mm(minrot(mv(q1, E - C), u * dm[:, None] - c), q1)
        for i in SUB[names[0]]: s.R[:, i] = mm(q2 if i in SUB[names[1]] else q1, s.R[:, i])
        return s
    def feet(s, T=None, RT=None, w=1.0, pole=None):
        """Legs to foot targets (default: the standing feet), soles as given (default flat, as he stands)."""
        for o in 'LR':
            t = np.repeat(S0['p'][ix[f'B_{o}_Foot']][None], s.n, 0) if T is None else T[o]; s.reach((f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot'), t, w, pole); r = np.repeat(S0['R'][ix[f'B_{o}_Foot']][None], s.n, 0) if RT is None else RT[o]; s.R[:, ix[f'B_{o}_Foot']] = r; s.R[:, ix[f'B_{o}_Toe0']] = r @ (BR[ix[f'B_{o}_Foot']].T @ BR[ix[f'B_{o}_Toe0']])
        return s
    def hand(s, o, palm=None, ext=0., side=0., w=1.0, lim=30):
        """Hand from the forearm: bent back by ext, to the little finger by side (degrees), palm turned to the world direction `palm`; w: share against the donor's hand,
        whose wrist never bends further than lim degrees."""
        f, h = ix[f'B_{o}_Forearm'], ix[f'B_{o}_Hand']; e, x = s.R[:, f][:, :, 0], s.R[:, h][:, :, 0]; c = np.degrees(np.arccos(np.clip((e * x).sum(1), -1, 1))); k = np.minimum(1, lim * np.tanh(c / lim) / np.maximum(c, 1e-6)); q = Ro.from_matrix(minrot(x, e)).as_rotvec() * (1 - k)[:, None]; H = mm(rv(q), s.R[:, h])
        if palm is not None:
            pl = np.broadcast_to(np.asarray(palm, float), (s.n, 3)); z = unit(pl - (pl * e).sum(1)[:, None] * e); y = np.cross(z, e); G = np.stack([e, y, z], -1); G = G @ rv(np.outer(np.radians(np.broadcast_to(-np.asarray(ext, float), s.n)), (0, 1, 0))) @ rv(np.outer(np.radians(np.broadcast_to(side, s.n)), (0, 0, 1))); a = Ro.from_matrix(H); b = Ro.from_matrix(G); H = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.reshape(np.broadcast_to(w, s.n), (-1, 1)))).as_matrix()
        s.R[:, h] = H; carry(s.R, SUB[f'B_{o}_Hand'][1:]); return s
    def rolls(s):
        Q = lambda i: mm(s.R[:, i], BR[i].T)
        for o in 'LR':
            u, f, h = (ix[f'B_{o}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); c = par[u]
            a = np.unwrap(twist(mm(mm(s.R[:, u].transpose(0, 2, 1), mm(Q(u), Q(c).transpose(0, 2, 1))), s.R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_UpperArmTwist']] = mm(s.R[:, u], rx(-.55 * a)); s.info['arm roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
            a = np.unwrap(twist(mm(mm(s.R[:, f].transpose(0, 2, 1), mm(Q(h), Q(f).transpose(0, 2, 1))), s.R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_ForearmTwist']] = mm(s.R[:, f], rx(.8 * a)); s.info['roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
        return s
    def fingers(s, o, curl, thumb=None, fan=0.0, hook=0.0):
        """Curl in degrees per joint (n or scalar) added to the modelled claw; fan spreads the fingers; hook bends the outer joints and lays the knuckles back."""
        curl = np.broadcast_to(curl, s.n); thumb = curl * .5 if thumb is None else np.broadcast_to(thumb, s.n); fan = np.broadcast_to(fan, s.n); hook = np.broadcast_to(hook, s.n); k = 1 if o == 'R' else -1
        for i in range(1, 6):
            for x in range(1, 4): j = ix[f'B_{o}_Finger{i}{x}']; q = mm(s.R[:, par[j]], BR[par[j]].T @ BR[j]); c = thumb + hook * (.5 if x > 1 else 0) if i == 1 else curl * (1 + .10 * (i - 3)) + hook * (-.45, 1, .8)[x - 1]; a = np.radians(np.c_[0 * c, c, (fan * (3.4 - i) * k if x == 1 and i > 1 else 0 * c)]); s.R[:, j] = mm(q, Ro.from_rotvec(a).as_matrix())
        return s
    def jaw(s, a): j = ix['B_Jaw']; h = ix['B_Head']; s.R[:, j] = mm(s.R[:, h], BR[h].T @ BR[j]) @ rv(np.outer(np.radians(np.broadcast_to(a, s.n)), (0, 1, 0))); return s
    def ground(s, share=1.0, sg=1.2): z = skin(s.R, s.pos(), SOLE)[..., 2].min(1); s.root[:, 2] -= share * (gaussian_filter1d(z, sg, mode='wrap' if s.loop else 'nearest') if sg else z); return s
    def put(s, name): s.name = name; s.rolls(); CL[name] = s; return s
ARM = lambda o: (f'B_{o}_UpperArm', f'B_{o}_Forearm', f'B_{o}_Hand'); TRUNK = ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head', 'B_L_Clavicle', 'B_R_Clavicle')
# ---------------------------------------------------------------- standing: left foot ahead, arms off the hips, claws half open (sprite)
c = Clip(ROLE['stand'], dur=3.0, loop=True); br = np.sin(2 * math.pi * c.t / 3); c.R[:] = c.R[:1]; c.R[:, 0] = BR[0]; c.bend(-.02 + .014 * br, head=.2); c.bend(math.radians(-7), axis=(0, 0, 1), head=-.3, pelvis=.6); [c.turn([f'B_{o}_Clavicle'], (0, 1, 0), -.018 * br * k) for o, k in (('L', 1), ('R', -1))]
FT = {'L': np.array([.128, -.158, FOOT_Z]), 'R': np.array([-.122, .150, FOOT_Z])}; YAW = {'L': math.radians(10), 'R': math.radians(-24)}; RF = {}
for o in 'LR': f_ = np.array([math.sin(YAW[o]), -math.cos(YAW[o]), 0]); RF[o] = np.repeat(np.c_[[0, 0, 1.], np.cross(f_, [0, 0, 1.]), f_][None], c.n, 0)
hipz = min(math.sqrt((.975 * (LL['B_L_Calf'] + LL['B_L_Foot'])) ** 2 - ((loc_ := (Bp[ix[f'B_{o}_Thigh']] - FT[o]))[:2] ** 2).sum()) + FOOT_Z - Bp[ix[f'B_{o}_Thigh'], 2] for o in 'LR'); c.root = np.repeat((Bp[0] + [0, 0, hipz])[None], c.n, 0) + np.c_[.004 * np.sin(2 * math.pi * c.t / 3 + 1), 0 * br, .0015 * br]; print('hips down mm', round(1000 * hipz))
c.feet({o: np.repeat(FT[o][None], c.n, 0) for o in 'LR'}, RF); HR0, HL0 = np.array([-.285, -.080, .875]), np.array([.312, -.205, .893])
c.reach(ARM('R'), HR0 + np.c_[0 * br, 0 * br, .003 * br], pole=(-.55, .8, 0)); c.reach(ARM('L'), HL0 + np.c_[0 * br, 0 * br, .003 * br], pole=(.6, .8, 0)); c.hand('R', (.62, .45, -.2), 6); c.hand('L', (-.62, .45, -.35), 8); c.fingers('R', 4 + 2 * br, 0); c.fingers('L', 0 + 2 * br, 0); c.jaw(0 + .6 * br); c.put('Standing'); S0 = {'R': c.R[0].copy(), 'root': c.root[0].copy(), 'p': c.pos()[0]}; print('stand', c.info)
def settle_hands(c, R=(4, 0), L=(0, 0)): c.fingers('R', *R); c.fingers('L', *L); return c
# ---------------------------------------------------------------- attack: the left knee comes up with the claw, long lunge, rake down across the front, step back
AT = [(0, 0), (.20, .05), (.46, .15), (.60, .235), (.70, .30), (.82, .42), (.95, .52), (1.6, .56)]; c = Clip(ROLE['attack'], AT); t = c.t; STEP = .44; LAND = .62
c.toward(TRUNK + ARM('R'), 1 - ss(0, .30, t) * ss(1.55, 1.05, t)); c.toward(ARM('L') + tuple(n for n in NM if 'Thigh' in n or 'Calf' in n), 1.)
lun = cur(t, [(0, 0), (.30, -.10), (.44, -.02), (LAND, .82), (.72, 1.0), (.88, 1.03), (1.02, .92), (1.32, .10), (1.46, 0), (1.6, 0)]); c.root = np.repeat(S0['root'][None], c.n, 0); c.root[:, 1] -= .235 * lun; c.root[:, 2] += cur(t, [(0, 0), (.26, -.012), (.42, .008), (.54, -.030), (.72, -.150), (.86, -.165), (1.02, -.125), (1.30, -.030), (1.46, -.012), (1.6, 0)]); c.root[:, 0] += cur(t, [(0, 0), (.32, -.055), (.46, -.05), (LAND, .0), (1.0, .01), (1.25, -.03), (1.6, 0)])
c.bend(cur(t, [(0, 0), (.34, -.10), (.46, -.13), (.60, .10), (.72, .38), (.86, .52), (.98, .44), (1.28, .05), (1.6, 0)]), head=.68, pelvis=.40); c.bend(cur(t, [(0, 0), (.30, -.24), (.46, -.34), (.60, .04), (.72, .44), (.86, .50), (1.02, .34), (1.30, .02), (1.6, 0)], 1.4), axis=(0, 0, 1), head=.0, pelvis=.40); lk = cur(t, [(0, 0), (.50, 0), (.72, .28), (.86, .38), (1.00, .33), (1.28, .05), (1.6, 0)]); c.turn(['B_Neck'], (1, 0, 0), -.24 * lk); c.turn(['B_Head'], (1, 0, 0), -.26 * lk)      # the face stays on the target
F = {'L': spl(t, [(0, *FT['L']), (.02, *FT['L']), (.10, FT['L'][0], FT['L'][1], FOOT_Z + .055), (.24, FT['L'][0] + .006, FT['L'][1] - .015, FOOT_Z + .115), (.42, FT['L'][0] + .004, FT['L'][1] - .10, FOOT_Z + .175), (LAND, FT['L'][0], FT['L'][1] - STEP, FOOT_Z + .012), (.66, FT['L'][0], FT['L'][1] - STEP, FOOT_Z)], False), 'R': np.repeat(FT['R'][None], c.n, 0)}
back = spl(t, [(1.00, FT['L'][0], FT['L'][1] - STEP, FOOT_Z), (1.20, FT['L'][0] + .004, FT['L'][1] - STEP * .55, FOOT_Z + .085), (1.40, *FT['L']), (1.41, *FT['L'])], False); F['L'] = np.where((t > 1.0)[:, None], back, F['L']); tilt = cur(t, [(0, 0), (.06, .04), (.14, .30), (.24, .50), (.40, .30), (.56, -.28), (LAND, -.20), (.68, 0), (1.0, 0), (1.10, -.25), (1.28, -.22), (1.40, 0), (1.6, 0)], .6); heel = cur(t, [(0, 0), (.42, .02), (.58, .42), (.74, .86), (.96, .86), (1.14, .42), (1.32, 0), (1.6, 0)])
def pitch(o, a, toe=False):
    """The sole of foot o tipped by a (radians, heel up): rolls over the ball of the foot, which stays on the ground."""
    i = ix[f'B_{o}_Foot']; R0 = S0['R'][i]; y = R0 @ np.array([0, -1., 0]); return rv(np.outer(a, np.cross([0, 0, 1.], R0[:, 2]) * 1.0)) @ R0
RT = {'L': pitch('L', tilt), 'R': pitch('R', heel)}; ball = S0['p'][ix['B_R_Toe0']] - S0['p'][ix['B_R_Foot']]; F['R'] = F['R'] + ball - mv(RT['R'] @ S0['R'][ix['B_R_Foot']].T, np.repeat(ball[None], c.n, 0)); c.feet(F, RT, pole=(0.05, -1, .15)); c.R[:, ix['B_R_Toe0']] = S0['R'][ix['B_R_Toe0']]
p = c.pos(); sh = p[:, ix['B_R_UpperArm']]; off = spl(t, [(0, *(S0['p'][ix['B_R_Hand']] - S0['p'][ix['B_R_UpperArm']])), (.20, -.33, -.10, -.06), (.34, -.24, .02, .28), (.47, -.05, .02, .425), (.60, .10, -.32, .30), (.70, .155, -.43, .02), (.80, .17, -.30, -.27), (.92, .00, -.30, -.40), (1.08, -.24, -.22, -.38), (1.32, *(S0['p'][ix['B_R_Hand']] - S0['p'][ix['B_R_UpperArm']])), (1.6, *(S0['p'][ix['B_R_Hand']] - S0['p'][ix['B_R_UpperArm']]))], False)
WR = gaussian_filter1d(sh + off, 1.0, axis=0, mode='nearest'); c.reach(ARM('R'), WR, pole=spl(t, [(0, -.55, .8, 0), (.34, -.9, .3, -.4), (.47, -.8, -.3, .0), (.70, -.8, 0, -.5), (.92, -.8, .5, .2), (1.3, -.55, .8, 0), (1.6, -.55, .8, 0)], False))
sl = p[:, ix['B_L_UpperArm']]; l0 = S0['p'][ix['B_L_Hand']] - S0['p'][ix['B_L_UpperArm']]; ofl = spl(t, [(0, *l0), (.18, .02, -.34, -.20), (.34, -.04, -.36, -.12), (.50, .26, -.22, -.36), (.64, .34, .18, -.28), (.80, .20, .42, .02), (.95, .20, .41, .0), (1.12, .25, .22, -.36), (1.36, *l0), (1.6, *l0)], False); c.reach(ARM('L'), gaussian_filter1d(sl + ofl, 1.7, axis=0, mode='nearest'), pole=spl(t, [(0, .6, .8, 0), (.30, .9, .2, -.5), (.64, .8, -.2, .3), (.88, .6, -.2, .7), (1.3, .6, .8, 0), (1.6, .6, .8, 0)], False))
c.hand('R', spl(t, [(0, .62, .45, -.2), (.22, .3, -.8, -.3), (.46, .25, -1, .0), (.60, .1, -.7, -.7), (.72, .1, .2, -1), (.88, .3, .95, -.2), (1.25, .62, .45, -.2), (1.6, .62, .45, -.2)], False), cur(t, [(0, 6), (.30, 25), (.48, 38), (.62, 26), (.76, -8), (.92, -18), (1.3, 6), (1.6, 6)])); c.hand('L', spl(t, [(0, -.62, .45, -.35), (.30, .0, -.2, -1), (.60, -.5, .3, -.6), (.86, -.2, .1, -1), (1.3, -.62, .45, -.35), (1.6, -.62, .45, -.35)], False), cur(t, [(0, 8), (.3, 18), (.8, 22), (1.3, 8), (1.6, 8)]))
c.fingers('R', cur(t, [(0, 4), (.40, -4), (.62, 0), (.80, 12), (.95, 14), (1.35, 4), (1.6, 4)]), cur(t, [(0, 0), (.4, -10), (.8, 8), (1.35, 0), (1.6, 0)]), cur(t, [(0, 0), (.4, 6), (.7, 6), (1.2, 0), (1.6, 0)]), cur(t, [(0, 0), (.36, 26), (.72, 30), (.95, 16), (1.35, 0), (1.6, 0)])); c.fingers('L', cur(t, [(0, 0), (.3, 8), (.8, -6), (1.35, 0), (1.6, 0)]), 0); c.jaw(cur(t, [(0, 0), (.34, 3), (.56, 13), (.80, 14), (1.05, 5), (1.4, 0), (1.6, 0)])); c.blow = .72; c.wind = .8; c.drag = (.962, .950); c.ends(.16, .20); c.put('Attack')
# ---------------------------------------------------------------- hit: thrown back from the waist, claw up before the face; fidget: leans forward and scents, then straightens
c = Clip(ROLE['hit'], [(0, 0), (.12, .14), (.24, .27), (.38, .42), (.80, 1.10)], up=0); t = c.t; c.toward(TRUNK + ARM('L') + ARM('R'), .30 + .70 * ss(.34, .74, t) * (t > .3)); c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - c.root[0, :2]) * .55; c.root[:, 2] = S0['root'][2] - .035 * np.sin(math.pi * np.clip(t / .66, 0, 1)) ** 2; c.feet(); c.hand('R'); c.hand('L'); settle_hands(c, (4 - 14 * np.exp(-((t - .22) / .12) ** 2), 0), (-12 * np.exp(-((t - .24) / .12) ** 2), 0)); c.jaw(12 * np.exp(-((t - .20) / .14) ** 2)); c.turn(['B_R_UpperArm'], (0, 0, 1), .42 * ss(.02, .14, t) * ss(.62, .42, t)); c.ends(.14, .26); c.feet(); c.put('Hit')
c = Clip(ROLE['fidget'], dur=2.8); t = c.t; c.toward(TRUNK + ARM('L') + ARM('R'), .22); c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - c.root[0, :2]) * .6; c.root[:, 2] = S0['root'][2] - .02 * ss(.1, .6, t) * ss(2.6, 1.8, t); k = ss(.35, .75, t) * ss(1.35, 1.0, t); k2 = ss(1.25, 1.65, t) * ss(2.35, 1.95, t); c.turn(['B_Head'], (0, 0, 1), math.radians(18) * k - math.radians(16) * k2); c.feet(); c.hand('R'); c.hand('L'); settle_hands(c, (4 + 14 * np.sin(math.pi * np.clip((t - .5) / 1.2, 0, 1)) ** 2, 0), (16 * np.sin(math.pi * np.clip((t - .7) / 1.2, 0, 1)) ** 2, 0)); c.jaw(6 * k + 9 * k2); c.turn(['B_L_UpperArm'], (0, 1, 0), -.07 * ss(.9, 1.3, t) * ss(1.95, 1.55, t)); c.ends(.30, .45); c.feet(); c.put('Fidget')
# ---------------------------------------------------------------- walk, run, sprint
def gait(role, dur, up, mid_y, drop, tip=.3, trunk=.35, head=.35, arms=1.0):
    c = Clip(ROLE[role], dur=dur, loop=True, up=up); c.steady(trunk, head); T = {}; m = np.mean([c.foot[o][:-1].mean(0) for o in 'LR'], 0)
    for o, k in (('L', 1), ('R', -1)): q = c.foot[o]; T[o] = np.c_[.10 * k + 0 * q[:, 0], mid_y + (q[:, 1] - m[1]), FOOT_Z + 0 * q[:, 2]]
    c.root[:, :2] = (c.root[:, :2] - c.root[:-1, :2].mean(0)) + [0, Bp[0, 1]]; zr = c.root[:, 2]; c.root[:, 2] = Bp[0, 2] - drop + .70 * (zr - zr[:-1].mean()); return c, T
def steps(c, T, v, ST, lift, wide, y_mid, up=.42, down=-.24):
    """Authored steps on the donor's timing: a planted foot moves back at exactly v (m/s), lands on the heel, rolls flat, leaves over the ball; the swing joins with matching speed."""
    n = c.n - 1; cyc = c.t[-1]; ph = {o: int(np.argmin(T[o][:-1, 1])) / n for o in 'LR'}; d = ((ph['R'] - ph['L'] + .5) % 1 - .5) % 1; mid = ph['L'] + d / 2; ph = {'L': mid - .25, 'R': mid + .25} if abs(d - .5) < .25 else ph; L_ = v * ST * cyc; F, R, TO = {}, {}, {}
    for o, k in (('L', 1), ('R', -1)):
        i = ix[f'B_{o}_Foot']; y_ = math.radians(7) * k; f_ = np.array([math.sin(y_), -math.cos(y_), 0]); Rf = np.c_[[0, 0, 1.], np.cross(f_, [0, 0, 1.]), f_]; r = Rf @ loc[ix[f'B_{o}_Toe0']]; hl = np.array([-r[0] * .5, -r[1] * .45, -FOOT_Z]); r0 = r.copy()
        def pose(u):                                       # u: share of the stance; ankle and pitch (heel up positive)
            th = down * (1 - ss(0, .16, u)) + up * ss(.60, 1.0, u) ** 1.3; b = np.array([wide * k, y_mid - L_ / 2 + L_ * u + r0[1], FOOT_Z + r0[2]]); M = rx(th)[0]
            if th >= 0: return b - M @ r0, th
            h = b - r0 + hl; return h - M @ hl, th
        a0, t0 = pose(0.); a1, t1 = pose(1.); e = 1e-3; V0 = (pose(1.)[0] - pose(1 - e)[0]) / e / ST; V1 = (pose(e)[0] - pose(0.)[0]) / e / ST; P_, A, S_ = [], [], []
        for f in range(c.n):
            u = (f / n - ph[o]) % 1.0
            if u <= ST: p_, th = pose(u / ST); S_.append(th if th > 0 else 0.)
            else:
                q = (u - ST) / (1 - ST); w = 1 - ST; p_ = (2 * q ** 3 - 3 * q ** 2 + 1) * a1 + (q ** 3 - 2 * q ** 2 + q) * V0 * w * .8 + (3 * q ** 2 - 2 * q ** 3) * a0 + (q ** 3 - q ** 2) * V1 * w * .8; p_[2] = a1[2] * (1 - ss(0, .7, q)) + a0[2] * ss(0, .7, q) + lift * math.sin(math.pi * min(1, q * 1.05)) ** 1.4; th = t1 * (1 - ss(0, .62, q)) + t0 * ss(.45, .95, q); S_.append(t1 * (1 - ss(0, .30, q)))
            P_.append(p_); A.append(th)
        F[o] = np.array(P_); R[o] = mm(rx(np.array(A)), np.repeat(Rf[None], c.n, 0)); TO[o] = np.array(S_)
    c.feet(F, R)
    for o in 'LR': i = ix[f'B_{o}_Toe0']; c.R[:, i] = mm(rx(-TO[o]), c.R[:, i])
    c.info['ground speed m/s, stance m, stride m'] = (round(v, 2), round(L_, 2), round(v * cyc, 3)); return F
def hips_up(c, F, reach=.990):
    """No leg is stretched further than reach: the hips come down where a step would ask for more."""
    p = c.pos(); L_ = reach * (LL['B_L_Calf'] + LL['B_L_Foot']); d = np.zeros(c.n)
    for o in 'LR': r = p[:, ix[f'B_{o}_Thigh']] - F[o]; d = np.maximum(d, r[:, 2] - np.sqrt(np.maximum(L_ ** 2 - (r[:, :2] ** 2).sum(1), .01)))
    c.info['hips lowered mm'] = round(float(d.max() * 1000)); q = np.maximum.reduce([np.roll(d[:-1], k) for k in (-1, 0, 1)]); q = .45 * q + .55 * q.max(); c.root[:-1, 2] -= gaussian_filter1d(q, 1.2, mode='wrap'); c.root[-1] = c.root[0]; return c
def arms_out(c, a, fwd=0.): [c.turn([f'B_{o}_UpperArm'], (0, 1, 0), -a * k) for o, k in (('L', 1), ('R', -1))]; [c.turn([f'B_{o}_UpperArm'], (1, 0, 0), -fwd) for o in 'LR' if fwd]; return c
def go(name, role, dur, v, ST, lift, wide, mid, drop, up, un, dn, wind, drag=None, out=.10, lean=0., curl=(6, 4), jaw=0., trunk=.35, head=.35):
    c, T = gait(role, dur, up, mid, drop, trunk=trunk, head=head); c.bend(lean, head=.2, pelvis=.3); F = steps(c, T, v, ST, lift, wide, mid, un, dn); hips_up(c, F); F = steps(c, T, v, ST, lift, wide, mid, un, dn); arms_out(c, out); c.hand('R', lim=20); c.hand('L', lim=20); settle_hands(c, (curl[0], 2), (curl[1], 2)); c.jaw(jaw); c.wind = wind
    if drag: c.drag = drag
    return c.put(name)
go('Walking', 'walk', .90, 1.55, .60, .055, .095, .015, .030, -.12, .42, -.24, .55, out=-.05)
go('Jog', 'run', .70, 3.15, .38, .090, .080, .045, .055, .16, .50, -.12, .80, (.955, .945), jaw=4, trunk=.35, curl=(10, 8))
go('Sprint', 'sprint', .5667, 4.85, .33, .11, .070, .05, .065, .20, .55, -.08, 1.05, (.950, .940), lean=.10, jaw=9, curl=(2, 0))
# ---------------------------------------------------------------- death: doubles up, is thrown back, legs fly up, flat on his back (sprite)
c = Clip(ROLE['death'], [(0, 0), (.30, .30), (.62, .55), (.86, .76), (1.12, 1.01), (1.38, 1.27), (1.62, 1.50), (2.40, 2.02)]); t = c.t; c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - c.root[0, :2]) * .85; f0 = {o: c.foot[o] - c.foot[o][0] for o in 'LR'}; w = ss(.98, .74, t); c.ends(.18, 0); fT = {o: FT[o] + np.c_[f0[o][:, :2] * .85, np.maximum(f0[o][:, 2], 0)] for o in 'LR'}; c.feet(fT, {o: c.R[:, ix[f'B_{o}_Foot']].copy() for o in 'LR'}, w); HARD = np.isin(base_, ('Top', 'Skin', 'Hair', 'Belt', 'Shoe', 'Collar', 'Collar_rim', 'Leg', 'Hand', 'Nails')) | (np.isin(base_, ('Cape', 'CapeIn')) & (W[:, ix['B_Spine2']] > .6))
c.hand('R'); c.hand('L')
for it in range(3):
    z = skin(c.R, c.pos(), HARD)[..., 2].min(1) - .010 - .018 * ss(1.35, 1.70, t); k = ss(1.05, 1.45, t); c.root[:, 2] -= gaussian_filter1d(np.where(t > .95, z, np.minimum(z, 0)), .8, mode='nearest') * np.maximum(k, z < 0)
kf = ss(1.50, 2.15, t); p = c.pos()                        # the legs come to rest, toes up and a little outwards; both arms on the floor
for o, k_ in (('L', 1), ('R', -1)):
    i = ix[f'B_{o}_Foot']; hip = p[-1, ix[f'B_{o}_Thigh']]; e_ = np.array([hip[0] + .075 * k_, hip[1] - .775 - .02 * k_, .068]); FE = p[:, i] * (1 - kf[:, None]) + e_ * kf[:, None]; a_ = Ro.from_matrix(c.R[:, i]); yw = .42 * k_; f_ = np.array([math.sin(yw) * .9, .10, math.cos(yw)]); x_ = np.array([0, 1., 0]); f_ = unit(f_ - x_ * (f_ @ x_)); E_ = np.c_[x_, np.cross(f_, x_), f_]; b_ = Ro.from_matrix(np.repeat(E_[None], c.n, 0)); RE = (a_ * Ro.from_rotvec((a_.inv() * b_).as_rotvec() * kf[:, None])).as_matrix(); c.reach((f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot'), FE, 1.0, (0, -.25, 1), kf); c.R[:, i] = RE; c.R[:, ix[f'B_{o}_Toe0']] = RE @ (BR[i].T @ BR[ix[f'B_{o}_Toe0']])
settle_hands(c, (4 + 10 * ss(.2, .6, t) * ss(1.9, 1.4, t), 0), (10 * ss(.2, .6, t) * ss(1.9, 1.4, t), 0)); c.jaw(cur(t, [(0, 0), (.3, 12), (.7, 6), (1.0, 14), (1.6, 8), (2.4, 5)])); c.drag = (.955, .955); c.death = True; c.lying = ss(1.30, 1.62, t); c.turn(['B_Head'], (1, 0, 0), .12 * ss(1.45, 1.9, t)); c.name = 'Death'
for o in 'LR':                                             # hands and sleeves stay above the floor
    sel = np.flatnonzero(W[:, SUB[f'B_{o}_Forearm']].sum(1) > .5)
    for _ in range(4):
        z = np.maximum(.006 - skin(c.R, c.pos(), sel)[..., 2].min(1), 0)
        if z.max() < .002: break
        c.reach(ARM(o), c.pos()[:, ix[f'B_{o}_Hand']] + np.c_[0 * z, 0 * z, gaussian_filter1d(np.maximum.reduce([np.roll(z, k) for k in (-2, -1, 0, 1, 2)]), 1.2, mode='nearest') * 1.1])
c.put('Death')
if __name__ == '__main__':
    if 'noclot' in sys.argv:                               # quick look: coat and cape stiff
        out = {}
        for n, c in CL.items(): out[n + '|R'], out[n + '|p'] = c.R, c.pos(); print(n.ljust(9), c.n, round(float(c.t[-1]), 3), c.info)
        np.savez_compressed(P / 'work/clips_raw.npz', **out)
    else: import cloth; cloth.finish(CL, S0, globals())
