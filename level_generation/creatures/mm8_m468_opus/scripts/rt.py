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
        """four strongest weights, frame by frame"""
        if not hasattr(s, 'I4'): s.I4 = np.argsort(-s.W, 1)[:, :4]; s.W4 = np.take_along_axis(s.W, s.I4, 1); s.H4 = np.c_[s.V, np.ones(len(s.V))]
        A = R @ s.BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, s.Bp); M = np.concatenate([A, t[..., None]], 3); I, W, H = s.I4[sel], s.W4[sel], s.H4[sel]; return np.stack([np.einsum('va,vka,vk->v', H, m[I][:, :, c], W) for m in M for c in range(3)], 1).T.reshape(len(R), 3, -1).transpose(0, 2, 1)
def mirrored(r, R, root, t):
    """left and right exchanged"""
    sw = [r.ix[{'B_VestA': 'B_VestC', 'B_VestC': 'B_VestA', 'B_FlapL': 'B_FlapR', 'B_FlapR': 'B_FlapL'}.get(n[:-1], n[:-1]) + n[-1] if n.startswith(('B_Vest', 'B_Flap')) else n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_')] for n in r.NM]; M = np.diag([-1., 1, 1]); return M @ R[:, sw] @ np.diag([1., -1, 1]), root * [-1, 1, 1], t
class Donor:
    def __init__(s, rig, name):
        s.r = rig; d = np.load(P / f'work/donor_{name}.npz'); s.d = d; s.N = [str(x).replace('vampiresB ', 'Bip01 ').replace('FHP ', 'Bip01 ') for x in d['names']]; st = next(k[:-2] for k in d.files if k.lower().startswith('stand') and k.endswith('|R')); i = s.N.index; s.st = st; R, p = d[st + '|R'][0], d[st + '|p'][0]
        sp = [x for x in ('Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Spine3') if x in s.N]; pel = 'Bip01 Pelvis' if 'Bip01 Pelvis' in s.N and (R[i('Bip01 Pelvis')][:, 0] @ R[i(sp[0])][:, 0]) > .9 and (R[i('Bip01 Pelvis')][:, 1] @ R[i(sp[0])][:, 1]) > .9 else sp[0]
        rest = [x for x in sp if x != pel]; s.map = {'B_Pelvis': pel, 'B_Spine': rest[0], 'B_Spine1': rest[min(1, len(rest) - 1)], 'B_Spine2': rest[-1]}; s.pel = pel; s.clips = [k[:-2] for k in d.files if k.endswith('|R')]
        cf = np.mean([np.linalg.norm(p[i(f'Bip01 {q} Calf')] - p[i(f'Bip01 {q} Foot')]) for q in 'LR']); s.legs = 'Bip01 L Thigh' in s.N; L = cf + np.mean([np.linalg.norm(p[i(f'Bip01 {q} Thigh')] - p[i(f'Bip01 {q} Calf')]) for q in 'LR']) if s.legs else cf * 2.05; s.K = rig.leg / L; s.P0 = p[i(pel)]; print(name, 'pelvis from', pel, 'scale', round(s.K, 3))
    def get(s, clip, warp=None, close=0, dur=None, mirror=False, phase=None):
        o = s.get_(clip, warp, close, dur, phase); return mirrored(s.r, *o) if mirror else o
    def get_(s, clip, warp=None, close=0, dur=None, phase=None):
        """Clip at 30 fps on our joints (world rotations) and the scaled pelvis path. warp: [(new time, donor time), ...]; close: loop gap in seconds."""
        r = s.r; R, p, t = s.d[clip + '|R'], s.d[clip + '|p'], s.d[clip + '|t']
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
        if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
        if phase: src = phase(tn / T) * t[-1]                       # share of the new loop -> share of the donor's
        src = np.clip(src, 0, t[-1]); out = np.zeros((n, len(r.NM), 3, 3))
        for j, nm in enumerate(r.NM):
            dn = s.map.get(nm, r.dj[j])
            if dn and dn in s.N: out[:, j] = Slerp(t, Ro.from_matrix(R[:, s.N.index(dn)]))(src).as_matrix()
            elif r.par[j] >= 0: out[:, j] = out[:, r.par[j]] @ r.BR[r.par[j]].T @ r.BR[j]
        q = p[:, s.N.index(s.pel)]; q = np.stack([np.interp(src, t, q[:, c]) for c in range(3)], 1); root = (q - s.P0) * s.K; root[:, 2] += r.Bp[0, 2]; root[:, :2] += r.Bp[0, :2]; return out, root, tn
