"""Rig, limb solvers and donor retargeting (donor world rotations on our joints), 30 frames per second."""
import math, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def rot(ax, a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), ax)).as_matrix()
rx, ry, rz = (lambda a, v=v: rot(v, a) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
def mix(A, B, w):
    """rotation blend, frame by frame"""
    A = np.asarray(A); B = np.broadcast_to(B, A.shape); w = np.broadcast_to(np.asarray(w, float), len(A)); d = Ro.from_matrix(np.einsum('nji,njk->nik', A, B)).as_rotvec(); return np.einsum('nij,njk->nik', A, Ro.from_rotvec(d * w[:, None]).as_matrix())
def smoothR(R, s, wrap=False):
    if s <= 0: return R
    q = Ro.from_matrix(R).as_quat()
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return Ro.from_quat(gaussian_filter1d(q, s, axis=0, mode='nearest')).as_matrix()
class Rig:
    def __init__(s, file='work/rig.npz'):
        g = np.load(P / file); s.g = g; s.NM = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.NM)}; s.par = g['parent']; s.Bp, s.BR = g['pos'], g['R']; s.V, s.W, s.F, s.part = g['v'], g['w'], g['f'], g['part']; s.PN = [str(x) for x in g['parts']]; s.dj = [str(x) for x in g['donor']]
        s.loc = np.array([s.BR[s.par[i]].T @ (s.Bp[i] - s.Bp[s.par[i]]) if s.par[i] >= 0 else s.Bp[i] for i in range(len(s.NM))]); s.LR = np.array([s.BR[s.par[i]].T @ s.BR[i] if s.par[i] >= 0 else s.BR[i] for i in range(len(s.NM))])
        ln = lambda a, b: np.linalg.norm(s.Bp[s.ix[a]] - s.Bp[s.ix[b]]); s.L = {(q, k): (ln(f'B_{q}_{a}', f'B_{q}_{b}'), ln(f'B_{q}_{b}', f'B_{q}_{c}')) for q in 'LR' for k, a, b, c in (('arm', 'UpperArm', 'Forearm', 'Hand'), ('leg', 'Thigh', 'Calf', 'Foot'))}; s.leg = sum(s.L['L', 'leg'])
        s.kin = {i: [j for j in range(len(s.NM)) if s.under(j, i)] for i in range(len(s.NM))}
    def under(s, j, i):
        while j >= 0:
            if j == i: return True
            j = s.par[j]
        return False
    def fk(s, R, root):
        p = np.zeros((len(R), len(s.NM), 3))
        for i in range(len(s.NM)): p[:, i] = root if s.par[i] < 0 else p[:, s.par[i]] + np.einsum('nij,j->ni', R[:, s.par[i]], s.loc[i])
        return p
    def follow(s, R, names):
        """joints that keep their rest angle to their parent"""
        for n in names: i = s.ix[n]; R[:, i] = R[:, s.par[i]] @ s.LR[i]
        return R
    def skin(s, R, p, sel=slice(None)):
        if not hasattr(s, 'I4'): s.I4 = np.argsort(-s.W, 1)[:, :4]; s.W4 = np.take_along_axis(s.W, s.I4, 1); s.H4 = np.c_[s.V, np.ones(len(s.V))]
        A = R @ s.BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, s.Bp); M = np.concatenate([A, t[..., None]], 3); I, W, H = s.I4[sel], s.W4[sel], s.H4[sel]; return np.stack([np.einsum('va,vka,vk->v', H, m[I][:, :, c], W) for m in M for c in range(3)], 1).T.reshape(len(R), 3, -1).transpose(0, 2, 1)
    def solve(s, R, root, q, kind, T, pole, lim=.996):
        """two-bone solver: q 'L'/'R', kind 'arm'/'leg', T target of the end joint, pole: where elbow or knee points"""
        a, b = ('UpperArm', 'Forearm') if kind == 'arm' else ('Thigh', 'Calf'); ia, ib = s.ix[f'B_{q}_{a}'], s.ix[f'B_{q}_{b}']; p = s.fk(R, root)[:, ia]; L1, L2 = s.L[q, kind]; d = np.asarray(T, float) - p; D = np.linalg.norm(d, axis=1); m = (L1 + L2) * lim; D2 = np.where(D > m * .97, m * .97 + (m * .03) * (1 - np.exp(-(D - m * .97) / (m * .03))), D); D2 = np.maximum(D2, abs(L1 - L2) * 1.05); u = unit(d); pole = np.broadcast_to(np.asarray(pole, float), u.shape); e = unit(pole - u * (pole * u).sum(1, keepdims=True)); c = np.clip((L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * L1 * D2), -1, 1); U = u * c[:, None] + e * np.sqrt(1 - c ** 2)[:, None]; W = unit(u * D2[:, None] - U * L1); y = unit(np.cross(u, e))
        for i, v in ((ia, U), (ib, W)): R[:, i] = np.stack([-v, y, np.cross(-v, y)], 2)
        return R
    def pole(s, R, root, q, kind):
        a, b, c = ('UpperArm', 'Forearm', 'Hand') if kind == 'arm' else ('Thigh', 'Calf', 'Foot'); p = s.fk(R, root); a, b, c = (p[:, s.ix[f'B_{q}_{x}']] for x in (a, b, c)); u = unit(c - a); e = (b - a) - u * ((b - a) * u).sum(1, keepdims=True); return e
    def twists(s, R):
        """roll of the upper arm fades to the shoulder, roll of the hand fades to the elbow"""
        for q in 'LR':
            u, c = s.ix[f'B_{q}_UpperArm'], s.ix[f'B_{q}_Clavicle']; base = R[:, c] @ s.LR[u]; ax0, ax1 = base[:, :, 0], R[:, u][:, :, 0]; v = np.cross(ax0, ax1); sn = np.linalg.norm(v, axis=1); an = np.arctan2(sn, (ax0 * ax1).sum(1)); sw = Ro.from_rotvec(v / np.maximum(sn, 1e-9)[:, None] * an[:, None]).as_matrix() @ base; R[:, s.ix[f'B_{q}_UpperArmTwist']] = mix(sw, R[:, u], .35)
            f, h, t = (s.ix[f'B_{q}_{x}'] for x in ('Forearm', 'Hand', 'ForearmTwist')); rel = np.einsum('nji,njk->nik', R[:, f] @ s.LR[h], R[:, h]); rv = Ro.from_matrix(np.einsum('ij,njk,lk->nil', s.LR[h], rel, s.LR[h])).as_quat(); rv = np.where(rv[:, 3:] < 0, -rv, rv); tw = 2 * np.arctan2(rv[:, 0], rv[:, 3]); R[:, t] = R[:, f] @ rx(tw * .62)
        return R
    def hand(s, R, q, fingers, palm):
        """hand from the direction of its fingers and the direction out of its palm"""
        f = unit(np.broadcast_to(np.asarray(fingers, float), (len(R), 3))); p = np.broadcast_to(np.asarray(palm, float), (len(R), 3)); p = unit(p - f * (p * f).sum(1, keepdims=True)); R[:, s.ix[f'B_{q}_Hand']] = np.stack([-f, np.cross(p, -f), p], 2); return R
    def curl(s, R, q, C, spread=0.):
        """C (n or 1, 5, 3) degrees per finger joint, spread in degrees between the fingers"""
        C = np.broadcast_to(np.radians(C), (len(R), 5, 3)); sp = np.broadcast_to(np.radians(spread), len(R)); k = 1 if q == 'L' else -1
        for f in range(5):
            for j in range(3): i = s.ix[f'B_{q}_Finger{f + 1}{j + 1}']; L = s.LR[i][None] @ ry(C[:, f, j]); L = rz(k * sp * ([1.6, 1, .25, -.45, -1.1][f])) @ L if j == 0 else L; R[:, i] = R[:, s.par[i]] @ L
        return R
