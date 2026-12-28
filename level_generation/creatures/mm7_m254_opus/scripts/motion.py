"""Shared by clips.py and the gates: the rig, donor retargeting by rest-pose differences (any 3ds Biped or Mixamo donor), two-bone IK, fingers, roll joints, skinning."""
import math, os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P / 'work/rig.npz')); MM = np.diag([-1., 1, 1])
sw = lambda n: n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_')
NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
V, W, FC = g['v'], g['w'], g['f']; PARTS = [str(x) for x in g['parts']]; part = g['part']; loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
isp = lambda *k: np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith(k)])
SOLE = isp('Foot') & (V[:, 2] < .10); X, Y, Z = np.eye(3)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: np.asarray(x, float) / np.linalg.norm(x, axis=-1, keepdims=True)
rv = lambda v: Ro.from_rotvec(v).as_matrix()
def minrot(a, b):
    a, b = unit(a), unit(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-9 else rv(c / s * math.atan2(s, a @ b))
def slerpR(A, B, w):                                       # A, B (n,3,3), w (n)
    a = Ro.from_matrix(A); return (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(B)).as_rotvec() * np.asarray(w)[:, None])).as_matrix()
def keys(t, ks, sig=0):                                    # monotone cubic through (time, value...) keys
    from scipy.interpolate import PchipInterpolator
    q = PchipInterpolator([k[0] for k in ks], np.array([np.atleast_1d(k[1]) for k in ks], float))(np.clip(t, ks[0][0], ks[-1][0])); q = gaussian_filter1d(q, sig, axis=0, mode='nearest') if sig else q; return q if q.shape[1] > 1 else q[:, 0]
# --- donors
def dmap(names):
    n0 = ' '.join(names); o = {}
    if 'mixamorig' in n0:
        m = {'B_Pelvis': 'Hips', 'B_Spine': 'Spine', 'B_Spine2': 'Spine2', 'B_Neck': 'Neck', 'B_Head': 'Head'}
        for s, l in (('L', 'Left'), ('R', 'Right')): m |= {f'B_{s}_Clavicle': l + 'Shoulder', f'B_{s}_UpperArm': l + 'Arm', f'B_{s}_Forearm': l + 'ForeArm', f'B_{s}_Hand': l + 'Hand', f'B_{s}_Thigh': l + 'UpLeg', f'B_{s}_Calf': l + 'Leg', f'B_{s}_Foot': l + 'Foot', f'B_{s}_Toe0': l + 'ToeBase'}
        return {k: 'mixamorig:' + v for k, v in m.items()}
    pre = 'FHP ' if 'FHP ' in n0 else 'Bip01 ' if 'Bip01 ' in n0 else 'B_'; sp = [n for n in names if n.startswith(pre + 'Spine')]; o = {'B_Pelvis': pre + 'Pelvis' if pre + 'Pelvis' in names else sp[0], 'B_Spine': sp[min(1, len(sp) - 1)] if len(sp) > 3 else sp[0], 'B_Spine2': sp[-1], 'B_Neck': pre + 'Neck', 'B_Head': pre + 'Head'}; sep = ' ' if pre != 'B_' else '_'
    for s in 'LR':
        for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Thigh', 'Calf', 'Foot', 'Toe0'):
            n = pre + s + sep + x
            if n in names: o[f'B_{s}_{x}'] = n
    return {k: v for k, v in o.items() if v in names}
