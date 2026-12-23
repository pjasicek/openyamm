"""Step 2c: the sorcerer's clips. Trunk, legs and free arm come from the donors (LoMM TITANGRAND, mirrored: his staff is in the left hand); the staff
arm is solved from the staff itself: the staff's path is authored (planted, lifted, swung), the arm reaches for it and the wrist only
tips. Cloth, beard and bells: cloth.py. Writes work/clips.npz (30 fps, world matrices per joint). Run with claude_shared/gltf_venv."""
import math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator, CubicSpline
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = np.array(PARTS)[g['part']]; D_ = {n: np.load(P / f'work/donor_{n}.npz') for n in ('TITANGRAND', 'LICHKING')}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); MIR = np.array([-1., 1, 1])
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
def skin(R, p, sel=slice(None)):
    A = mm(R, BR.transpose(0, 2, 1)[None]); t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
from scipy.ndimage import maximum_filter1d, map_coordinates, maximum_filter
base_ = np.char.partition(part, '.')[:, 0]; armw = W[:, [i for i, n in enumerate(NM) if any(x in n for x in ('Arm', 'Forearm', 'Hand', 'Finger', 'Sleeve'))]].sum(1); BM = np.isin(base_, ('Belt', 'Medal', 'Skirt', 'Beard', 'Tassel')) | ((base_ == 'Top') & (armw < .05)) | ((base_ == 'Mantle') & (np.abs(V[:, 0]) < .20)); RG = np.zeros((26, 36))
def _field():
    v = V[BM]; F_ = g['f'][BM[g['f']].all(1)]; q = V[F_]; pts = np.concatenate([v, *(q[:, 0] * a + q[:, 1] * b + q[:, 2] * (1 - a - b) for a, b in ((.33, .33), (.6, .2), (.2, .6), (.2, .2), (.5, .5), (.5, 0), (0, .5)))]); i = ((pts[:, 2] - .55) / .04).round().astype(int); a = np.arctan2(pts[:, 0], -(pts[:, 1] - .005)); k = (a / (2 * np.pi) * 36).round().astype(int) % 36; ok = (i >= 0) & (i < 26); np.maximum.at(RG, (i[ok], k[ok]), np.hypot(pts[ok, 0], pts[ok, 1] - .005)); RG[:] = np.maximum(RG, maximum_filter(RG, (3, 3), mode=('nearest', 'wrap')) * (RG == 0))