def mirrored(r, R, root, t):
    sw = [r.ix[n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_')] for n in r.NM]; M = np.diag([-1., 1, 1]); return M @ R[:, sw] @ np.diag([1., -1, 1]), root * [-1, 1, 1], t
class Donor:
    def __init__(s, rig, key):
        name, s.key = json.loads((P / 'work/donor_clips.json').read_text())['rigs'][key], key; s.r = rig; d = np.load(P / f'work/donor_{name}.npz'); s.d = d; s.N = [str(x).replace('Bip02', 'Bip01') for x in d['names']]; s.N = [{'Xhead': 'Bip01 Head'}.get(x, x) for x in s.N]; st = next(k[:-2] for k in d.files if k.lower().startswith('stand') and k.endswith('|R')); i = s.N.index; R, p = d[st + '|R'][0], d[st + '|p'][0]
        sp = [x for x in ('Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Spine3') if x in s.N]; pel = 'Bip01 Pelvis' if (R[i('Bip01 Pelvis')][:, 0] @ R[i(sp[0])][:, 0]) > .8 and (R[i('Bip01 Pelvis')][:, 1] @ R[i(sp[0])][:, 1]) > .8 else sp[0]
        s.map = {'B_Pelvis': pel, 'B_Spine': sp[min(1, len(sp) - 1)], 'B_Spine2': sp[-1]}; s.pel = pel; s.clips = [k[:-2] for k in d.files if k.endswith('|R')]
        if 'Bip01 L HorseLink' in s.N: s.map |= {}      # the leg of this donor has a third bone: only its arms and trunk are used
        for q in 'LR':
            for a in ('Toe0', 'Toe2', 'Toe11'):
                if f'Bip01 {q} {a}' in s.N: s.map[f'B_{q}_Toe0'] = f'Bip01 {q} {a}'; break
        ln = lambda a, b: np.linalg.norm(p[i(a)] - p[i(b)]); L = np.mean([ln(f'Bip01 {q} Thigh', f'Bip01 {q} Calf') + ln(f'Bip01 {q} Calf', f'Bip01 {q} Foot') for q in 'LR']); s.K = rig.leg / L; s.P0 = p[i(pel)]; s.st = st
    def get(s, clip, warp=None, dur=None, mirror=False):
        """30 fps on our joints (world rotations) and the scaled pelvis path. warp: [(new time, donor time), ...]"""
        r = s.r; R, p, t = s.d[clip + '|R'], s.d[clip + '|p'], s.d[clip + '|t']; T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n)
        if warp: from scipy.interpolate import PchipInterpolator as PC; src = PC(*zip(*warp))(tn)
        else: src = tn * t[-1] / T
        src = np.clip(src, 0, t[-1]); out = np.zeros((n, len(r.NM), 3, 3)); sl = lambda dn: Slerp(t, Ro.from_matrix(R[:, s.N.index(dn)]))(src).as_matrix()
        for j, nm in enumerate(r.NM):
            dn = s.map.get(nm, r.dj[j])
            if nm == 'B_Spine1': out[:, j] = mix(out[:, r.ix['B_Spine']], sl(s.map['B_Spine2']), .5)
            elif dn and dn in s.N: out[:, j] = sl(dn)
            elif r.par[j] >= 0: out[:, j] = out[:, r.par[j]] @ r.LR[j]
        q = p[:, s.N.index(s.pel)]; q = np.stack([np.interp(src, t, q[:, c]) for c in range(3)], 1); root = (q - s.P0) * s.K; root[:, 2] += r.Bp[0, 2]; root[:, :2] += r.Bp[0, :2]; o = (out, root, tn); return mirrored(r, *o) if mirror else o
class SetDonor(Donor):
    """the local humanoid set: T-pose, faces +y, bones along +y, scaled matrices. Turns are taken against its bind pose, our arms and legs swung into the same T-pose first."""
    def __init__(s, rig, key):
        s.r, s.key = rig, key; name = json.loads((P / 'work/donor_clips.json').read_text())['rigs'][key]; d = np.load(P / f'work/donor_{name}.npz'); N = [str(x) for x in d['names']]; i = N.index; G = np.diag([-1., -1, 1]); un = lambda M: M / np.linalg.norm(M, axis=-2, keepdims=True); B, bp = un(d['bind_R']), d['bind_p'] @ G; s.clips = [k[:-2] for k in d.files if k.endswith('|R')]; s.c = {}
        def child(n):
            for a, b in (('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'), ('Calf', 'Foot')):
                if n.endswith(a): return n[:4] + b
        T = {}
        for j, n in enumerate(rig.NM):
            if n not in N: continue
            c = child(n); up = n[:4] + 'Forearm' if n.endswith('Hand') else None
            if c: a, b = unit(rig.Bp[rig.ix[c]] - rig.Bp[j]), unit(bp[i(c)] - bp[i(n)]); v = np.cross(a, b); an = math.atan2(np.linalg.norm(v), a @ b); Q = Ro.from_rotvec(unit(v) * an).as_matrix(); T[n] = Q @ rig.BR[j]
            elif up: T[n] = T[up] @ rig.BR[rig.ix[up]].T @ rig.BR[j]
            else: T[n] = rig.BR[j]
        for c in s.clips: R = un(d[c + '|R']); s.c[c] = ({n: G @ R[:, i(n)] @ B[i(n)].T @ G @ T[n] for n in T}, (d[c + '|p'][:, i('B_Pelvis')] * .01 - bp[i('B_Pelvis')] @ G) @ G, d[c + '|t'])
        s.K = rig.leg / (np.linalg.norm(bp[i('B_L_Thigh')] - bp[i('B_L_Calf')]) + np.linalg.norm(bp[i('B_L_Calf')] - bp[i('B_L_Foot')]))
    def get(s, clip, warp=None, dur=None, mirror=False):
        r = s.r; D, q, t = s.c[clip]; T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n)
        if warp: from scipy.interpolate import PchipInterpolator as PC; src = PC(*zip(*warp))(tn)
        else: src = tn * t[-1] / T
        src = np.clip(src, 0, t[-1]); out = np.zeros((n, len(r.NM), 3, 3))
        for j, nm in enumerate(r.NM): out[:, j] = Slerp(t, Ro.from_matrix(D[nm]))(src).as_matrix() if nm in D else (out[:, r.par[j]] @ r.LR[j] if r.par[j] >= 0 else r.BR[j])
        root = np.stack([np.interp(src, t, q[:, c]) for c in range(3)], 1) * s.K + r.Bp[0]; o = (out, root, tn); return mirrored(r, *o) if mirror else o
def donor(r, key): return (SetDonor if key == 'H' else Donor)(r, key)
