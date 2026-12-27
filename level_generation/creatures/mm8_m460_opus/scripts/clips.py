"""Step 2c: the cleric's clips. Trunk, legs and free arm come from the donors (LoMM rigs, his staff is in the right hand as theirs); the staff
arm is solved from the staff itself: the staff's path is authored (planted, lifted, swung), the arm reaches for it and the wrist only
tips. Skirt, front cloth and front locks: cloth.py. Writes work/clips.npz (30 fps, world matrices per joint). clips.py [Clip ...]; RAW=1 without cloth. Run with claude_shared/gltf_venv."""
import math, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator, CubicSpline
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); g = dict(np.load(P / 'work/rig.npz')); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = np.array(PARTS)[g['part']]; D_ = {n: dict(np.load(P / f'work/donor_{n}.npz')) for n in ('TITANGRAND', 'MONK', 'PRIEST')}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9); MIR = np.ones(3); C0Y = -.012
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
base_ = np.char.partition(part, '.')[:, 0]; armw = W[:, [i for i, n in enumerate(NM) if any(x in n for x in ('Arm', 'Forearm', 'Hand', 'Finger', 'Clavicle'))]].sum(1); BM = np.isin(base_, ('Belt', 'Skirt', 'Band', 'LongCream', 'ShortCream', 'ShortRed', 'Stones')) | ((base_ == 'Top') & (armw < .05)); RG = np.zeros((26, 36))
def _field():
    v = V[BM]; F_ = g['f'][BM[g['f']].all(1)]; q = V[F_]; pts = np.concatenate([v, *(q[:, 0] * a + q[:, 1] * b + q[:, 2] * (1 - a - b) for a, b in ((.33, .33), (.6, .2), (.2, .6), (.2, .2), (.5, .5), (.5, 0), (0, .5)))]); i = ((pts[:, 2] - .55) / .04).round().astype(int); a = np.arctan2(pts[:, 0], -(pts[:, 1] - C0Y)); k = (a / (2 * np.pi) * 36).round().astype(int) % 36; ok = (i >= 0) & (i < 26); np.maximum.at(RG, (i[ok], k[ok]), np.hypot(pts[ok, 0], pts[ok, 1] - C0Y)); RG[:] = np.maximum(RG, maximum_filter(RG, (3, 3), mode=('nearest', 'wrap')) * (RG == 0))