CHILD = {'UpperArm': 'Forearm', 'Forearm': 'Hand', 'Thigh': 'Calf', 'Calf': 'Foot', 'Foot': 'Toe0'}
def load(name, mir=False):
    """mir: the finished figure moves as the donor does; else as his mirror image."""
    d = np.load(P / f'work/donors/{name}.npz'); names = [str(x) for x in d['names']]; M = dmap(names); M = {sw(k): v for k, v in M.items()} if mir else M; fl = np.diag([-1, -1, 1.]) if name.startswith('h_') else np.eye(3); R, p, R0, p0 = d['R'], d['p'] @ fl.T, d['R0'], d['p0'] @ fl.T; S = {k: names.index(v) for k, v in M.items()}; out = {}; fl = MM @ fl if mir else fl; p, p0 = (p * [-1, 1, 1], p0 * [-1, 1, 1]) if mir else (p, p0)
    for k, i in S.items():
        D = fl @ np.einsum('nij,kj->nik', R[:, i], R0[i]) @ fl.T; b = k.split('_')[-1]; A = np.eye(3)
        if b in CHILD and k[:4] + CHILD[b] in S:
            dd = p0[S[k[:4] + CHILD[b]]] - p0[i]; md = Bp[ix[k[:4] + CHILD[b]]] - Bp[ix[k]]
            if b == 'Foot': dd, md = dd * [1, 1, 0], md * [1, 1, 0]
            A = minrot(md, dd)
        elif b == 'Toe0': A = AL[k[:4] + 'Foot']
        elif b == 'Hand': A = AL[k[:4] + 'Forearm']
        if b == 'UpperArm' or b == 'Forearm' or b == 'Foot': AL[k] = A
        out[k] = D @ A @ BR[ix[k]]
    leg = lambda q, a: np.linalg.norm(q[a('Thigh')] - q[a('Calf')]) + np.linalg.norm(q[a('Calf')] - q[a('Foot')]); K = leg(Bp, lambda x: ix['B_L_' + x]) / leg(p0, lambda x: S['B_L_' + x]) if 'B_L_Thigh' in S else Bp[ix['B_Pelvis'], 2] / p0[S['B_Pelvis'], 2]
    h = S['B_Pelvis']; root = (p[:, h] - p0[h]) * K + Bp[0]; return {'R': out, 'root': root, 't': d['t'], 'K': K, 'raw': (R, p, R0, p0, names, S)}
AL = {}
def sample(c, tq):
    """Donor clip at source times tq: full joint array (missing joints follow their parents) and root."""
    t = c['t']; tq = np.clip(tq, 0, t[-1]); n = len(tq); R = np.zeros((n, NJ, 3, 3))
    for i, k in enumerate(NM):
        R[:, i] = Slerp(t, Ro.from_matrix(c['R'][k]))(tq).as_matrix() if k in c['R'] else (R[:, par[i]] @ BR[par[i]].T @ BR[i] if par[i] >= 0 else BR[i])
    a, b, h = ix['B_Spine1'], ix['B_Spine'], ix['B_Spine2']; q = slerpR(R[:, b] @ BR[b].T, R[:, h] @ BR[h].T, np.full(n, .5)); R[:, a] = q @ BR[a]
    if 'B_Neck' not in c['R']: a, b, h = ix['B_Neck'], ix['B_Spine2'], ix['B_Head']; q = R[:, b] @ BR[b].T; k = slerpR(q, R[:, h] @ BR[h].T, np.full(n, .5)); R[:, a] = k @ BR[a]      # a donor without a neck: half way between chest and head
    return R, np.stack([np.interp(tq, t, c['root'][:, a]) for a in range(3)], 1)
KIDS = {}
for i in range(NJ):
    q = par[i]
    while q >= 0: KIDS.setdefault(q, []).append(i); q = par[q]
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def follow(R, n):                                          # everything below joint n rides on it rigidly
    for i in KIDS.get(ix[n], []): R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
def turn(R, n, Q, kids=True):                              # world rotation Q (n,3,3) on joint n and all below
    for i in [ix[n]] + (KIDS.get(ix[n], []) if kids else []): R[:, i] = Q @ R[:, i]
def skin(R, p, sel=slice(None), scale=None):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def two(R, p, s, kind, target, pole):
    """Two-bone IK for an arm or a leg: end joint to target (n,3), elbow or knee towards pole (n,3, a direction)."""
    a, b, c = (ix[f'B_{s}_{x}'] for x in (('UpperArm', 'Forearm', 'Hand') if kind == 'arm' else ('Thigh', 'Calf', 'Foot'))); l1, l2 = np.linalg.norm(loc[b]), np.linalg.norm(loc[c]); o = p[:, a]; w = target - o; d = np.linalg.norm(w, axis=1); D = np.minimum(d, (l1 + l2) * .998); w = w / d[:, None]; e = pole - (pole * w).sum(1)[:, None] * w; e = unit(e); ca = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1); sa = np.sqrt(1 - ca ** 2); u = w * ca[:, None] + e * sa[:, None]; k = o + u * l1; f = unit(o + w * D[:, None] - k); h = unit(np.cross(w, e))
    for i, dr in ((a, u), (b, f)): x = -dr; y = h if kind == 'arm' else h; y = unit(y - (y * x).sum(1)[:, None] * x); R[:, i] = np.stack([x, y, np.cross(x, y)], -1)
    return d - (l1 + l2)
