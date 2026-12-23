"""Retarget library: donor world rotations on our joints. Shared by audition.py and clips.py."""
import math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
def twist(q, axis=0): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def rx(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (1, 0, 0))).as_matrix()
def ry(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (0, 1, 0))).as_matrix()
def rz(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (0, 0, 1))).as_matrix()
def outer(V, F):
    """Faces that look away from the body: the undersides of collar and hair are not the outside of anything."""
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); d = T.mean(1) - [0, -.028, 0]; d[:, 2] = 0; d = d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None] + [0, 0, .6]; return (n * d).sum(1) > 0
class Rig:
    def __init__(s, file):
        g = np.load(P / file); s.g = g; s.NM = [str(x) for x in g['names']]; s.ix = {n: i for i, n in enumerate(s.NM)}; s.par = g['parent']; s.Bp, s.BR = g['pos'], g['R']; s.V, s.W = g['v'], g['w']; s.dj = [str(x) for x in g['donor']]
        s.loc = np.array([s.BR[s.par[i]].T @ (s.Bp[i] - s.Bp[s.par[i]]) if s.par[i] >= 0 else s.Bp[i] for i in range(len(s.NM))])
        s.leg = np.mean([np.linalg.norm(s.Bp[s.ix[f'B_{q}_Thigh']] - s.Bp[s.ix[f'B_{q}_Calf']]) + np.linalg.norm(s.Bp[s.ix[f'B_{q}_Calf']] - s.Bp[s.ix[f'B_{q}_Foot']]) for q in 'LR'])
    def fk(s, R, root):
        p = np.zeros((len(R), len(s.NM), 3))
        for i in range(len(s.NM)): p[:, i] = root if s.par[i] < 0 else p[:, s.par[i]] + np.einsum('nij,j->ni', R[:, s.par[i]], s.loc[i])
        return p
    def skin(s, R, p, sel=slice(None)):
        A = R @ s.BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, s.Bp); w = s.W[sel]; return np.einsum('vj,njab,vb->nva', w, A, s.V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
class Donor:
    def __init__(s, rig, name):
        s.r = rig; d = np.load(P / f'work/donor_{name}.npz'); s.d = d; s.N = [str(x) for x in d['names']]; st = next(k[:-2] for k in d.files if k.lower().startswith('stand') and k.endswith('|R')); i = s.N.index; s.st = st; R, p = d[st + '|R'][0], d[st + '|p'][0]
        sp = [x for x in ('Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Spine3') if x in s.N]; pel = 'Bip01 Pelvis' if 'Bip01 Pelvis' in s.N and (R[i('Bip01 Pelvis')][:, 0] @ R[i(sp[0])][:, 0]) > .9 and (R[i('Bip01 Pelvis')][:, 1] @ R[i(sp[0])][:, 1]) > .9 else sp[0]
        s.map = {'B_Pelvis': pel, 'B_Spine': sp[len(sp) // 2 if len(sp) > 2 else -1], 'B_Spine1': sp[-1]}; s.pel = pel; s.clips = [k[:-2] for k in d.files if k.endswith('|R')]
        L = np.mean([np.linalg.norm(p[i(f'Bip01 {q} Thigh')] - p[i(f'Bip01 {q} Calf')]) + np.linalg.norm(p[i(f'Bip01 {q} Calf')] - p[i(f'Bip01 {q} Foot')]) for q in 'LR']); s.K = rig.leg / L; s.P0 = p[i(pel)]; print(name, 'pelvis from', pel, 'scale', round(s.K, 3))
    def get(s, clip, warp=None, close=0, dur=None):
        """Clip at 30 fps on our joints (world rotations) and the scaled pelvis path. warp: [(new time, donor time), ...]; close: loop gap in seconds."""
        r = s.r; R, p, t = s.d[clip + '|R'], s.d[clip + '|p'], s.d[clip + '|t']
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
        if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
        src = np.clip(src, 0, t[-1]); out = np.zeros((n, len(r.NM), 3, 3))
        for j, nm in enumerate(r.NM):
            dn = s.map.get(nm, r.dj[j])
            if dn and dn in s.N: out[:, j] = Slerp(t, Ro.from_matrix(R[:, s.N.index(dn)]))(src).as_matrix()
            elif r.par[j] >= 0: out[:, j] = out[:, r.par[j]] @ r.BR[r.par[j]].T @ r.BR[j]
        q = p[:, s.N.index(s.pel)]; q = np.stack([np.interp(src, t, q[:, c]) for c in range(3)], 1); root = (q - s.P0) * s.K; root[:, 2] += r.Bp[0, 2]; root[:, :2] += r.Bp[0, :2]; return out, root, tn