_field()
def body_r(a, z): return map_coordinates(np.pad(RG, ((0, 0), (0, 1)), mode='wrap'), [np.clip((z - .55) / .04, 0, 25), (a / (2 * np.pi) * 36) % 36], order=1)
legl = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']])
SOLE = np.char.startswith(part, 'Foot'); INFO = {}; CL = {}; ALIAS = {('MONK', 'B_Spine2'): 'Bip01 Spine3'}
class Clip:
    def __init__(s, src, clip, warp=None, dur=None, close=0, up=.15, spread=0.):
        """Donor clip at 30 fps. warp: [(new time, donor time)]; close: seconds from the last key back to the first (loops)."""
        d = D_[src]; dn = [str(x) for x in d['names']]; R, p, t = d[clip + '|R'], d[clip + '|p'], d[clip + '|t']
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; s.t = np.linspace(0, T, n); q = PchipInterpolator(*zip(*warp))(s.t) if warp else s.t * t[-1] / T; q = np.clip(q, 0, t[-1]); s.n = n; s.R = np.zeros((n, NJ, 3, 3)); s.info = {}; ok = np.zeros(NJ, bool)
        for i in range(NJ):
            k = ALIAS.get((src, NM[i]), str(g['donor'][i])); ok[i] = k in dn
            if k in dn: s.R[:, i] = Slerp(t, Ro.from_matrix(R[:, dn.index(k)]))(q).as_matrix()
        pj = dn.index('Bip01 Pelvis'); P0 = d['Stand|p' if src == 'TITANGRAND' else 'stand|p'][0, pj]; nm = lambda a, b: np.linalg.norm(d['bind_p'][dn.index(a)] - d['bind_p'][dn.index(b)]); s.K = legl('L') / (nm('Bip01 L Thigh', 'Bip01 L Calf') + nm('Bip01 L Calf', 'Bip01 L Foot')); s.root = np.stack([np.interp(q, t, p[:, pj, c]) for c in range(3)], 1); s.root = (s.root - P0) * MIR * s.K + [Bp[0, 0], Bp[0, 1], Bp[0, 2] - .026]
        s.foot = {o: np.stack([np.interp(q, t, (p[:, dn.index(f'Bip01 {b} Foot')])[:, c]) for c in range(3)], 1) * MIR * s.K for o, b in (('L', 'L'), ('R', 'R'))}; s.footR = {o: s.R[:, ix[f'B_{o}_Foot']].copy() for o in 'LR'}
        for i in range(NJ):                                # the donor's keys are 15 a second: take the ripple out
            if ok[i]:
                Q = Ro.from_matrix(s.R[:, i]).as_quat(); [Q.__setitem__(f, -Q[f]) for f in range(1, n) if Q[f] @ Q[f - 1] < 0]
                if close: Q = gaussian_filter1d(Q[:-1] if Q[0] @ Q[-1] > 0 else Q, .8, axis=0, mode='wrap' if Q[0] @ Q[-1] > 0 else 'nearest'); Q = np.concatenate([Q, Q[:1]]) if len(Q) < n else Q
                else: Q = gaussian_filter1d(Q, 1.1, axis=0, mode='nearest')
                s.R[:, i] = Ro.from_quat(Q).as_matrix()
        for n_, k in (('B_Head', 1), ('B_Neck', .4)): s.R[:, ix[n_]] = s.R[:, ix[n_]] @ rv([0, -up * k, 0])[0]
        T_ = mm(s.R[:, ix['B_Spine2']], BR[ix['B_Spine2']].T[None]); s.R[:, ix['B_Neck']] = mm(mm(mm(T_, rx(math.radians(15))), T_.transpose(0, 2, 1)), s.R[:, ix['B_Neck']])      # the donors carry the neck 20 degrees further back than this body: the throat went through the chin
        carry(s.R, np.flatnonzero(~ok))
    def pos(s):
        p = fk(s.R, s.root)
        if getattr(s, 'let_go', None) is not None: m, x = s.let_go; p[m:, ix['Staff']] = x[m:]      # the staff has left the hand
        return p
    def lean(s, w, sideways=0):
        """Extra bend (radians; forwards positive), growing up the spine; the head keeps part of it."""
        for i, n in enumerate(NM):
            f = .35 if n == 'B_Spine' else .7 if n == 'B_Spine1' else .5 if n == 'B_Head' else 1 if n in ('B_Spine2', 'B_Neck') or any(x in n for x in ('Clavicle', 'Arm', 'Forearm', 'Hand', 'Finger')) else 0
            if f: s.R[:, i] = mm(rv(np.c_[np.broadcast_to(w, s.n) * f, np.broadcast_to(sideways, s.n) * f, np.zeros(s.n)]), s.R[:, i])
        carry(s.R); return s
    def turn(s, a):
        """The trunk turns by a (radians, positive: right shoulder forward), growing up the spine; the head keeps looking at the victim."""
        for i, n in enumerate(NM):
            f = .35 if n == 'B_Spine' else .7 if n == 'B_Spine1' else .45 if n == 'B_Neck' else .1 if n == 'B_Head' else 1 if n == 'B_Spine2' or any(x in n for x in ('Clavicle', 'Arm', 'Forearm', 'Hand', 'Finger')) else 0
            if f: s.R[:, i] = mm(rv(np.c_[np.zeros((s.n, 2)), np.broadcast_to(a, s.n) * f]), s.R[:, i])
        carry(s.R); return s
    def damp(s, k):
        """Trunk, neck and head keep share (1-k) of their turn away from the standing pose."""
        for n in ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'): i = ix[n]; a = Ro.from_matrix(s.R[:, i]); b = Ro.from_matrix(np.repeat(S0['R'][i][None], s.n, 0)); s.R[:, i] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * k)).as_matrix()
        carry(s.R); return s
    def eyes(s, w, neck=.45):
        """The head comes level and looks at the victim by share w (n) of the standing pose, the neck by a part of it."""
        for n, k in (('B_Neck', neck), ('B_Head', 1.)): i = ix[n]; a = Ro.from_matrix(s.R[:, i]); b = Ro.from_matrix(np.repeat(S0['R'][i][None], s.n, 0)); s.R[:, i] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * (np.broadcast_to(w, s.n) * k)[:, None])).as_matrix()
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
    def back(c, a, o='L'): j = [j for j in range(NJ) if Clip.under(j, ix[f'B_{o}_Clavicle'])]; c.R[:, j] = mm(rv(np.outer(a, (0, 0, 1 if o == 'L' else -1)))[:, None], c.R[:, j])      # shoulder back, a radians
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
            t = np.repeat(S0['p'][ix[f'B_{o}_Foot']][None], s.n, 0) if T is None else T[o]; s.reach((f'B_{o}_Thigh', f'B_{o}_Calf', f'B_{o}_Foot'), t, w)
            if RT is None and S0 is not None: s.knee(o)
            r = np.repeat(S0['R'][ix[f'B_{o}_Foot']][None], s.n, 0) if RT is None else RT[o]; s.R[:, ix[f'B_{o}_Foot']] = r; s.R[:, ix[f'B_{o}_Toe0']] = r @ (BR[ix[f'B_{o}_Foot']].T @ BR[ix[f'B_{o}_Toe0']])
        return s
    def knee(s, o):
        """The knee points where the planted foot points, off by no more than in the standing pose: turned about the line from hip to ankle."""
        a, b, e = (ix[f'B_{o}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); p = s.pos(); u = unit(p[:, e] - p[:, a]); k = p[:, b] - p[:, a]; k = unit(k - (k * u).sum(1)[:, None] * u); q = S0['p']; u0 = unit(q[e] - q[a]); k0 = q[b] - q[a]; k0 = k0 - (k0 @ u0) * u0; h = np.broadcast_to(unit(k0 * [1, 1, 0]), k.shape).copy(); h[:, 2] = -(h * u).sum(1) / u[:, 2]; h = unit(h); t = np.arctan2((np.cross(k, h) * u).sum(1), (k * h).sum(1)); T = rv(u * t[:, None])
        for i in range(NJ):
            if s.under(i, a): s.R[:, i] = mm(T, s.R[:, i])
        s.info['knee turned deg ' + o] = round(float(np.degrees(np.abs(t)).max()))
    def splay(s, o, low, w, foot):
        """Lying: a knee under the height `low` turns outwards about the line from hip to ankle until it lies on the floor; the foot keeps its own rotation."""
        a, b, e = (ix[f'B_{o}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); p = s.pos(); u = unit(p[:, e] - p[:, a]); k = p[:, b] - p[:, a]; h = (k * u).sum(1)[:, None] * u; r = k - h; q = np.cross(u, r); side = mv(s.R[:, 0] @ BR[0].T, np.array([1. if o == 'L' else -1., 0, 0])); g = np.sign(np.median((q * side).sum(1)[w > .5])) or 1.; A = np.radians(np.arange(0, 121, 3.)); z = (p[:, a] + h)[:, 2:] + r[:, 2:] * np.cos(A) + g * q[:, 2:] * np.sin(A); ok = z >= low; t = np.where(ok.any(1), A[ok.argmax(1)], A[z.argmax(1)]) * w; t = gaussian_filter1d(maximum_filter1d(t, 7), 2., mode='nearest'); T = rv(u * (g * t)[:, None])
        for i in range(NJ):
            if s.under(i, a): s.R[:, i] = mm(T, s.R[:, i])
        f, y = ix[f'B_{o}_Foot'], ix[f'B_{o}_Toe0']; s.R[:, f] = foot; s.R[:, y] = foot @ (BR[f].T @ BR[y]); s.info['knee splay deg ' + o] = round(float(np.degrees(t.max()))); s.info['knee low mm ' + o] = round(float(s.pos()[w > .9, b, 2].min() * 1000)); return s
    def staff(s, grip, b, w=1.0):
        """Right hand on the staff: grip point (n,3) and direction b (n,3, butt to head). The hand follows the forearm, the wrist only tips (soft limits)."""
        f, h, st = ix['B_R_Forearm'], ix['B_R_Hand'], ix['Staff']; b = unit(np.broadcast_to(b, (s.n, 3))); off = BR[h].T @ (Bp[st] - Bp[h])
        arm = ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand')
        for _ in range(6): s.hold(b); s.reach(arm, grip - mv(s.R[:, h], off), w)
        # the elbow swings out or in until the forearm lets the wrist hold the staff's line
        ed = getattr(s, 'edown', None); ed = np.zeros(s.n) if ed is None else ed; A = np.radians(np.arange(-84, 85, 6) if not ed.any() else np.arange(-156, 157, 6)); p = s.pos(); a0, c0, e0 = (p[:, ix[x]] for x in arm); u = unit(e0 - a0); C = np.zeros((s.n, len(A)))
        op = getattr(s, 'opole', None); om = getattr(s, 'omax', 9.); low = getattr(s, 'low', 1.); OUT = mv(s.R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T, np.array([1., 0, 0]))      # opole, omax: least and most distance (m) of the elbow outside the shoulder joint, in chest axes and in the room; low: 1 the elbow stays under the shoulder, 0 it may come up to it
        for i, q in enumerate(A): c1 = a0 + mv(rv(u * q), c0 - a0); e = unit(c1 - e0); d = np.degrees(np.arcsin(np.clip((b * e).sum(1), -1, 1)) + GRIP); d = np.sign(d) * np.maximum(np.abs(d) - getattr(s, 'slant', 0.), 0); C[:, i] = np.maximum(np.abs(d) - 14, 0) ** 2 + .035 * (1 - .9 * ed) * np.degrees(q) ** 2 + (4e4 * np.maximum(0, .27 + c1[:, 0]) ** 2 if op is None else 6e5 * (np.maximum(0, op + ((c1 - a0) * OUT).sum(1)) ** 2 + np.maximum(0, op + (c1 - a0)[:, 0]) ** 2) + 3e5 * np.maximum(0, -(c1 - a0)[:, 0] - om) ** 2 + 6e5 * (1 - low) * np.maximum(0, np.abs(c1[:, 2] - a0[:, 2] - .01) - .025) ** 2) + 4e4 * ed * low * np.maximum(0, c1[:, 2] - np.minimum(a0[:, 2] - .14, e0[:, 2] - .03)) ** 2 + (1.2e5 * (np.maximum(0, .092 - c1[:, 2]) ** 2 + np.maximum(0, c1[:, 2] - .15) ** 2 * ss(1.45, 1.80, s.t)) if src_death(s) else 0)
        if ed.any():                                       # the cheapest way through all frames: the elbow never jumps from one side to the other
            dA = np.degrees(A)[:, None] - np.degrees(A)[None]; T_ = .9 * dA ** 2 * (1 + (np.abs(dA) > 18) * 4); D = C[0] + 9 * np.degrees(A) ** 2; back = []
            for i in range(1, s.n): q = D[:, None] + T_; back.append(q.argmin(0)); D = q.min(0) + C[i]
            i = int((D + 9 * np.degrees(A) ** 2).argmin()); path = [i]
            for q in back[::-1]: i = int(q[i]); path.append(i)
            k = A[path[::-1]]
        else: k = A[C.argmin(1)]
        k = gaussian_filter1d(k[:-1], 2.0, mode='wrap')[np.r_[0:s.n - 1, 0]] if getattr(s, 'loop_', False) else gaussian_filter1d(k, getattr(s, 'ksig', 2.0), mode='nearest'); k = k if getattr(s, 'loop_', False) or S0 is None else k * ss(0, .16, s.t) * (1 if src_death(s) else ss(s.t[-1], s.t[-1] - .22, s.t)); s.info['elbow out deg'] = (round(math.degrees(k.min())), round(math.degrees(k.max())))
        Q = rv(u * k[:, None])
        for i in range(NJ):
            if s.under(i, ix[arm[0]]): s.R[:, i] = mm(Q, s.R[:, i])
        for _ in range(4): s.hold(b); s.reach(arm, grip - mv(s.R[:, h], off), w)
        s.hold(b); s.rel = mm(s.R[:, h].transpose(0, 2, 1), s.R[:, st]); s.info['staff off its line deg'] = round(float(np.degrees(np.arccos(np.clip((s.R[:, st][:, :, 1] * b).sum(1), -1, 1))).max()), 1); s.info['grip off mm'] = round(float(np.linalg.norm(s.pos()[:, st] - grip, axis=1).max() * 1000), 1); return s
    def hold(s, b, lo=None, hi=None):
        w_ = getattr(s, 'wlim', 31); lo, hi = math.radians(-w_ - 1), math.radians(w_ - 1)
        f, h, st = ix['B_R_Forearm'], ix['B_R_Hand'], ix['Staff']; e = s.R[:, f][:, :, 0]; sb = (b * e).sum(1); pr = unit(b - sb[:, None] * e); d = np.arcsin(np.clip(sb, -1, 1)) + GRIP; k = .12; d = np.where(d > hi - k, hi - k + k * np.tanh((d - hi + k) / k), np.where(d < lo + k, lo + k + k * np.tanh((d - lo - k) / k), d)); s.tip = np.degrees(d); d = d[:, None]
        t = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; s.R[:, h] = np.stack([x, t, np.cross(x, t)], -1); s.R[:, st] = mm(s.R[:, h], BR[h].T @ BR[st])
        if hasattr(s, 'slant'):                            # a thrust: the shaft lies slantwise across the palm, up to `slant` degrees (n), where the wrist alone does not reach the line
            v = Ro.from_matrix(minrot(s.R[:, st][:, :, 1], b)).as_rotvec(); l = np.linalg.norm(v, axis=1); m = np.radians(np.maximum(s.slant, 1e-3)); k = m * np.tanh(l / m) / np.maximum(l, 1e-9); s.R[:, st] = mm(rv(v * k[:, None]), s.R[:, st]); s.info['shaft turned in the palm deg'] = round(float(np.degrees(l * k).max()), 1)
    def free_hand(s, lim=32):
        """The casting hand keeps the donor's gesture but never bends the wrist further than lim degrees sideways or up and down."""
        f, h = ix['B_L_Forearm'], ix['B_L_Hand']; ref = BR[f].T @ BR[h]; e = s.R[:, f][:, :, 0]; x = s.R[:, h][:, :, 0]; c = np.degrees(np.arccos(np.clip((e * x).sum(1), -1, 1))); k = np.minimum(1, lim * np.tanh(c / lim) / np.maximum(c, 1e-6)); q = Ro.from_matrix(minrot(x, e)).as_rotvec() * (1 - k)[:, None]; s.R[:, h] = mm(rv(q), s.R[:, h]); s.info['free wrist deg'] = round(float((c * k).max())); return s
    def clear(s, gap=.014):
        """The free hand keeps clear of belt, robe and chest: the wrist is moved out along the surface it would enter, smoothly in time."""
        hi = [ix[n] for n in NM if n.startswith(('B_L_Hand', 'B_L_Finger'))]; hv = np.flatnonzero((part == 'Hand.L') & (W[:, hi].sum(1) > .5)); fv = np.flatnonzero(np.isin(part, ('Skin', 'Cuff.L')) & (W[:, [ix['B_L_Forearm'], ix['B_L_ForearmTwist']]].sum(1) > .8)); fv = fv[::3]; tot = 0
        for _ in range(4):
            carry(s.R); p = s.pos(); D = np.zeros((s.n, 3)); m = np.zeros(s.n); H = skin(s.R, p, np.r_[hv, fv])
            for j, lo, hi_ in ((ix['B_Pelvis'], .55, 1.13), (ix['B_Spine1'], 1.13, 1.34), (ix['B_Spine2'], 1.34, 1.56)):
                T = mm(s.R[:, j], BR[j].T); q = np.einsum('nba,nvb->nva', T, H - p[:, j][:, None]) + Bp[j]; r = np.hypot(q[..., 0], q[..., 1] - C0Y); a_ = np.arctan2(q[..., 0], -(q[..., 1] - C0Y)); e = (body_r(a_, q[..., 2]) + gap - r) * (q[..., 2] > lo) * (q[..., 2] <= hi_); i = e.argmax(1); k = np.arange(s.n); w = e[k, i]; on = w > m; v_ = np.c_[np.sin(a_[k, i]), -np.cos(a_[k, i]), 0 * w]; D[on] = mv(T, v_)[on] * w[on, None]; m = np.maximum(m, w)
            if m.max() < .003: break
            md = 'wrap' if getattr(s, 'loop_', False) or s.name == 'Standing' else 'nearest'; dr = unit(gaussian_filter1d(D, 2.5, axis=0, mode=md) + 1e-9); am = gaussian_filter1d(maximum_filter1d(m, 7, mode=md), 2.0, mode=md); tot = max(tot, m.max()); am = am if md == 'wrap' or s.name == 'Death' else am * ss(0, .13, s.t) * ss(s.t[-1], s.t[-1] - .16, s.t); s.reach(('B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'), p[:, ix['B_L_Hand']] + dr * am[:, None])
        s.info['free hand moved mm'] = round(float(tot * 1000)); return s
    def rolls(s):
        Q = lambda i: mm(s.R[:, i], BR[i].T)
        for o in 'LR':
            u, f, h = (ix[f'B_{o}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); c = par[u]
            a = np.unwrap(twist(mm(mm(s.R[:, u].transpose(0, 2, 1), mm(Q(u), Q(c).transpose(0, 2, 1))), s.R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_UpperArmTwist']] = mm(s.R[:, u], rx(-.55 * a))
            a = np.unwrap(twist(mm(mm(s.R[:, f].transpose(0, 2, 1), mm(Q(h), Q(f).transpose(0, 2, 1))), s.R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); s.R[:, ix[f'B_{o}_ForearmTwist']] = mm(s.R[:, f], rx(.8 * a)); s.info['roll ' + o] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
        return s
    def fingers(s, curl, thumb=None, fan=0.0):
        """Left hand: curl in degrees per joint (n or scalar) added to the modelled half-open hand, fan spreads the fingers."""
        curl = np.broadcast_to(curl, s.n); thumb = curl * .5 if thumb is None else np.broadcast_to(thumb, s.n); fan = np.broadcast_to(fan, s.n); h = ix['B_L_Hand']
        for i in range(1, 6):
            for x in range(1, 4):
                j = ix[f'B_L_Finger{i}{x}']; q = mm(s.R[:, par[j]], BR[par[j]].T @ BR[j]); c = thumb if i == 1 else curl * (1 + .10 * (i - 3)); a = np.radians(np.c_[0 * c, c, (-fan * (3.4 - i) if x == 1 and i > 1 else 0 * c)]); s.R[:, j] = mm(q, Ro.from_rotvec(a).as_matrix())
        return s
    def palm(s, w, N=(0, -1., 0), lim=42.):
        """The open left hand turns its palm towards N by share w (n or scalar): rolled about the forearm, then bent back at the wrist by at most lim degrees."""
        f, h = ix['B_L_Forearm'], ix['B_L_Hand']; e = -s.R[:, f][:, :, 0]; N = unit(np.broadcast_to(np.asarray(N, float), (s.n, 3))); rf = N if N[0, 2] < -.5 else np.broadcast_to(np.array([-.25, 0, -1.]), N.shape); n0 = unit(rf - (rf * e).sum(1)[:, None] * e); a = np.arctan2((N * e).sum(1), (N * n0).sum(1)); L_ = math.radians(lim); a = L_ * np.tanh(a / L_); F = np.cos(a)[:, None] * e - np.sin(a)[:, None] * n0; Z = np.sin(a)[:, None] * e + np.cos(a)[:, None] * n0; M = np.stack([-F, np.cross(Z, -F), Z], -1); H0 = mm(s.R[:, f], BR[f].T @ BR[h]); w = np.broadcast_to(w, s.n); q = []; lp = lambda x: gaussian_filter1d(x, 1.6, mode='nearest')
        for X in (s.R[:, h], M):                            # roll about the forearm and bend apart, so that the hand never turns the long way round
            r = mm(H0.transpose(0, 2, 1), X); a = np.unwrap(twist(r)); i = int(w.argmax()); a -= 2 * math.pi * round((a[0 if X is not M else i] - .2) / 2 / math.pi); q.append((mm(r, rx(-a)), a))
        L2 = math.radians(88); q[1] = (q[1][0], L2 * np.tanh(q[1][1] / L2)); a = lp(q[0][1] * (1 - w) + q[1][1] * w); A, B = Ro.from_matrix(q[0][0]), Ro.from_matrix(q[1][0]); S_ = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * w[:, None])).as_matrix(); s.R[:, h] = mm(mm(H0, S_), rx(a)); s.info['palm roll'] = [round(math.degrees(x)) for x in (q[0][1].min(), q[0][1].max(), q[1][1][i], a.min(), a.max())]; return s
    def ground(s, mode='min'):
        z = skin(s.R, s.pos(), SOLE)[..., 2].min(1); s.root[:, 2] -= z if mode == 'min' else gaussian_filter1d(z, 1.2, mode='wrap'); return s
    def put(s, name, loop=False): s.name = name; s.clear(.026 if name == 'Strike' else .030 if name == 'Attack' else .014); s.rolls(); s.loop = loop; hasattr(s, 'slant') and s.R.__setitem__((slice(None), ix['Staff']), mm(s.R[:, ix['B_R_Hand']], s.rel)); CL[name] = s; return s
def src_death(s): return getattr(s, 'name', '') == 'Death'
GRIP = math.asin(np.clip(-BR[ix['Staff']][:, 1] @ BR[ix['B_R_Hand']][:, 0], -1, 1)); STAFF_LOW, STAFF_TOP = 1.300, .505
def keys(t, K, smooth=True):
    """Authored path: [(time, x, y, z)], cubic with zero speed at both ends, so it passes the keys without stopping."""
    K = np.array(K, float); return CubicSpline(K[:, 0], K[:, 1:], bc_type='clamped')(np.clip(t, K[0, 0], K[-1, 0])) if smooth else PchipInterpolator(K[:, 0], K[:, 1:])(np.clip(t, K[0, 0], K[-1, 0]))
# ---------------------------------------------------------------- standing: staff on the ground beside him, arm stretched out, breathing
AL, AR = ('B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'), ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand'); LARM = np.linalg.norm(loc[ix['B_L_Forearm']]) + np.linalg.norm(loc[ix['B_L_Hand']])
FOOT_Z = Bp[ix['B_L_Foot'], 2]; PLANT = np.array([-.548, -.345, .004]); LEAN = unit(np.array([.030, -.015, 1.0])); GRIP0 = PLANT + LEAN * STAFF_LOW
c = Clip('TITANGRAND', DC['stand'], dur=3.0); br = np.sin(2 * math.pi * c.t / 3); c.R[:] = c.R[:1]; c.root[:] = c.root[:1]; c.root[:, 0] += .004 * np.sin(2 * math.pi * c.t / 3 + 1); c.lean(-.045 + .014 * br, .006 * np.sin(2 * math.pi * c.t / 3 + 1))
for s_, k in (('L', 1), ('R', -1)): i = ix[f'B_{s_}_Clavicle']; q = rv(np.outer(.022 * br * k, (0, -1, 0))); [c.R.__setitem__((slice(None), j), mm(q, c.R[:, j])) for j in range(NJ) if Clip.under(j, i)]
FT = {o: np.repeat((np.array([c.foot[o][0, 0], c.foot[o][0, 1], FOOT_Z]))[None], c.n, 0) for o in 'LR'}; mid = (FT['L'][0] + FT['R'][0]) / 2; [FT[o].__isub__(np.array([mid[0], mid[1] - .03, 0])) for o in 'LR']; c.root[:, :2] -= mid[:2] - [0, .03]
S0 = None; c.feet(FT, c.footR); aL = c.pos()[:, ix['B_L_UpperArm']]; c.reach(AL, aL + unit(np.array([.44, -.22, -.87])) * .95 * LARM + np.c_[0 * br, 0 * br, .003 * br]); c.staff(np.repeat(GRIP0[None], c.n, 0), LEAN); c.free_hand(18); i = ix['B_Head']; x_ = (c.R[0, i] @ BR[i].T)[:, 0]; c.R[:, i] = mm(rv([0, math.asin(x_[2]), 0]), c.R[:, i]); carry(c.R); c.fingers(8 + 2 * br, 2); c.put('Standing', True); S0 = {'R': c.R[0].copy(), 'root': c.root[0].copy(), 'p': c.pos()[0]}; print('stand', c.info, 'tip', c.tip[0].round(1))
def planted(c, far=.93, shift=None):
    """The foot of the staff stays where it stands; the staff leans with the shoulder as far as the arm needs."""
    PLANT, GRIP0 = globals()['PLANT'], globals()['GRIP0']
    if shift is not None: PLANT, GRIP0 = PLANT + shift, GRIP0 + shift
    sh = c.pos()[:, ix['B_R_UpperArm']]; L = LARM + .080; gr = np.broadcast_to(GRIP0, (c.n, 3)).copy()
    for _ in range(12): d = gr - sh; l = np.linalg.norm(d, axis=1, keepdims=True); gr = sh + d * np.clip(l, .62 * L, far * L) / l; gr = PLANT + unit(gr - PLANT) * STAFF_LOW
    q = gaussian_filter1d(gr - GRIP0, 1.5, axis=0, mode='nearest'); gr = PLANT + unit(GRIP0 + q - PLANT) * STAFF_LOW; return gr, unit(gr - PLANT)
def stepping(c, ahead, t0, t1, t2, t3, hips, drop=.020, up=.045, side=0.):
    """The left foot steps towards the victim and back, the hips go with it."""
    a = ss(t0, t1, c.t) - ss(t2, t3, c.t); T = {o: np.repeat(S0['p'][ix[f'B_{o}_Foot']][None], c.n, 0) for o in 'LR'}; T['L'][:, 1] -= ahead * a; T['L'][:, 0] += side * a
    for u, v in ((t0, t1), (t2, t3)): q = np.clip((c.t - u) / (v - u), 0, 1); T['L'][:, 2] += up * np.sin(math.pi * q) ** 1.5
    b = ss(t0, t1 + .10, c.t) - ss(t2 - .05, t3, c.t); c.root += np.c_[0 * b, -hips * b, -drop * b]; c.feet(T); return c
G0 = GRIP0; g_ = lambda t, x, y, z: (t, *(G0 + [x, y, z]))
# ---------------------------------------------------------------- ranged attack: the left hand throws the light, the staff swings forward and down beside it
def attack():
    c = Clip('TITANGRAND', DC['cast_blow'], [(0, 0), (.24, .28), (.38, .42), (.58, .60), (1.50, 1.40)]).damp(.30).ends(.14, .30); stepping(c, .17, .14, .46, .90, 1.24, .085)
    K = [g_(0, 0, 0, 0), g_(.16, .04, .05, .10), (.34, -.50, -.10, 1.46), (.47, -.45, -.33, 1.44), (.58, -.40, -.48, 1.35), (.70, -.385, -.54, 1.27), (.90, -.41, -.48, 1.25), g_(1.20, .01, -.03, .06), g_(1.36, 0, 0, 0), g_(1.50, 0, 0, 0)]
    B = [(0, *LEAN), (.16, .02, .06, 1.0), (.34, -.04, .22, .97), (.47, .04, -.26, .96), (.58, .08, -.58, .81), (.70, .10, -.72, .69), (.90, .08, -.52, .85), (1.20, .04, -.06, 1), (1.36, *LEAN), (1.50, *LEAN)]; c.staff(keys(c.t, K), unit(keys(c.t, B)))
    p = c.pos(); h0 = p[:, ix['B_L_Hand']]; k = (ss(.30, .56, c.t) * ss(1.00, .70, c.t) * .88)[:, None]; c.reach(AL, h0 * (1 - k) + (p[:, ix['B_L_UpperArm']] + np.array([-.075, -.50, .03])) * k)      # the thrown hand ends in front of him, not beside him
    o = ss(.26, .50, c.t) * ss(1.10, .70, c.t); c.free_hand(34); c.palm(o, (0, -1, .05), 66.); c.fingers(8 * (1 - o) - 16 * o + 22 * np.exp(-((c.t - .26) / .09) ** 2), 2 - 12 * o, 5 * o); c.put('Attack')
# ---------------------------------------------------------------- melee: the staff is lifted beside the head and chopped down in front of him
def calm(c, w):
    """The free arm hangs from the shoulder as in the standing pose, by share w (n)."""
    cl = ix['B_L_Clavicle']
    for i in range(NJ):
        if Clip.under(i, ix['B_L_UpperArm']): a = Ro.from_matrix(c.R[:, i]); b = Ro.from_matrix(mm(c.R[:, cl], (S0['R'][cl].T @ S0['R'][i])[None])); c.R[:, i] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
def strike():
    """Step, hips, chest, arm, staff head, each a little after the one before; the arm stretches down and forward, the elbow stays outside the shoulder."""
    c = Clip('TITANGRAND', DC['attack'], [(0, 0), (.34, .27), (.56, .47), (.76, .66), (1.36, 1.20)]).damp(.55).ends(.12, .25); c.wlim = 39; o = ss(.38, .52, c.t) * ss(.94, .74, c.t); c.opole = .11 * (1 - o) + .06 * o; c.omax = 9 * (1 - ss(.0, .3, o)) + .085 * ss(.0, .3, o); c.low = 1 - o; c.slant = 20 * o; c.ksig = 1.2
    c.turn(np.radians(PchipInterpolator([0, .32, .54, .66, .84, 1.16, 1.36], [0, -14, 25, 27, 23, 0, 0])(c.t))); c.lean(-.10 * ss(.40, .60, c.t) * ss(1.12, .76, c.t)); c.eyes(.92 * ss(.10, .40, c.t) * ss(1.34, 1.05, c.t)); c.root[:, 0] += .085 * ss(.30, .54, c.t) * ss(1.18, .80, c.t); stepping(c, .17, .14, .42, .88, 1.18, .090, side=.070)      # half a step to his left: the staff comes straight at the victim and passes his own side
    K = [g_(0, 0, 0, 0), g_(.16, .01, .03, .09), (.33, -.500, -.120, 1.480), (.41, -.500, -.190, 1.490), (.483, -.390, -.430, 1.420), (.533, -.165, -.655, 1.280), (.567, -.062, -.760, 1.150), (.60, -.066, -.775, 1.135), (.66, -.066, -.762, 1.110), (.80, -.125, -.670, 1.165), (1.00, -.420, -.480, 1.280), g_(1.16, .01, -.02, .05), g_(1.30, 0, 0, 0), g_(1.36, 0, 0, 0)]
    e_ = np.radians(PchipInterpolator([.20, .33, .43, .467, .50, .533, .567, .60, .65, .72, .88, 1.16, 1.36], [90, 106, 98, 89, 73, 43, 6, 3, 0, 5, 42, 87, 90])(np.clip(c.t, .20, 1.36))); a_ = np.radians(PchipInterpolator([0, .5, .567, .75, .95, 1.36], [5, 5, 6, 6, 6, 5])(c.t)); b = np.c_[np.cos(e_) * np.sin(a_), -np.cos(e_) * np.cos(a_), np.sin(e_)]; k = (ss(.10, .33, c.t) * ss(1.30, 1.08, c.t))[:, None]      # the staff's rise above the level, and a few degrees inwards
    c.edown = ss(.30, .52, c.t) * ss(1.16, .92, c.t); c.staff(keys(c.t, K), unit(b * k + LEAN * (1 - k)))
    calm(c, ss(.02, .18, c.t) * ss(1.34, 1.10, c.t)); p = c.pos(); w = (ss(.36, .56, c.t) * ss(1.20, .86, c.t))[:, None]; h0 = p[:, ix['B_L_Hand']]; c.reach(AL, h0 * (1 - w) + np.array([.330, .030, .930]) * w); c.free_hand(24); c.fingers(16 * ss(.1, .4, c.t) * ss(1.3, 1.0, c.t) + 8, 4); c.put('Strike')
# ---------------------------------------------------------------- cast: the big gesture the user accepted earlier (donor_glb.py: work/donor_CAST0.npz), its size and timing: both arms thrown high over the head, then down and forward;
# trunk, both hands and the step follow it, only the staff ends with its head at the victim instead of upright
def cast():
    d = np.load(P / 'work/donor_CAST0.npz'); dn = [str(x) for x in d['names']]; q = lambda n: gaussian_filter1d(d['Cast|p'][:, dn.index(n)], .8, axis=0, mode='nearest'); c = Clip('TITANGRAND', DC['stand'], dur=2.7); c.name = 'Cast'; c.R[:] = S0['R']; c.root[:] = S0['root']; assert c.n == len(d['Cast|p'])
    up_ = q('B_Neck') - q('B_Pelvis'); fw = np.arctan2(-up_[:, 1], up_[:, 2]); fw = fw - fw[0]; sd = np.arctan2(up_[:, 0], up_[:, 2]); sd = sd - sd[0]; w0 = ss(0, .10, c.t) * ss(2.7, 2.55, c.t); c.lean(np.where(fw > 0, .95 * fw, 1.3 * fw) * w0, .8 * sd * w0); i = ix['B_Head']; back = rv(np.outer(-.40 * np.maximum(fw, 0) * w0, (1, 0, 0))); c.R[:, i] = mm(back, c.R[:, i]); carry(c.R)
    top = ss(.42, .60, c.t) * ss(1.20, 1.02, c.t); [c.R.__setitem__((slice(None), j), mm(rv(np.outer(.20 * top * k, (0, -1, 0))), c.R[:, j])) for s_, k in (('L', 1), ('R', -1)) for j in range(NJ) if Clip.under(j, ix[f'B_{s_}_Clavicle'])]      # the shoulders go up with the arms
    c.back(.20 * ss(.30, .45, c.t) * ss(1.30, 1.10, c.t))
    c.turn(np.radians(PchipInterpolator([0, .35, .80, 1.05, 1.32, 1.65, 2.20, 2.70], [0, 6, -9, -9, 11, 11, 0, 0])(c.t))); stepping(c, .17, .60, .95, 2.05, 2.42, .100, .026)
    kL = LARM / (np.linalg.norm(d['bind_p'][dn.index('B_L_Forearm')] - d['bind_p'][dn.index('B_L_UpperArm')]) + np.linalg.norm(d['bind_p'][dn.index('B_L_Hand')] - d['bind_p'][dn.index('B_L_Forearm')])); vL = (q('B_L_Hand') - q('B_L_UpperArm')) * kL; vR = (q('B_R_Hand') - q('B_R_UpperArm')) * kL
    vL = vL * (1 - top[:, None]) + np.array([.60, -.40, .69]) / .998 * .955 * LARM * top[:, None] + np.array([.16, -.06, .0]) * np.exp(-((c.t - .56) / .09) ** 2)[:, None]; vR = vR * (1 - top[:, None]) + np.array([-.150, -.020, .440]) * top[:, None] + np.array([-.09, -.05, .0]) * np.exp(-((c.t - .60) / .09) ** 2)[:, None]
    p = c.pos(); sR = p[:, ix['B_R_UpperArm']]; k = (ss(.10, .34, c.t) * ss(1.30, 1.10, c.t))[:, None]; hi = sR + vR + np.array([-.045, -.02, .050]); K = [g_(0, 0, 0, 0), g_(.12, .02, .02, .05), g_(.30, .10, .00, .12), (1.10, -.38, -.10, 1.62), (1.22, -.400, -.490, 1.420), (1.33, -.285, -.765, 1.260), (1.45, -.250, -.835, 1.205), (1.68, -.250, -.825, 1.205), (1.95, -.370, -.56, 1.24), g_(2.30, .01, -.01, .06), g_(2.46, 0, 0, 0), g_(2.70, 0, 0, 0)]; gr = keys(c.t, K, False) * (1 - k) + hi * k
    B = [(0, *LEAN), (.14, .03, -.02, 1.0), (.36, .20, -.46, .86), (.58, .55, -.28, .78), (.76, .88, .10, .40), (.95, .87, .16, .42), (1.10, .55, -.10, .83), (1.22, .24, -.62, .75), (1.35, .15, -.86, .48), (1.47, .13, -.91, .38), (1.70, .13, -.90, .41), (1.95, .08, -.58, .81), (2.30, .03, -.05, 1), (2.46, *LEAN), (2.70, *LEAN)]
    c.edown = ss(.96, 1.36, c.t) * ss(2.34, 1.70, c.t); c.wlim = 39; o = ss(1.12, 1.32, c.t) * ss(2.00, 1.76, c.t); c.opole = .11 * (1 - o) + .02 * o; c.omax = 9 * (1 - ss(.0, .3, o)) + .085 * ss(.0, .3, o); c.low = 1 - o; c.slant = 20 * o; c.ksig = 1.5; c.staff(gaussian_filter1d(gr, 1.2, axis=0, mode='nearest') * (w0 > 0)[:, None] + GRIP0 * (w0 == 0)[:, None], unit(gaussian_filter1d(keys(c.t, B, False), 1.2, axis=0, mode='nearest')))
    c.eyes(.92 * ss(1.05, 1.32, c.t) * ss(2.40, 1.95, c.t)); p = c.pos(); h0 = p[:, ix['B_L_Hand']]; sh = p[:, ix['B_L_UpperArm']]; w = (ss(.03, .30, c.t) * ss(2.62, 2.25, c.t))[:, None]; f_ = (ss(1.15, 1.30, c.t) * ss(1.95, 1.65, c.t))[:, None]; tg = sh + vL * (1 - f_) + np.array([-.030, -.50, .035]) * f_; c.reach(AL, h0 * (1 - w) + tg * w)
    o = ss(1.12, 1.32, c.t) * ss(2.05, 1.72, c.t); hi = np.exp(-((c.t - .88) / .24) ** 2); c.free_hand(34); c.palm(o, (0, -1, .05), 66.); c.fingers(8 - 6 * hi - 16 * o, 2 - 8 * o - 4 * hi, 5 * np.maximum(o, hi)); c.put('Cast')
# ---------------------------------------------------------------- hit; fidget: a blessing with the left hand
def hit():
    c = Clip('TITANGRAND', DC['hit'], [(0, 0), (.10, .15), (.24, .42), (.40, .70), (.70, 1.30)]).damp(.30).ends(.06, .22); c.root[:, :2] = S0['root'][:2] + (c.root[:, :2] - S0['root'][:2]) * .7; c.feet(); gr, b = planted(c); k = np.exp(-((c.t - .26) / .13) ** 2)[:, None]; c.staff(gr, b); c.free_hand(32); c.fingers(8 + 14 * k[:, 0], 4); c.put('Hit')
def fidget():
    c = Clip('PRIEST', DC['fidget'], dur=2.7).damp(.35).ends(.25, .40); c.feet(); c.staff(*planted(c)); c.free_hand(30); o = ss(.35, .60, c.t) * ss(2.35, 2.0, c.t); c.fingers(8 - 6 * o, 2); c.put('Fidget')
# ---------------------------------------------------------------- walk and run, the staff carried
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
def walk():
    """The staff is carried slanting beside him, its foot well clear of the ground; it swings a little against the step."""
    c, T = gait('Walking', DC['walk'], .86, 1.13, .034, .03, .70); T = steps(c, T, 1.45, .57, .045, .100, .035, up=.36, down=-.12); ph = 2 * math.pi * c.t / c.t[-1]; p = c.pos(); sh = p[:, ix['B_R_UpperArm']]; ps = int(np.argmin(T['L'][:-1, 1])) / (c.n - 1); q = np.cos(ph - 2 * math.pi * ps); bob = (c.root[:, 2] - c.root[:-1, 2].mean())
    gr = np.c_[-.455 + 0 * ph, -.335 - .050 * q, 1.235 + .7 * bob + .008 * np.sin(2 * ph)]; b = unit(np.c_[.055 + .010 * np.sin(ph), -.50 + .045 * np.cos(ph - 2 * math.pi * ps - .6), .87 + 0 * ph]); c.staff(gr, b); c.free_hand(24); c.fingers(12, 5); c.info['staff foot height m'] = tuple((gr - b * STAFF_LOW)[:, 2].round(3)[[0, c.n // 4, c.n // 2, 3 * c.n // 4]]); c.wind = .30; c.drag = .945; c.put('Walking', True)
def jog():
    c, T = gait('Jog', DC['run'], .60, 1.0, .055, .033, .45, up=.26, tip=.45); c.steady(); T = steps(c, T, 3.00, .37, .080, .085, .07, up=.44, down=-.06); ph = 2 * math.pi * c.t / c.t[-1]; p = c.pos(); sh = p[:, ix['B_R_UpperArm']]; hd = p[:, ix['B_R_Hand']]; m = (hd - sh)[:-1].mean(0); sw = hd - sh - m; gr = np.repeat(np.array([[-.445, -.390, 1.110]]), c.n, 0) + np.c_[0 * ph, sw[:, 1] * .42, sw[:, 2] * .35 + (c.root[:, 2] - c.root[:-1, 2].mean()) * .8]; b = unit(np.c_[.115 + 0 * ph, -.80 + .06 * np.sin(ph), .60 + .05 * np.cos(ph)]); c.staff(gr, b); c.free_hand(26); c.fingers(26, 12); c.wind = .50; c.drag = .945; c.put('Jog', True)
# ---------------------------------------------------------------- death: the knees give way, he sinks on them, falls forward on his front; the staff goes down beside him
def death():
    global CL
    c = Clip('MONK', DC['death'], [(0, 0), (.16, .10), (.46, .30), (.92, .44), (1.22, .60), (1.50, .78), (1.76, .92), (2.40, 1.36)]); c.name = 'Death'; c.damp((.30 * ss(.2, .5, c.t) * ss(1.45, 1.05, c.t))[:, None]).ends(.18, 0); c.root[:, :2] = S0['root'][:2]
    HARD = np.isin(base_, ('Top', 'Skin', 'Hair', 'Belt')) & (armw < .10); tk = .46
    def contact():                                         # first the toes stand still, then the knees
        p = c.pos(); ty = np.mean([p[:, ix[f'B_{o}_Toe0'], 1] for o in 'LR'], 0); ky = np.mean([p[:, ix[f'B_{o}_Calf'], 1] for o in 'LR'], 0); w = ss(tk - .10, tk + .06, c.t); v = np.gradient(ty) * (1 - w) + np.gradient(ky) * w * ss(1.90, 1.55, c.t); d = -np.cumsum(v); c.root[:, 1] += gaussian_filter1d(d - d[0], 1.0, mode='nearest')
    contact(); X = skin(c.R, c.pos()); p = c.pos(); kn = np.stack([p[:, ix[f'B_{o}_Calf'], 2] for o in 'LR']).min(0) - .062; ft = X[:, SOLE, 2].min(1); hd = X[:, HARD, 2].min(1) - .004; z = np.minimum(np.where(c.t > .30, np.minimum(kn, ft), ft), hd); c.root[:, 2] -= gaussian_filter1d(z, 1.2, mode='nearest')
    X = skin(c.R, c.pos()); z = X[:, HARD, 2].min(1); c.root[:, 2] += gaussian_filter1d(maximum_filter1d(np.maximum(.004 - z, 0), 5), 1.2)
    # feet: on their toes while he kneels, laid flat on the instep at the end
    p = c.pos(); kf = ss(1.05, 1.75, c.t); kr = ss(.26, .52, c.t); FE, RE = {}, {}
    for o, k_ in (('L', 1), ('R', -1)): i = ix[f'B_{o}_Foot']; e_ = p[:, 0] + mv(c.R[:, 0] @ BR[0].T, Bp[i] * [.88, 1, 1.0] - Bp[0]); e_[:, 2] = p[:, i, 2]; FE[o] = p[:, i] * (1 - kf[:, None]) + e_ * kf[:, None]; FE[o][:, 0] += (p[:, 0, 0] + .070 * k_ - FE[o][:, 0]) * ss(.18, .44, c.t); a_ = Ro.from_matrix(c.R[:, i]); b_ = Ro.from_matrix(np.repeat((rv([0, 0, -.30 * k_])[0] @ rv([math.radians(152), 0, 0])[0] @ S0['R'][i])[None], c.n, 0)); RE[o] = (a_ * Ro.from_rotvec((a_.inv() * b_).as_rotvec() * kr[:, None])).as_matrix()
    for _ in range(3):
        c.feet(FE, RE); [c.splay(o, .060, ss(1.05, 1.40, c.t), RE[o]) for o in 'LR']; X = skin(c.R, c.pos())
        for o, m in (('L', part == 'Foot.L'), ('R', part == 'Foot.R')): kl = ss(.95, 1.40, c.t); z = X[:, m, 2].min(1) * (1 - kl) + X[:, m & (V[:, 2] < .125), 2].min(1) * kl; FE[o][:, 2] -= gaussian_filter1d(z - .004, .8, mode='nearest')
    c.feet(FE, RE); [c.splay(o, .060, ss(1.05, 1.40, c.t), RE[o]) for o in 'LR']; c.clear(.034); c.drag = .955
    # the left arm slides forward on the ground
    p = c.pos(); hL = p[:, ix['B_L_Hand']].copy(); kh = ss(1.05, 1.60, c.t)[:, None]; sh = p[:, ix['B_L_UpperArm']]; e_ = sh[-1] * [1, 1, 0] + [.22, -.36, .050]; hL = hL * (1 - kh) + e_ * kh; hL += np.array([.05, -.02, .02]) * (ss(0, .16, c.t) * ss(.60, .36, c.t))[:, None]; hL[:, 2] = np.maximum(hL[:, 2], .050); c.reach(AL, hL); c.free_hand(30); c.palm(ss(1.0, 1.5, c.t), (0, 0, -1), 50)
    # the right hand holds on to the planted staff while he kneels, then lets go: the staff topples forward beside him, its foot slipping back
    tr = .94; arm = [i for i in range(NJ) if Clip.under(i, ix['B_R_UpperArm']) and NM[i] != 'Staff']; D0 = c.R.copy(); gr, b = planted(c, .97, np.c_[-.02 * ss(.08, .36, c.t), -.10 * ss(.08, .40, c.t), .04 * np.sin(np.pi * np.clip((c.t - .06) / .34, 0, 1)) ** 2]); c.staff(gr, b); A = c.R.copy(); c.R[:] = D0
    p = c.pos(); sh = p[:, ix['B_R_UpperArm']]; e_ = sh[-1] * [1, 1, 0] + [-.30, -.27, .045]; hR = p[:, ix['B_R_Hand']] * 0 + e_; hR = np.where((c.t < 1.5)[:, None], hR + np.c_[0 * c.t, 0 * c.t, .25 * ss(1.5, 1.1, c.t)], hR)
    for i in [i for i in range(NJ) if Clip.under(i, ix['B_R_UpperArm'])]: c.R[:, i] = mm(c.R[:, par[i]], S0['R'][par[i]].T @ S0['R'][i])      # from the standing arm, so that the shoulder does not wind up
    c.reach(AR, hR); f_, h_ = ix['B_R_Forearm'], ix['B_R_Hand']; c.R[:, h_] = mm(c.R[:, f_], BR[f_].T @ BR[h_]); k = ss(tr, 1.42, c.t)
    B_ = c.R.copy()
    for i in arm: q = par[i]; x, y = (Ro.from_matrix(mm(M_[:, q].transpose(0, 2, 1), M_[:, i])) for M_ in (A[np.minimum(np.arange(c.n), int(math.ceil(tr * 30)))], B_)); c.R[:, i] = mm(c.R[:, q], (x * Ro.from_rotvec((x.inv() * y).as_rotvec() * k[:, None])).as_matrix())      # bone by bone against its parent: nothing winds up
    for _ in range(5):                                     # hands rise by what they would sink into the floor
        p = c.pos(); X = skin(c.R, p); m = {o: W[:, [i for i in range(NJ) if Clip.under(i, ix[f'B_{o}_UpperArm'])]].sum(1) > .5 for o in 'LR'}; e = {o: np.maximum(.004 - X[:, m[o], 2].min(1), 0) * (c.t > .9) for o in 'LR'}
        if max(e['L'].max(), e['R'].max()) < .002: break
        for o, a_ in (('L', AL), ('R', AR)): q = p[:, ix[f'B_{o}_Hand']]; q[:, 2] += gaussian_filter1d(maximum_filter1d(e[o], 5), 1.5, mode='nearest'); c.reach(a_, q)
        c.palm(ss(1.0, 1.5, c.t), (0, 0, -1), 50); c.fingers(8 + 14 * ss(.2, .5, c.t) * ss(1.3, 1.0, c.t) - 6 * ss(1.2, 1.6, c.t), 4)
    d, e = e['R'], e['L']; st = ix['Staff']; m = int(math.ceil(tr * 30)); foot = (gr - b * STAFF_LOW)[m]; b0 = b[m]; R0_ = A[m, st]; go = unit(np.array([-.34, -.94, 0])); th0 = math.acos(np.clip(b0[2], -1, 1)); u = np.clip((c.t - c.t[m]) / .64, 0, 1); th = th0 + (math.pi / 2 - th0) * u ** 1.45; th -= math.radians(3.5) * np.sin(math.pi * np.clip((c.t - c.t[m] - .64) / .17, 0, 1))      # it tips from the moment the hand opens
    ax0 = np.cross(b0, go); x_ = np.zeros((c.n, 3)); q_ = np.load(P / 'work/staff.npz')['v']
    for f in range(m, c.n):
        v = ss(0, 1, u[f]); hz = unit(b0 * [1, 1, 0] * (1 - v) + go * v + 1e-6); bf = hz * math.sin(th[f]) + np.array([0, 0, math.cos(th[f])]); R_ = minrot(b0[None], bf[None])[0] @ R0_; wx = unit(np.cross([0, 0, 1.], bf)); a_ = math.atan2(np.cross(R_[:, 0], wx) @ bf, R_[:, 0] @ wx); a_ = (a_ + math.pi / 2) % math.pi - math.pi / 2; R_ = rv(bf * a_ * v)[0] @ R_; ft = foot + np.array([.02, .62, 0]) * ss(.15, 1, u[f]); c.R[f, st] = R_; x_[f] = ft + bf * STAFF_LOW; x_[f, 2] += .003 - (q_ @ R_.T + x_[f])[:, 2].min()
    c.R[:m, st] = A[:m, st]; c.let_go = (m, x_)
    print('death: arms still under the floor mm', np.round(d.max() * 1000), np.round(e.max() * 1000)); c.fingers(8 + 14 * ss(.2, .5, c.t) * ss(1.3, 1.0, c.t) - 6 * ss(1.2, 1.6, c.t), 4); c.rolls(); c.death = True; CL['Death'] = c; c.loop = False
MAKE = dict(Attack=attack, Strike=strike, Cast=cast, Hit=hit, Fidget=fidget, Walking=walk, Jog=jog, Death=death)
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a in MAKE or a == 'Standing']; [f() for n, f in MAKE.items() if not only or n in only]
    if os.environ.get('RAW'):
        old = dict(np.load(P / 'work/raw.npz')) if only and (P / 'work/raw.npz').exists() else {}
        for n, c in CL.items(): carry(c.R, [i for i in follow if NM[i].startswith(('Skirt', 'Front', 'Lock'))]); old.update({n + '|R': c.R, n + '|p': c.pos(), n + '|s': c.t[-1]}); print(n.ljust(9), c.n, c.info)
        np.savez_compressed(P / 'work/raw.npz', **old)
    else: import cloth; cloth.finish(CL, S0, globals(), only)