def twistang(q, axis=0): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def rolls(R):
    """The roll of the hand turns the bracer with it: hand and bracer are one stiff piece about the forearm's axis."""
    for s in 'LR':
        f, h = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand')); Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twistang(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ Ro.from_rotvec(np.outer(.92 * a, X)).as_matrix()
fr = lambda R, j: R[:, j] @ BR[j].T
def smooth_t(x, sig, loop, up=0):
    """x (n,...): optional widening of peaks, then a low pass; a loop's last frame equals its first."""
    from scipy.ndimage import maximum_filter1d
    y = x[:-1] if loop else x; m = 'wrap' if loop else 'nearest'
    if up: y = maximum_filter1d(y, up, axis=0, mode=m)
    y = gaussian_filter1d(y, sig, axis=0, mode=m); return np.concatenate([y, y[:1]]) if loop else y
def halves(R):
    """The balls in elbow and knee stand half way between their two bones; the hem of the brief follows the thigh by 45 %."""
    n = len(R)
    for s in 'LR':
        for x, a, b, k in (('Elbow', 'UpperArm', 'Forearm', .5), ('Knee', 'Thigh', 'Calf', .5)): i = ix[f'B_{s}_{x}']; R[:, i] = slerpR(fr(R, ix[f'B_{s}_{a}']), fr(R, ix[f'B_{s}_{b}']), np.full(n, k)) @ BR[i]
        i = ix[f'B_{s}_Hem']; R[:, i] = slerpR(fr(R, 0), fr(R, ix[f'B_{s}_Thigh']), np.full(n, .45)) @ BR[i]
        # the collar over the shoulder tips up with the raised arm; it starts late and stays under 38 degrees
        c = ix['B_Spine2']; u = -np.einsum('nji,nj->ni', fr(R, c), R[:, ix[f'B_{s}_UpperArm']][:, :, 0]); k = 1 if s == 'L' else -1; el = np.degrees(np.arcsin(np.clip(u[:, 2], -1, 1))); lat = np.maximum(ss(-.05, .45, u[:, 0] * k), ss(35, 70, el)); a = (42 * ss(-35, 50, el) + 10 * ss(45, 90, el)) * (.12 + .88 * lat) + 3 * ss(.25, .75, -u[:, 1]) * ss(-75, -25, el) * (1 - ss(20, 55, el)); i = ix[f'B_{s}_Flap']; cl = slerpR(fr(R, c), fr(R, ix[f'B_{s}_Clavicle']), np.full(n, .5)); R[:, i] = cl @ rv(np.outer(np.radians(-a) * k, Y)) @ BR[i]
THUMB = {}                                                 # swing of every finger's base (5,3) when the fist holds the sword, from grip.json
def fingers(R, s, curl, base=None, hold=1.0):
    """curl: (n,5,3) degrees closing each joint, on top of the relaxed rest. base (5,3): rotation vector at the base of each finger; hold (n): how much of it."""
    base = np.asarray(THUMB.get(s, np.zeros((5, 3))) if base is None else base); base = np.broadcast_to(base, (len(R), 5, 3)) * np.broadcast_to(hold, len(R))[:, None, None]; sw = [Ro.from_rotvec(base[:, f]).as_matrix() for f in range(5)]
    curl = np.broadcast_to(np.radians(curl), (len(R), 5, 3))
    for f in range(5):
        for i in range(3): k = ix[f'B_{s}_Finger{f}{i if i else ""}']; R[:, k] = R[:, par[k]] @ BR[par[k]].T @ (sw[f] if i == 0 else np.eye(3)) @ BR[k] @ Ro.from_rotvec(np.outer(curl[:, f, i], Y)).as_matrix()
def bend(R, s): return np.degrees(np.arccos(np.clip((R[:, ix[f'B_{s}_Forearm']][:, :, 0] * R[:, ix[f'B_{s}_Hand']][:, :, 0]).sum(1), -1, 1)))
def steady(w, pole, sig=1.8):
    """The elbow direction without flips: its angle round the shoulder-to-hand line, measured in a frame carried along that line, unwrapped and low-passed."""
    w = unit(w); n = len(w); u = np.zeros_like(w); e = pole - (pole * w).sum(1)[:, None] * w; u[0] = unit(e[0]); 
    for f in range(1, n): q = minrot(w[f - 1], w[f]) @ u[f - 1]; u[f] = unit(q - (q @ w[f]) * w[f])
    v = np.cross(w, u); a = np.unwrap(np.arctan2((e * v).sum(1), (e * u).sum(1))); a = gaussian_filter1d(a, sig, mode='nearest'); return u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
