"""Rig, donor retargeting by rest-pose differences, two-bone reach, bow and string. Shared by audition.py and clips.py. Blender axes: he looks to -y, left = +x, z up."""
import math, os
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
import bow as BW
P = BW.P; g = dict(np.load(P / ('work/rig.npz' if os.environ.get('PROXY') else 'work/rig_real.npz'))); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM); V, W, FC = g['v'], g['w'], g['f']; CLIP = float(g['clip'])
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); NB = ix['Bow']; HL, HR = ix['B_L_Hand'], ix['B_R_Hand']; AR = ix['Arrow']; GRIP = .078; FEET = np.isin(W.argmax(1), [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Foot', 'Toe0')]); BODY = W.argmax(1) < NB
unit = lambda x: np.asarray(x, float) / np.linalg.norm(x, axis=-1, keepdims=True); rv = lambda v: Ro.from_rotvec(v).as_matrix(); HOLD = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]])     # bow axes in the bow hand: forwards = along the hand, up = the thumb
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def minrot(a, b):
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-9 else rv(c / s * math.atan2(s, a @ b))
def slerpR(A, B, w): a = Ro.from_matrix(A); return (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(B)).as_rotvec() * np.broadcast_to(np.asarray(w, float), len(A))[:, None])).as_matrix()
def dmap(names):
    n0 = ' '.join(names); o = {}
    if 'mixamorig' in n0:
        q = next(n for n in names if n.endswith(':Hips'))[:-4]; m = {'B_Pelvis': 'Hips', 'B_Spine': 'Spine', 'B_Spine1': 'Spine1', 'B_Spine2': 'Spine2', 'B_Neck': 'Neck', 'B_Head': 'Head'}
        for s, l in (('L', 'Left'), ('R', 'Right')): m |= {f'B_{s}_Clavicle': l + 'Shoulder', f'B_{s}_UpperArm': l + 'Arm', f'B_{s}_Forearm': l + 'ForeArm', f'B_{s}_Hand': l + 'Hand', f'B_{s}_Thigh': l + 'UpLeg', f'B_{s}_Calf': l + 'Leg', f'B_{s}_Foot': l + 'Foot', f'B_{s}_Toe0': l + 'ToeBase'}
        return {k: q + v for k, v in m.items() if q + v in names}
    pre = 'FHP ' if 'FHP ' in n0 else 'Bip01 ' if 'Bip01 ' in n0 else 'B_'; sp = [n for n in names if n.startswith(pre + 'Spine')]; o = {'B_Pelvis': pre + 'Pelvis' if pre + 'Pelvis' in names else sp[0], 'B_Spine': sp[0], 'B_Spine1': sp[len(sp) // 2], 'B_Spine2': sp[-1], 'B_Neck': pre + 'Neck', 'B_Head': pre + 'Head'}; sep = ' ' if pre != 'B_' else '_'
    for s in 'LR':
        for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'):
            if pre + s + sep + x in names: o[f'B_{s}_{x}'] = pre + s + sep + x
    return {k: v for k, v in o.items() if v in names}
CHILD = {'UpperArm': 'Forearm', 'Forearm': 'Hand', 'Thigh': 'Calf', 'Calf': 'Foot', 'Foot': 'Toe0'}
def load(key):
    d = np.load(P / f'work/donors/{key}.npz'); names = [str(x) for x in d['names']]; M = dmap(names); S = {k: names.index(v) for k, v in M.items()}; R0, p0 = d['R0'], d['p0']; a = p0[S['B_L_UpperArm']] - p0[S['B_R_UpperArm']]; yaw = -math.atan2(a[1], a[0]); q = round(yaw / (math.pi / 2)) * math.pi / 2; fl = rv([0, 0, q]); R, p, p0 = d['R'], d['p'] @ fl.T, p0 @ fl.T; out, AL = {}, {}
    for k, i in S.items():
        D = fl @ np.einsum('nij,kj->nik', R[:, i], R0[i]) @ fl.T; b = k.split('_')[-1]; A = np.eye(3)
        if b in CHILD and k[:4] + CHILD[b] in S:
            dd = p0[S[k[:4] + CHILD[b]]] - p0[i]; md = Bp[ix[k[:4] + CHILD[b]]] - Bp[ix[k]]
            if b == 'Foot': dd, md = dd * [1, 1, 0], md * [1, 1, 0]
            A = minrot(md, dd)
        elif b == 'Toe0': A = AL[k[:4] + 'Foot']
        elif b == 'Hand': A = AL[k[:4] + 'Forearm']
        AL[k] = A; out[k] = D @ A @ BR[ix[k]]
    leg = lambda q, a: np.linalg.norm(q[a('Thigh')] - q[a('Calf')]) + np.linalg.norm(q[a('Calf')] - q[a('Foot')]); K = leg(Bp, lambda x: ix['B_L_' + x]) / leg(p0, lambda x: S['B_L_' + x]); h = S['B_Pelvis']; return {'R': out, 'root': (p[:, h] - p0[h]) * K + Bp[0], 't': d['t'], 'K': K}
def sample(c, tq):
    t = c['t']; tq = np.clip(tq, 0, t[-1]); R = np.zeros((len(tq), NJ, 3, 3))
    for i, k in enumerate(NM): R[:, i] = Slerp(t, Ro.from_matrix(c['R'][k]))(tq).as_matrix() if k in c['R'] else (R[:, par[i]] @ BR[par[i]].T @ BR[i] if par[i] >= 0 else BR[i])
    return R, np.stack([np.interp(tq, t, c['root'][:, a]) for a in range(3)], 1)
def fk(R, root):
    p = np.zeros((len(R), NJ, 3)); p[:, 0] = root
    for i in range(1, NJ): p[:, i] = p[:, par[i]] + np.einsum('nab,b->na', R[:, par[i]], loc[i])
    return p
def follow(R, i):                                          # children of joint i keep their local rotation after R[:, i] was changed: call with the old one
    raise NotImplementedError
def skin(R, p, mask=None, s=None):
    v, w = (V, W) if mask is None else (V[mask], W[mask]); A = np.einsum('njab,jcb->njac', R, BR); q = np.einsum('vj,njab,vb->nva', w, A, v, optimize=True) + np.einsum('vj,nja->nva', w, p - np.einsum('njab,jb->nja', A, Bp))
    if s is not None: a = w[:, AR] == 1; q[:, a] = p[:, AR][:, None] + s[:, None, None] * np.einsum('nab,vb->nva', A[:, AR], v[a] - Bp[AR])
    return q
def reach(R, p, s, tgt, pole):
    """Two-bone arm or leg to the target of its end joint; pole: direction of the elbow or knee (n,3). Writes the two rotations, returns the reach error (m)."""
    a, b, c = ((ix[f'B_{s}_UpperArm'], ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']) if s in 'LR' else (ix[f'B_{s[0]}_Thigh'], ix[f'B_{s[0]}_Calf'], ix[f'B_{s[0]}_Foot'])); l1, l2 = np.linalg.norm(loc[b]), np.linalg.norm(loc[c]); d = tgt - p[:, a]; L = np.linalg.norm(d, axis=1); e = np.maximum(L - (l1 + l2) * .9995, 0); D = np.minimum(L, (l1 + l2) * .9995); u = d / L[:, None]; n = pole - (pole * u).sum(1)[:, None] * u; n = unit(n); x = (l1 ** 2 - l2 ** 2 + D ** 2) / (2 * D); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0)); el = p[:, a] + u * x[:, None] + n * h[:, None]; hinge = unit(np.cross(u, n)) * (1 if s in 'LR' else 1)
    for i, d1 in ((a, unit(el - p[:, a])), (b, unit(p[:, a] + u * D[:, None] - el))): x_ = -d1; y = hinge * (-1 if s in 'LR' else -1); R[:, i] = np.stack([x_, y, np.cross(x_, y)], 2)
    p[:, b] = el; p[:, c] = p[:, a] + u * D[:, None]; return e
def hold(R, p, Rb=None, pb=None):                          # bow in the left hand; without Rb it follows the hand
    if Rb is None: Rb = R[:, HL] @ HOLD
    if pb is None: pb = p[:, HL] - R[:, HL, :, 0] * GRIP
    return Rb, pb
def string(R, p, Rb, pb, nock, arrow=None):
    """Bow joints for every frame. nock: (n,3) in the bow's frame, nan = at rest. arrow: (R, p, scale) or None = in its clip."""
    s = np.full(len(R), CLIP); prev = np.full(len(R), np.nan)
    for f in range(len(R)):
        r, q, _ = BW.pose(None if np.isnan(nock[f, 0]) else nock[f], Rb[f], pb[f]); R[f, NB:], p[f, NB:] = r, q
    if arrow is not None:
        on = arrow[2] >= 0; R[on, AR], p[on, AR] = arrow[0][on], arrow[1][on]; s[on] = arrow[2][on]
    return s
def floor(R, p, each=False):
    z = skin(R, p, BODY)[..., 2].min(1); d = z if each else np.full(len(z), z.min()); p[..., 2] -= d[:, None]; return z