_field()
def body_r(a, z): return map_coordinates(np.pad(RG, ((0, 0), (0, 1)), mode='wrap'), [np.clip((z - .55) / .04, 0, 25), (a / (2 * np.pi) * 36) % 36], order=1)
legl = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']])
SOLE = np.char.startswith(part, 'Shoe'); INFO = {}; CL = {}
class Clip:
    def __init__(s, src, clip, warp=None, dur=None, close=0, up=.10, spread=0.):
        """Donor clip at 30 fps, mirrored. warp: [(new time, donor time)]; close: seconds from the last key back to the first (loops)."""
        d = D_[src]; dn = [str(x) for x in d['names']]; R, p, t = d[clip + '|R'], d[clip + '|p'], d[clip + '|t']
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; s.t = np.linspace(0, T, n); q = PchipInterpolator(*zip(*warp))(s.t) if warp else s.t * t[-1] / T; q = np.clip(q, 0, t[-1]); s.n = n; s.R = np.zeros((n, NJ, 3, 3)); s.info = {}
        for i in range(NJ):
            k = str(g['donor'][i])
            if k in dn: s.R[:, i] = Slerp(t, Ro.from_matrix(R[:, dn.index(k)]))(q).as_matrix() * MIR[:, None] * np.array([1, -1, 1.])
        pj = dn.index('Bip01 Pelvis'); P0 = d['Stand|p' if src == 'TITANGRAND' else 'stand|p'][0, pj]; nm = lambda a, b: np.linalg.norm(d['bind_p'][dn.index(a)] - d['bind_p'][dn.index(b)]); s.K = legl('L') / (nm('Bip01 L Thigh', 'Bip01 L Calf') + nm('Bip01 L Calf', 'Bip01 L Foot')); s.root = np.stack([np.interp(q, t, p[:, pj, c]) for c in range(3)], 1); s.root = (s.root - P0) * MIR * s.K + [Bp[0, 0], Bp[0, 1], Bp[0, 2] - .022]
        s.foot = {o: np.stack([np.interp(q, t, (p[:, dn.index(f'Bip01 {b} Foot')])[:, c]) for c in range(3)], 1) * MIR * s.K for o, b in (('L', 'R'), ('R', 'L'))}; s.footR = {o: s.R[:, ix[f'B_{o}_Foot']].copy() for o in 'LR'}
        for i in range(NJ):                                # the donor's keys are 15 a second: take the ripple out
            if str(g['donor'][i]) in dn:
                Q = Ro.from_matrix(s.R[:, i]).as_quat(); [Q.__setitem__(f, -Q[f]) for f in range(1, n) if Q[f] @ Q[f - 1] < 0]
                if close: Q = gaussian_filter1d(Q[:-1] if Q[0] @ Q[-1] > 0 else Q, .8, axis=0, mode='wrap' if Q[0] @ Q[-1] > 0 else 'nearest'); Q = np.concatenate([Q, Q[:1]]) if len(Q) < n else Q
                else: Q = gaussian_filter1d(Q, 1.1, axis=0, mode='nearest')
                s.R[:, i] = Ro.from_quat(Q).as_matrix()
        for n_, k in (('B_Head', 1), ('B_Neck', .4)): s.R[:, ix[n_]] = s.R[:, ix[n_]] @ rv([0, -up * k, 0])[0]
        carry(s.R)
    def pos(s): return fk(s.R, s.root)
    def lean(s, w, sideways=0):
        """Extra bend (radians; forwards positive), growing up the spine; the head keeps part of it."""
        for i, n in enumerate(NM):
            f = .35 if n == 'B_Spine' else .7 if n == 'B_Spine1' else .5 if n == 'B_Head' else 1 if n in ('B_Spine2', 'B_Neck') or any(x in n for x in ('Clavicle', 'Arm', 'Forearm', 'Hand', 'Finger')) else 0
            if f: s.R[:, i] = mm(rv(np.c_[np.broadcast_to(w, s.n) * f, np.broadcast_to(sideways, s.n) * f, np.zeros(s.n)]), s.R[:, i])
        carry(s.R); return s
    def damp(s, k):
        """Trunk, neck and head keep share (1-k) of their turn away from the standing pose."""
        for n in ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'): i = ix[n]; a = Ro.from_matrix(s.R[:, i]); b = Ro.from_matrix(np.repeat(S0['R'][i][None], s.n, 0)); s.R[:, i] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * k)).as_matrix()
        carry(s.R); return s
    def steady(s, trunk=.35, head=.35):
        """Loops: the trunk leans forward and turns about the vertical, which throws neck and head from side to side. Each spine bone's own line keeps only this share of its sideways swing
        about the cycle's mean and still turns about itself; collar bones go with the chest, the arms keep their directions. The head's upright line likewise."""
        for a, b, k in (('B_Spine', 'B_Spine1', trunk), ('B_Spine1', 'B_Spine2', trunk), ('B_Spine2', 'B_Neck', trunk), ('B_Neck', 'B_Head', trunk), ('B_Head', None, head)):
            i = ix[a]; d = unit(mv(s.R[:, i], loc[ix[b]] if b else BR[i].T @ np.array([0, 0, 1.]))); t = d.copy(); m = d[:-1, 0].mean(); t[:, 0] = m + (d[:, 0] - m) * k; q = minrot(d, t)
            for j in [i] + ([ix['B_L_Clavicle'], ix['B_R_Clavicle']] if a == 'B_Spine2' else []): s.R[:, j] = mm(q, s.R[:, j])
        carry(s.R); return s
    def ends(s, ein=.15, eout=.25):
        w = 1 - ss(0, ein, s.t) if ein else np.zeros(s.n)
        if eout: w = np.maximum(w, ss(s.t[-1] - eout, s.t[-1], s.t))
        for j in range(NJ): a = Ro.from_matrix(s.R[:, j]); b = Ro.from_matrix(np.repeat(S0['R'][j][None], s.n, 0)); s.R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
        s.root = s.root * (1 - w[:, None]) + S0['root'] * w[:, None]; return s
    def reach(s, names, T, w=1.0):
        """Two-bone reach: upper and lower turn least so that the end joint comes to T (n,3), the bend keeps its side."""
        a, b, e = (ix[x] for x in names); p = s.pos(); A, C, E = p[:, a], p[:, b], p[:, e]; T = E + (T - E) * np.broadcast_to(w, s.n)[:, None]; l1, l2 = np.linalg.norm(loc[b]), np.linalg.norm(loc[e]); d = np.linalg.norm(T - A, axis=1); s.info['reach ' + names[2]] = round(float((d / (l1 + l2)).max()), 3); dm = np.minimum(d, .995 * (l1 + l2)); u = unit(T - A); q = minrot(E - A, u); v = mv(q, C - A); h = v - (v * u).sum(1)[:, None] * u; h = unit(h); x = (l1 ** 2 - l2 ** 2 + dm ** 2) / (2 * dm); c = u * x[:, None] + h * np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0))[:, None]; q1 = mm(minrot(v, c), q); q2 = mm(minrot(mv(q1, E - C), u * dm[:, None] - c), q1)
        sub = [i for i in range(NJ) if s.under(i, a)]; low = [i for i in sub if s.under(i, b)]
        for i in sub: s.R[:, i] = mm(q2 if i in low else q1, s.R[:, i])
        return s
    @staticmethod
    def under(i, a):
        while i >= 0:
            if i == a: return True
            i = par[i]
        return False
    def feet(s, T=None, RT=None, w=1.0):
        """Legs to foot targets (default: the standing feet, planted), soles as given (default flat, as he stands)."""
        for o in 'LR':
            t = np.repeat(S0['p'][ix[f'B_{o}_Foot']][None], s.n, 0) if T is None else T[o]; s.reach((f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot'), t, w); r = np.repeat(S0['R'][ix[f'B_{o}_Foot']][None], s.n, 0) if RT is None else RT[o]; s.R[:, ix[f'B_{o}_Foot']] = r; s.R[:, ix[f'B_{o}_Toe0']] = r @ (BR[ix[f'B_{o}_Foot']].T @ BR[ix[f'B_{o}_Toe0']])
        return s
    def staff(s, grip, b, w=1.0):
        """Left hand on the staff: grip point (n,3) and direction b (n,3, butt to head). The hand follows the forearm, the wrist only tips (soft limits)."""
        f, h, st = ix['B_L_Forearm'], ix['B_L_Hand'], ix['Staff']; b = unit(np.broadcast_to(b, (s.n, 3))); off = BR[h].T @ (Bp[st] - Bp[h])
        arm = ('B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand')
        for _ in range(6): s.hold(b); s.reach(arm, grip - mv(s.R[:, h], off), w)
        # the elbow swings out or in until the forearm lets the wrist hold the staff's line
        A = np.radians(np.arange(-60, 61, 6)); p = s.pos(); a0, c0, e0 = (p[:, ix[x]] for x in arm); u = unit(e0 - a0); C = np.zeros((s.n, len(A)))
        for i, q in enumerate(A): c1 = a0 + mv(rv(u * q), c0 - a0); e = unit(c1 - e0); d = np.degrees(np.arcsin(np.clip((b * e).sum(1), -1, 1)) + GRIP); C[:, i] = np.maximum(np.abs(d) - 14, 0) ** 2 + .035 * np.degrees(q) ** 2 + 4e4 * np.maximum(0, .27 - c1[:, 0]) ** 2 + (1.2e5 * (np.maximum(0, .092 - c1[:, 2]) ** 2 + np.maximum(0, c1[:, 2] - .15) ** 2 * ss(1.45, 1.80, s.t)) if src_death(s) else 0)
        k = np.array([A[i] if 0 < i < len(A) - 1 else A[i] for i in C.argmin(1)]); k = gaussian_filter1d(k[:-1], 2.0, mode='wrap')[np.r_[0:s.n - 1, 0]] if getattr(s, 'loop_', False) else gaussian_filter1d(k, 2.0, mode='nearest'); k = k if getattr(s, 'loop_', False) or S0 is None else k * ss(0, .16, s.t) * (1 if src_death(s) else ss(s.t[-1], s.t[-1] - .22, s.t)); s.info['elbow out deg'] = (round(math.degrees(k.min())), round(math.degrees(k.max())))
        Q = rv(u * k[:, None])
        for i in range(NJ):
            if s.under(i, ix[arm[0]]): s.R[:, i] = mm(Q, s.R[:, i])
        for _ in range(4): s.hold(b); s.reach(arm, grip - mv(s.R[:, h], off), w)
        s.hold(b); s.info['staff off its line deg'] = round(float(np.degrees(np.arccos(np.clip((s.R[:, st][:, :, 1] * b).sum(1), -1, 1))).max()), 1); s.info['grip off mm'] = round(float(np.linalg.norm(s.pos()[:, st] - grip, axis=1).max() * 1000), 1); return s
    def hold(s, b, lo=math.radians(-32), hi=math.radians(30)):
        f, h, st = ix['B_L_Forearm'], ix['B_L_Hand'], ix['Staff']; e = s.R[:, f][:, :, 0]; sb = (b * e).sum(1); pr = unit(b - sb[:, None] * e); d = np.arcsin(np.clip(sb, -1, 1)) + GRIP; k = .12; d = np.where(d > hi - k, hi - k + k * np.tanh((d - hi + k) / k), np.where(d < lo + k, lo + k + k * np.tanh((d - lo - k) / k), d)); s.tip = np.degrees(d); d = d[:, None]
        t = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; s.R[:, h] = np.stack([x, -t, np.cross(x, -t)], -1); s.R[:, st] = mm(s.R[:, h], BR[h].T @ BR[st])
    def free_hand(s, lim=32):
        """The casting hand keeps the donor's gesture but never bends the wrist further than lim degrees sideways or up and down."""
        f, h = ix['B_R_Forearm'], ix['B_R_Hand']; ref = BR[f].T @ BR[h]; e = s.R[:, f][:, :, 0]; x = s.R[:, h][:, :, 0]; c = np.degrees(np.arccos(np.clip((e * x).sum(1), -1, 1))); k = np.minimum(1, lim * np.tanh(c / lim) / np.maximum(c, 1e-6)); q = Ro.from_matrix(minrot(x, e)).as_rotvec() * (1 - k)[:, None]; s.R[:, h] = mm(rv(q), s.R[:, h]); s.info['free wrist deg'] = round(float((c * k).max())); return s
    def clear(s, gap=.014):
        """The free hand keeps clear of belt, robe and chest: the wrist is moved out along the surface it would enter, smoothly in time."""
        hi = [ix[n] for n in NM if n.startswith(('B_R_Hand', 'B_R_Finger'))]; hv = np.flatnonzero((part == 'Hand.R') & (W[:, hi].sum(1) > .5)); fv = np.flatnonzero((np.char.partition(part, '.')[:, 0] == 'Top') & (W[:, [ix['B_R_Forearm'], ix['B_R_ForearmTwist']]].sum(1) > .8)); fv = fv[::3]; tot = 0
        for _ in range(4):
            carry(s.R); p = s.pos(); D = np.zeros((s.n, 3)); m = np.zeros(s.n); H = skin(s.R, p, np.r_[hv, fv])
            for j, lo, hi_ in ((ix['B_Pelvis'], .55, 1.13), (ix['B_Spine1'], 1.13, 1.34), (ix['B_Spine2'], 1.34, 1.56)):
                T = mm(s.R[:, j], BR[j].T); q = np.einsum('nba,nvb->nva', T, H - p[:, j][:, None]) + Bp[j]; r = np.hypot(q[..., 0], q[..., 1] - .005); a_ = np.arctan2(q[..., 0], -(q[..., 1] - .005)); e = (body_r(a_, q[..., 2]) + gap - r) * (q[..., 2] > lo) * (q[..., 2] <= hi_); i = e.argmax(1); k = np.arange(s.n); w = e[k, i]; on = w > m; v_ = np.c_[np.sin(a_[k, i]), -np.cos(a_[k, i]), 0 * w]; D[on] = mv(T, v_)[on] * w[on, None]; m = np.maximum(m, w)
            if m.max() < .003: break
            md = 'wrap' if getattr(s, 'loop_', False) or s.name == 'Standing' else 'nearest'; dr = unit(gaussian_filter1d(D, 2.5, axis=0, mode=md) + 1e-9); am = gaussian_filter1d(maximum_filter1d(m, 7, mode=md), 2.0, mode=md); tot = max(tot, m.max()); am = am if md == 'wrap' or s.name == 'Death' else am * ss(0, .13, s.t) * ss(s.t[-1], s.t[-1] - .16, s.t); s.reach(('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'), p[:, ix['B_R_Hand']] + dr * am[:, None])
        s.info['free hand moved mm'] = round(float(tot * 1000)); return s
    def rolls(s):
        Q = lambda i: mm(s.R[:, i], BR[i].T)
        for o in 'LR':
            u, f, h = (ix[f'B_{o}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); c = par[u]
            a = np.unwrap(twist(mm(mm(s.R[:, u].transpose(0, 2, 1), mm(Q(u), Q(c).transpose(0, 2, 1))), s.R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_UpperArmTwist']] = mm(s.R[:, u], rx(-.55 * a))
            a = np.unwrap(twist(mm(mm(s.R[:, f].transpose(0, 2, 1), mm(Q(h), Q(f).transpose(0, 2, 1))), s.R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_ForearmTwist']] = mm(s.R[:, f], rx(.8 * a)); s.info['roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
            k = 1 if o == 'L' else -1; sp = ix['B_Spine2']; q = Q(sp); d = mv(q.transpose(0, 2, 1), -s.R[:, u][:, :, 0]); el = np.arcsin(np.clip(d[:, 2], -1, 1)); el0 = math.asin(-BR[u][2, 0]); r = .82 * np.maximum(el - el0, 0) + .10 * np.minimum(el - el0, 0); s.R[:, ix[f'Mantle{o}']] = mm(q, rv(np.outer(-k * r, (0, 1, 0))) @ BR[ix[f'Mantle{o}']])
        return s
    def fingers(s, curl, thumb=None, fan=0.0):
        """Right hand: curl in degrees per joint (n or scalar) added to the modelled half-open hand, fan spreads the fingers."""
        curl = np.broadcast_to(curl, s.n); thumb = curl * .5 if thumb is None else np.broadcast_to(thumb, s.n); fan = np.broadcast_to(fan, s.n); h = ix['B_R_Hand']
        for i in range(1, 6):
            for x in range(1, 4):
                j = ix[f'B_R_Finger{i}{x}']; q = mm(s.R[:, par[j]], BR[par[j]].T @ BR[j]); c = thumb if i == 1 else curl * (1 + .10 * (i - 3)); a = np.radians(np.c_[0 * c, c, (fan * (3.4 - i) if x == 1 and i > 1 else 0 * c)]); s.R[:, j] = mm(q, Ro.from_rotvec(a).as_matrix())
        return s
    def ground(s, mode='min'):
        z = skin(s.R, s.pos(), SOLE)[..., 2].min(1); s.root[:, 2] -= z if mode == 'min' else gaussian_filter1d(z, 1.2, mode='wrap'); return s
    def put(s, name, loop=False): s.name = name; s.clear(.030 if name in ('Attack', 'Strike') else .014); s.rolls(); s.loop = loop; CL[name] = s; return s
def src_death(s): return getattr(s, 'name', '') == 'Death'
GRIP = math.asin(np.clip(-BR[ix['Staff']][:, 1] @ BR[ix['B_L_Hand']][:, 0], -1, 1)); STAFF_LOW, STAFF_TOP = 1.185, 1.010
def keys(t, K, smooth=True):
    """Authored path: [(time, x, y, z)], cubic with zero speed at both ends, so it passes the keys without stopping."""
    K = np.array(K, float); return CubicSpline(K[:, 0], K[:, 1:], bc_type='clamped')(np.clip(t, K[0, 0], K[-1, 0])) if smooth else PchipInterpolator(K[:, 0], K[:, 1:])(np.clip(t, K[0, 0], K[-1, 0]))
# ---------------------------------------------------------------- standing: staff on the ground beside him, breathing
FOOT_Z = Bp[ix['B_L_Foot'], 2]; PLANT = np.array([.440, -.330, .004]); LEAN = unit(np.array([-.030, -.015, 1.0])); GRIP0 = PLANT + LEAN * STAFF_LOW
c = Clip('TITANGRAND', 'Stand', dur=3.0); br = np.sin(2 * math.pi * c.t / 3); c.R[:] = c.R[:1]; c.root[:] = c.root[:1]; c.root[:, 0] += .004 * np.sin(2 * math.pi * c.t / 3 + 1); c.lean(-.020 + .014 * br, .006 * np.sin(2 * math.pi * c.t / 3 + 1))
for s_, k in (('L', 1), ('R', -1)): i = ix[f'B_{s_}_Clavicle']; q = rv(np.outer(.022 * br * k, (0, -1, 0))); [c.R.__setitem__((slice(None), j), mm(q, c.R[:, j])) for j in range(NJ) if Clip.under(j, i)]
FT = {o: np.repeat((np.array([c.foot[o][0, 0], c.foot[o][0, 1], FOOT_Z]))[None], c.n, 0) for o in 'LR'}; mid = (FT['L'][0] + FT['R'][0]) / 2; [FT[o].__isub__(np.array([mid[0], mid[1] - .02, 0])) for o in 'LR']; c.root[:, :2] -= mid[:2] - [0, .02]; FT['L'][:, 0] += .012; FT['R'][:, 0] -= .012; 
S0 = None; c.feet(FT, c.footR); aR = c.pos()[:, ix['B_R_UpperArm']]; c.reach(('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'), aR + unit(np.array([-.36, -.20, -.91])) * .94 * (np.linalg.norm(loc[ix['B_R_Forearm']]) + np.linalg.norm(loc[ix['B_R_Hand']])) + np.c_[0 * br, 0 * br, .003 * br]); c.staff(np.repeat(GRIP0[None], c.n, 0), LEAN); c.free_hand(18); c.fingers(10 + 2 * br, 4); c.put('Standing', True); S0 = {'R': c.R[0].copy(), 'root': c.root[0].copy(), 'p': c.pos()[0]}; print('stand', c.info, 'tip', c.tip[0].round(1))
def planted(c, far=.90, shift=None):
    """The butt stays where it stands; the staff leans with the shoulder as far as the arm needs."""
    PLANT, GRIP0 = globals()['PLANT'], globals()['GRIP0']
    if shift is not None: PLANT, GRIP0 = PLANT + shift, GRIP0 + shift
    sh = c.pos()[:, ix['B_L_UpperArm']]; L = np.linalg.norm(loc[ix['B_L_Forearm']]) + np.linalg.norm(loc[ix['B_L_Hand']]) + .075; gr = np.broadcast_to(GRIP0, (c.n, 3)).copy()
    for _ in range(12): d = gr - sh; l = np.linalg.norm(d, axis=1, keepdims=True); gr = sh + d * np.clip(l, .62 * L, far * L) / l; gr = PLANT + unit(gr - PLANT) * STAFF_LOW
    q = gaussian_filter1d(gr - GRIP0, 1.5, axis=0, mode='nearest'); gr = PLANT + unit(GRIP0 + q - PLANT) * STAFF_LOW; return gr, unit(gr - PLANT)
G0 = GRIP0; g_ = lambda t, x, y, z: (t, *(G0 + [x, y, z]))
# ---------------------------------------------------------------- ranged attack: the free hand throws the spell, the staff stands on the ground
c = Clip('TITANGRAND', DC['cast_blow'], [(0, 0), (.40, .40), (.60, .60), (1.40, 1.40)]).damp(.22).ends(.20, .28); c.feet(); c.staff(*planted(c)); c.free_hand(34)
o = ss(.18, .42, c.t) * ss(1.15, .80, c.t); th = np.exp(-((c.t - .60) / .10) ** 2); c.fingers(10 * (1 - o) - 15 * o + 26 * np.exp(-((c.t - .30) / .10) ** 2) - 8 * th, 4 - 10 * o, 5 * o); c.put('Attack')
# ---------------------------------------------------------------- melee: the staff is lifted beside the head and chopped down in front of him
c = Clip('TITANGRAND', DC['attack'], [(0, 0), (.36, .27), (.60, .47), (.80, .66), (1.40, 1.20)]).damp(.45).ends(.12, .25); c.feet(); K = [g_(0, 0, 0, 0), g_(.20, .035, .10, .15), (.40, .500, .060, 1.500), (.52, .470, -.220, 1.470), (.62, .395, -.480, 1.240), (.74, .345, -.500, 1.060), (.98, .390, -.390, 1.11), g_(1.23, .0, -.01, .045), g_(1.36, 0, 0, 0), g_(1.40, 0, 0, 0)]
B = [(0, *LEAN), (.20, .02, -.02, 1.0), (.40, .06, .42, .90), (.52, .0, -.22, .97), (.62, -.10, -.90, .44), (.74, -.15, -.99, -.02), (.98, -.08, -.64, .77), (1.23, -.03, -.06, 1), (1.40, *LEAN)]; c.staff(keys(c.t, K), unit(keys(c.t, B))); c.free_hand(32); c.fingers(24 * ss(.1, .4, c.t) * ss(1.3, 1.0, c.t) + 10, 6); c.put('Strike')
# ---------------------------------------------------------------- cast: the staff is raised high, its head thrust at the target
c = Clip('TITANGRAND', 'Taunt', [(0, 1.02), (.30, 1.25), (.62, 1.60), (.84, 1.86), (1.10, 2.10), (1.60, 2.80)]).damp(.25).ends(.32, .30); c.feet(); K = [g_(0, 0, 0, 0), g_(.18, .01, .02, .09), (.50, .400, -.120, 1.680), (.66, .390, -.190, 1.690), (.80, .350, -.470, 1.480), (.92, .330, -.575, 1.360), (1.15, .390, -.420, 1.30), g_(1.40, 0, -.005, .035), g_(1.54, 0, 0, 0), g_(1.60, 0, 0, 0)]
B = [(0, *LEAN), (.25, -.02, .02, 1.0), (.50, .0, .20, .98), (.66, .0, .12, 1.0), (.80, -.05, -.62, .80), (.92, -.07, -.84, .55), (1.15, -.05, -.34, .94), (1.40, -.03, -.03, 1), (1.60, *LEAN)]; c.staff(keys(c.t, K), unit(keys(c.t, B))); c.free_hand(32); c.fingers(10 - 22 * ss(.2, .6, c.t) * ss(1.45, 1.1, c.t), 0, 4 * ss(.2, .6, c.t) * ss(1.45, 1.1, c.t)); c.put('Cast')
# ---------------------------------------------------------------- hit, fidget
c = Clip('TITANGRAND', DC['hit'], [(0, 0), (.10, .15), (.24, .42), (.40, .70), (.70, 1.30)]).damp(.30).ends(.06, .22); c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - S0['root'][:2]) * .7; c.feet(); gr, b = planted(c); k = np.exp(-((c.t - .26) / .13) ** 2)[:, None]; c.staff(gr, b); c.free_hand(32); c.fingers(10 + 14 * k[:, 0], 6); c.put('Hit')
c = Clip('TITANGRAND', DC['fidget'], dur=2.6).ends(.3, .45); c.feet(); K = [g_(0, 0, 0, 0), g_(.35, .02, -.01, .05), g_(.95, .085, -.075, .125), g_(1.25, .06, -.07, .012), g_(1.42, .06, -.07, 0), g_(1.80, .06, -.07, 0), g_(2.10, .035, -.04, .04), g_(2.42, 0, 0, 0), g_(2.6, 0, 0, 0)]; c.staff(keys(c.t, K, False), np.repeat(LEAN[None], c.n, 0)); c.free_hand(30); c.fingers(10, 4); c.put('Fidget')
# ---------------------------------------------------------------- walk with the staff as a stick, run with the staff carried ahead
def gait(name, src, dur, amp, drop, close, lift=1.0, up=.12, mid_y=.02, tip=.3):
    c = Clip('TITANGRAND', src, dur=dur, close=close, up=up); c.R[-1], c.root[-1] = c.R[0], c.root[0]
    c.loop_ = True
    for o in 'LR': c.foot[o][-1] = c.foot[o][0]
    m = np.mean([c.foot[o][:-1].mean(0) for o in 'LR'], 0); T = {}; z0 = min(c.foot[o][:, 2].min() for o in 'LR')
    for o, k in (('L', 1), ('R', -1)): q = c.foot[o].copy(); T[o] = np.c_[.105 * k + (q[:, 0] - q[:-1, 0].mean()) * .5, mid_y + (q[:, 1] - m[1]) * amp, FOOT_Z + (q[:, 2] - z0) * lift]
    for o in 'LR':                                         # a long robe: low heels, the sole tips less than the donor's
        a = Ro.from_matrix(c.footR[o]); b = Ro.from_matrix(np.repeat(S0['R'][ix[f'B_{o}_Foot']][None], c.n, 0)); c.footR[o] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * tip)).as_matrix()
    c.root[:, :2] = (c.root[:, :2] - c.root[:-1, :2].mean(0)) + [0, S0['root'][1]]; zr = c.root[:, 2]; c.root[:, 2] = Bp[0, 2] - drop + (zr - zr[:-1].mean()); return c, T
def steps(c, T, v, ST, lift, wide, y_mid, up=.42, down=-.24):
    """Authored steps on the donor's timing: a planted foot moves back at exactly v (m/s), lands on the heel, rolls flat, leaves over the ball; the swing joins with
    matching speed. The donors' own feet change speed while they stand, which skates."""
    n = c.n - 1; cyc = c.t[-1]; ph = {o: int(np.argmin(T[o][:-1, 1])) / n for o in 'LR'}; d = ((ph['R'] - ph['L'] + .5) % 1 - .5) % 1; mid = ph['L'] + d / 2; ph = {'L': mid - .25, 'R': mid + .25} if abs(d - .5) < .25 else ph; L_ = v * ST * cyc; F, R, TO = {}, {}, {}
    for o, k in (('L', 1), ('R', -1)):
        i = ix[f'B_{o}_Foot']; r = S0['p'][ix[f'B_{o}_Toe0']] - S0['p'][i]; hl = np.array([-r[0] * .5, -r[1] * .45, -FOOT_Z]); r0 = r.copy()
        def pose(u):                                       # u: share of the stance; ankle and pitch (heel up positive)
            th = down * (1 - ss(0, .16, u)) + up * ss(.60, 1.0, u) ** 1.3; b = np.array([wide * k, y_mid - L_ / 2 + L_ * u + r0[1], FOOT_Z + r0[2]]); M = rx(th)[0]
            if th >= 0: return b - M @ r0, th
            h = b - r0 + hl; return h - M @ hl, th
        a0, t0 = pose(0.); a1, t1 = pose(1.); e = 1e-3; V0 = (pose(1.)[0] - pose(1 - e)[0]) / e / ST; V1 = (pose(e)[0] - pose(0.)[0]) / e / ST; P_, A, S_ = [], [], []
        for f in range(c.n):
            u = (f / n - ph[o]) % 1.0
            if u <= ST: p_, th = pose(u / ST); S_.append(th if th > 0 else 0.)
            else:
                q = (u - ST) / (1 - ST); w = 1 - ST; p_ = (2 * q ** 3 - 3 * q ** 2 + 1) * a1 + (q ** 3 - 2 * q ** 2 + q) * V0 * w * .8 + (3 * q ** 2 - 2 * q ** 3) * a0 + (q ** 3 - q ** 2) * V1 * w * .8; p_[2] = a1[2] * (1 - ss(0, .7, q)) + a0[2] * ss(0, .7, q) + lift * math.sin(math.pi * min(1, q * 1.05)) ** 1.4; th = t1 * (1 - ss(0, .62, q)) + (t0) * ss(.45, .95, q); S_.append(t1 * (1 - ss(0, .30, q)))
            P_.append(p_); A.append(th)
        F[o] = np.array(P_); R[o] = mm(rx(np.array(A)), np.repeat(S0['R'][i][None], c.n, 0)); TO[o] = np.array(S_)
    c.feet(F, R)
    for o in 'LR': i = ix[f'B_{o}_Toe0']; c.R[:, i] = mm(rx(-TO[o]), c.R[:, i])
    c.info['ground speed m/s, stance m'] = (round(v, 2), round(L_, 2)); return F
def sole_floor(c, T):
    """Foot targets follow the soles: lowest shoe point on the floor while planted, never under it."""
    for _ in range(3):
        c.feet(T, c.footR); q = skin(c.R, c.pos(), SOLE); x = V[SOLE][:, 0]
        for o, m in (('L', x > 0), ('R', x < 0)): z = q[:, m, 2].min(1); T[o][:, 2] -= np.where(z < 0, z, np.minimum(z, .030) * ss(.045, .015, z))
    return c
c, T = gait('Walking', 'Walk', .80, 1.13, .040, .03, .70); T = steps(c, T, 1.62, .60, .055, .105, .035); ph = 2 * math.pi * c.t / c.t[-1]
# the stick: on the ground together with the right foot, carried forward while the left foot stands
yR = T['R'][:, 1]; zR = T['R'][:, 2]; f0 = int(np.argmin(yR[:-1])); u = ((np.arange(c.n) - f0) / (c.n - 1)) % 1.0; ST = .52; spd = 1.62 * c.t[-1]; Y0 = -.345 - spd * ST / 2 + .03; yb = np.where(u < ST, Y0 + spd * u, 0); y1 = Y0 + spd * ST; q = np.clip((u - ST) / (1 - ST), 0, 1); h = q * q * (3 - 2 * q); m0 = spd * (1 - ST); her = (2 * q ** 3 - 3 * q ** 2 + 1) * y1 + (q ** 3 - 2 * q ** 2 + q) * m0 + (3 * q ** 2 - 2 * q ** 3) * Y0 + (q ** 3 - q ** 2) * m0; yb = np.where(u < ST, yb, her); zb = .004 + np.where(u < ST, 0, .105 * np.sin(math.pi * q) ** 1.3); xb = .475 + .02 * np.sin(math.pi * q) * (u >= ST)
gy = -.345 - .075 * np.cos(2 * math.pi * (u - .02)); gx = .425 + 0 * gy; bz = np.sqrt(np.maximum(STAFF_LOW ** 2 - (yb - gy) ** 2 - (xb - gx) ** 2, .5)); gr = np.c_[gx, gy, zb + bz]; b = unit(gr - np.c_[xb, yb, zb]); c.staff(gr, b); c.free_hand(24); c.fingers(14, 6); c.info['stick speed m/s'] = round(float(spd / c.t[-1]), 2); c.wind = .30; c.put('Walking', True)
c, T = gait('Jog', 'Run', .60, 1.0, .055, .033, .45, up=.26, tip=.45); c.steady(); T = steps(c, T, 3.10, .38, .088, .085, .07, up=.46, down=-.12); ph = 2 * math.pi * c.t / c.t[-1]; p = c.pos(); sh = p[:, ix['B_L_UpperArm']]; hd = p[:, ix['B_L_Hand']]; m = (hd - sh)[:-1].mean(0); sw = hd - sh - m; gr = np.repeat(np.array([[.455, -.390, 1.080]]), c.n, 0) + np.c_[0 * ph, sw[:, 1] * .42, sw[:, 2] * .35 + (c.root[:, 2] - c.root[:-1, 2].mean()) * .8]; b = unit(np.c_[-.115 + 0 * ph, -.80 + .06 * np.sin(ph), .60 + .05 * np.cos(ph)]); c.staff(gr, b); c.free_hand(26); c.fingers(30, 14); c.wind = .50; c.drag = (.955, .940); c.put('Jog', True)
# ---------------------------------------------------------------- death: doubles over on his staff, then falls back with it
c = Clip('TITANGRAND', DC['death'], [(0, 0), (.30, .33), (.62, .80), (.95, 1.30), (1.12, 1.50), (1.56, 1.80), (1.88, 2.10), (2.30, 2.80)]); c.damp((.45 * ss(.1, .4, c.t) * ss(1.45, 1.05, c.t))[:, None]).ends(.15, 0); c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - c.root[0, :2]) * .7 * ss(0, .4, c.t)[:, None]; fT = {o: np.c_[S0['p'][ix[f'B_{o}_Foot']][0] + .7 * (c.foot[o][:, 0] - c.foot[o][0, 0]), S0['p'][ix[f'B_{o}_Foot']][1] + .7 * (c.foot[o][:, 1] - c.foot[o][0, 1]), FOOT_Z + np.maximum(c.foot[o][:, 2] - c.foot[o][0, 2], 0)] for o in 'LR'}; w = ss(1.38, 1.10, c.t); c.feet(fT, {o: c.R[:, ix[f'B_{o}_Foot']].copy() for o in 'LR'}, w)
p = c.pos(); hand0 = p[:, ix['Staff']].copy(); HARD = (np.isin(base_, ('Top', 'Skin', 'Hair', 'Mantle', 'Roll', 'Belt')) & (armw < .10)) | (base_ == 'Shoe')
z = np.minimum(skin(c.R, p, HARD)[..., 2].min(1), skin(c.R, p, np.isin(base_, ('Collar', 'Collar_rim')))[..., 2].min(1) + .003) - .006; k = ss(1.05, 1.36, c.t); c.root[:, 2] -= gaussian_filter1d(np.where(c.t > .95, z, np.minimum(z, 0)), 1.0) * np.maximum(k, z < 0)
p = c.pos(); kf = ss(1.25, 1.80, c.t); FE, RE = {}, {}
for o, k_ in (('L', 1), ('R', -1)): i = ix[f'B_{o}_Foot']; hip = p[-1, ix[f'B_{o}_Thigh']]; e_ = hip * [1, 1, 0] + [.10 * k_, -.78 - .03 * k_, .082]; FE[o] = p[:, i] * (1 - kf[:, None]) + e_ * kf[:, None]; a_ = Ro.from_matrix(c.R[:, i]); b_ = Ro.from_matrix(np.repeat((rv([0, 0, .35 * k_])[0] @ rv([math.radians(-78), 0, 0])[0] @ S0['R'][i])[None], c.n, 0)); RE[o] = (a_ * Ro.from_rotvec((a_.inv() * b_).as_rotvec() * kf[:, None])).as_matrix()
c.feet(FE, RE); z = skin(c.R, c.pos(), base_ == 'Shoe')[..., 2].min(1); [FE[o].__setitem__((slice(None), 2), FE[o][:, 2] + np.maximum(-z, 0)) for o in 'LR']; c.feet(FE, RE)
c.name = 'Death'; c.clear(); p = c.pos(); hR = p[:, ix['B_R_Hand']].copy(); kh = ss(1.55, 1.92, c.t); hR[:, 2] = hR[:, 2] * (1 - kh) + .105 * kh; c.reach(('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'), hR); c.drag = (.955, .955)
p = c.pos(); sh = p[:, ix['B_L_UpperArm']]; gr, b = planted(c, .93, np.c_[.13 * ss(.08, .36, c.t), -.05 * ss(.08, .36, c.t), .035 * np.sin(np.pi * np.clip((c.t - .06) / .32, 0, 1)) ** 2]); k = ss(1.06, 1.52, c.t)[:, None]; end = sh[-1] * [1, 1, 0] + [.43, .10, .088]; via = sh + np.array([.36, -.10, .16]); k2 = ss(1.35, 1.74, c.t)[:, None]; free = via * (1 - k2) + end * k2; gr = gr * (1 - k) + free * k; gr = gaussian_filter1d(gr, 1.0, axis=0, mode='nearest'); gr[:, 2] = np.maximum(gr[:, 2], .088)
B = unit(keys(c.t, [(0, *LEAN), (1.00, .02, .10, 1.0), (1.24, .08, .46, .88), (1.52, .02, .90, .42), (1.74, -.16, .98, .06), (2.3, -.16, .98, .05)], False)); w = ss(.97, 1.19, c.t)[:, None]; b = unit(b * (1 - w) + B * w); cap = (gr[:, 2] - .026) / STAFF_LOW; hor = unit(b * [1, 1, 0] + [0, 1e-4, 0]); bz = np.minimum(b[:, 2], cap); b = hor * np.sqrt(np.maximum(1 - bz ** 2, 0))[:, None] + np.c_[0 * bz, 0 * bz, bz]
c.staff(gr, b)
from scipy.ndimage import maximum_filter1d
ARML = W[:, [i for i in range(NJ) if Clip.under(i, ix['B_L_UpperArm'])]].sum(1) > .5; ya = np.linspace(-1.17, .74, 40)
for _ in range(4):      # the staff hand rises by what its sleeve or the staff would sink into the floor
    p = c.pos(); d = np.maximum(.006 - skin(c.R, p, ARML)[..., 2].min(1), .018 - (p[:, ix['Staff'], 2][:, None] + c.R[:, ix['Staff']][:, 2, 1][:, None] * ya).min(1)); d = np.where(c.t > 1.1, np.maximum(d, 0), 0)
    if d.max() < .003: break
    gr[:, 2] += gaussian_filter1d(maximum_filter1d(d, 5), 1.5, mode='nearest'); c.staff(gr, b)
print('death: staff arm lifted, left under the floor mm', np.round(d.max() * 1000)); c.free_hand(30); c.fingers(12 + 12 * ss(.2, .6, c.t) * ss(1.8, 1.4, c.t), 6); c.rolls(); c.death = True; CL['Death'] = c; c.name = 'Death'; c.loop = False
if __name__ == '__main__':
    import cloth; cloth.finish(CL, S0, globals())
