"""Retarget by movement relative to the stand. Ours(t) = donor(t) * donor(stand)^-1 * ours(stand) for the trunk, so his own accepted stand is kept and every clip
starts and ends in it; arms blend to the donor's true directions in the middle of an action; feet by two-bone IK (bird legs map onto flat-footed ones)."""
import math
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
T3 = lambda M: np.swapaxes(M, -1, -2)
OLD = dict(pelvis='Hips', s1='Spine02', s2='Spine01', s3='Spine', neck='neck', head='Head', **{f'{a}{k}': f'{n}{v}' for a, n in (('L', 'Left'), ('R', 'Right')) for k, v in dict(cl='Shoulder', ua='Arm', fa='ForeArm', ha='Hand', th='UpLeg', ca='Leg', fo='Foot', to='ToeBase').items()})
def biped(pre='Bip01 ', pelvis='Pelvis', s=('Spine1', 'Spine2', 'Spine3'), neck='Neck', head='Head'):
    return dict(pelvis=pre + pelvis, s1=pre + s[0], s2=pre + s[1], s3=pre + s[2], neck=neck if neck[0] == 'X' else pre + neck, head=head if head[0] == 'X' else pre + head, **{f'{a}{k}': f'{pre}{a} {v}' for a in 'LR' for k, v in dict(cl='Clavicle', ua='UpperArm', fa='Forearm', ha='Hand', th='Thigh', ca='Calf', fo='Foot').items()})
DON = {'LIZARDWARRIOR': (biped(pelvis='Spine', neck='XneckA', head='Xheadpiv'), 'stand'), 'LIZARDORC': (biped(pelvis='Spine'), 'stand'), 'TROGLODYTE': (biped('Bip02 ', 'Spine'), 'stand'), 'GOBLIN': (biped(s=('Spine', 'Spine1', 'Spine2')), 'Stand'),
       'WIGHT': (biped(pelvis='Spine'), 'stand'), 'TROLL': (biped(s=('Spine', 'Spine1', 'Spine2')), 'stand'), 'PRIEST': (biped(s=('Spine', 'Spine1', 'Spine2')), 'stand'), 'old': (OLD, 'Standing')}
CHILD = {'ua': 'fa', 'fa': 'ha', 'th': 'ca', 'ca': 'fo'}
class Target:
    """names, parent, bind R/p, role map, stand pose (R, p per joint)."""
    def __init__(s, names, parent, BR, Bp, roles, SR, Sp):
        s.n = [str(x) for x in names]; s.ix = {n: i for i, n in enumerate(s.n)}; s.par = parent; s.BR, s.Bp, s.SR, s.Sp = BR, Bp, SR, Sp; s.r = {k: s.ix[v] for k, v in roles.items() if v in s.ix}
        s.loc = np.array([SR[parent[i]].T @ (Sp[i] - Sp[parent[i]]) if parent[i] >= 0 else Sp[i] for i in range(len(s.n))]); s.lr = np.array([SR[parent[i]].T @ SR[i] if parent[i] >= 0 else SR[i] for i in range(len(s.n))])
        s.order = []; todo = [i for i in range(len(s.n)) if parent[i] < 0]
        while todo: i = todo.pop(0); s.order.append(i); todo += [c for c in range(len(s.n)) if parent[c] == i]
def slerp(A, B, w):
    a = Ro.from_matrix(A); return (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(B)).as_rotvec() * np.broadcast_to(w, len(A))[:, None])).as_matrix()
def between(a, b):
    """Shortest rotation taking unit vectors a to b."""
    a, b = np.atleast_2d(unit(a)), np.atleast_2d(unit(b)); v = np.cross(a, b); c = (a * b).sum(1); s = np.linalg.norm(v, axis=1); ang = np.arctan2(s, c); return Ro.from_rotvec(v / np.maximum(s, 1e-9)[:, None] * ang[:, None]).as_matrix()
def retarget(T, d, donor, clip, warp=None, arms=1.0, ein=.15, eout=.2, planted=False, gain={}, dur=None, close=0, loop=False, stand_t=0, mirror=False, out=True):
    """-> R (n,J,3,3), p (n,J,3), t. warp: [(new time, donor time)]; arms: share of the donor's true arm directions in mid-clip; gain: role -> factor on the movement."""
    m, st = DON[donor]; dn = {str(x): i for i, x in enumerate(d['names'])}; R0, p0, t0 = d[clip + '|R'], d[clip + '|p'], d[clip + '|t']
    if close: R0 = np.concatenate([R0, R0[:1]]); p0 = np.concatenate([p0, p0[:1]]); t0 = np.r_[t0, t0[-1] + close]
    L = dur or (warp[-1][0] if warp else t0[-1]); n = round(L * 30) + 1; t = np.linspace(0, L, n); src = np.interp(t, *zip(*warp)) if warp else t * t0[-1] / L
    if warp: src = gaussian_filter1d(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    src = np.clip(src, 0, t0[-1]); role = {k: dn[v] for k, v in m.items() if v in dn}; DS = d[st + '|R'][stand_t]; dsp = d[st + '|p'][stand_t]
    DR = {k: Slerp(t0, Ro.from_matrix(R0[:, j]))(src).as_matrix() for k, j in role.items()}; Dp = {k: np.stack([np.interp(src, t0, p0[:, j, c]) for c in range(3)], 1) for k, j in role.items()}
    S0 = {k: DS[j] for k, j in role.items()}; P0 = {k: dsp[j] for k, j in role.items()}
    if mirror:
        X = np.diag([-1., 1, 1]); sw = lambda k: {'L': 'R', 'R': 'L'}.get(k[0], k[0]) + k[1:] if k[0] in 'LR' else k
        DR = {sw(k): X @ v @ X for k, v in DR.items()}; Dp = {sw(k): v @ X for k, v in Dp.items()}; S0 = {sw(k): X @ v @ X for k, v in S0.items()}; P0 = {sw(k): v @ X for k, v in P0.items()}
    hip = lambda q: (q['Lth'] + q['Rth']) / 2; T_hip = (T.Sp[T.r['Lth']] + T.Sp[T.r['Rth']]) / 2; K = (T_hip[2] - T.Sp[T.r['Lfo']][2]) / (hip(P0)[2] - (P0['Lfo'][2] + P0['Rfo'][2]) / 2)
    J = len(T.n); R = np.zeros((n, J, 3, 3)); p = np.zeros((n, J, 3)); w = ss(0, ein, t) * ((1 - ss(L - eout, L, t)) if out else 1) if not loop else np.ones(n); Q = {}
    for k in role:
        q = DR[k] @ S0[k].T
        if k in gain: q = Ro.from_rotvec(Ro.from_matrix(q).as_rotvec() * gain[k]).as_matrix()
        Q[k] = q if loop else slerp(np.repeat(np.eye(3)[None], n, 0), q, np.maximum(w, ss(0, .04, t) * (1 - ss(L - .06, L, t)) if out else ss(0, .04, t)))
    dh = (hip(Dp) - hip(P0)) * K * gain.get('root', 1); dh = dh * (1 if loop else w[:, None]); root_i = T.r['pelvis']
    for i in T.order:
        k = next((a for a, b in T.r.items() if b == i), None); pa = T.par[i]
        p[:, i] = T.Sp[i] + dh if pa < 0 or i == root_i else p[:, pa] + np.einsum('nij,j->ni', R[:, pa], T.loc[i]); R[:, i] = np.einsum('nij,jk->nik', R[:, pa], T.lr[i]) if pa >= 0 else T.SR[i]
        if k in Q and k[1:] not in ('th', 'ca', 'fo', 'to'):
            R[:, i] = Q[k] @ T.SR[i]
            if k[1:] in ('ua', 'fa') and arms:                # turn towards the donor's real bone direction
                c = k[0] + CHILD[k[1:]]; have = np.einsum('nij,j->ni', R[:, i], T.loc[T.r[c]]); want = Dp[c] - Dp[k]; q = between(have, want); R[:, i] = slerp(np.repeat(np.eye(3)[None], n, 0), q, arms * w) @ R[:, i]
            if k[1:] == 'ha': R[:, i] = R[:, T.r[k[0] + 'fa']] @ (T.SR[T.r[k[0] + 'fa']].T @ T.SR[i])      # the donor's wrist is never copied
    for s in 'LR':
        th, ca, fo = (T.r[s + x] for x in ('th', 'ca', 'fo')); tgt = T.Sp[fo] + (0 if planted else 1) * (Dp[s + 'fo'] - P0[s + 'fo']) * K * gain.get('foot', 1) * (1 if loop else w[:, None]); a, b = np.linalg.norm(T.Sp[ca] - T.Sp[th]), np.linalg.norm(T.Sp[fo] - T.Sp[ca])
        hp = p[:, th]; v = tgt - hp; l = np.linalg.norm(v, axis=1); lm = np.minimum(l, (a + b) * .9985); v = v / l[:, None]; ax = unit(T.Sp[fo] - T.Sp[th]); po = T.Sp[ca] - T.Sp[th]; po = unit(po - ax * (po @ ax))
        turn = between(np.repeat(ax[None], n, 0), v); pole = np.einsum('nij,j->ni', turn, po); 
        if not planted: pd = unit(np.einsum('nij,j->ni', Q[s + 'th'], po)); pole = unit(.5 * pole + .5 * pd)
        if donor == 'oldb': kv = Dp[s + 'ca'] - Dp[s + 'th']; ln = unit(Dp[s + 'fo'] - Dp[s + 'th']); kv = kv - ln * (kv * ln).sum(1)[:, None]; kl = np.linalg.norm(kv, axis=1)[:, None]; fb = unit(np.einsum('nij,j->ni', Q[s + 'th'], po)); k_ = ss(.01, .05, kl); pole = unit(gaussian_filter1d(unit(kv) * k_ + fb * (1 - k_), 1.3, axis=0, mode='wrap' if loop else 'nearest'))      # the knee of the source; near a straight leg the thigh decides
        pole = unit(pole - v * (pole * v).sum(1)[:, None]); x = (a * a - b * b + lm * lm) / (2 * lm); h = np.sqrt(np.maximum(a * a - x * x, 0)); kn = hp + v * x[:, None] + pole * h[:, None]; an = hp + v * lm[:, None]
        for i, d0, d1 in ((th, T.Sp[ca] - T.Sp[th], kn - hp), (ca, T.Sp[fo] - T.Sp[ca], an - kn)):
            po2 = unit(np.cross(T.Sp[ca] - T.Sp[th], T.Sp[fo] - T.Sp[ca])); z1 = unit(np.cross(kn - hp, an - kn)); A = np.stack([unit(d0), po2, np.cross(unit(d0), po2)], -1); y = unit(d1); z1 = unit(z1 - y * (z1 * y).sum(1)[:, None]); B = np.stack([y, z1, np.cross(y, z1)], -1); R[:, i] = B @ A.T @ T.SR[i]
        p[:, ca], p[:, fo] = kn, an; R[:, fo] = (np.eye(3) if planted else Q[s + 'fo']) @ T.SR[fo]
    fix(T, R, p); return R, p, t
def fix(T, R, p):
    """Joints without a role follow their parent rigidly; positions from the chain."""
    ro = set(T.r.values())
    for i in T.order:
        pa = T.par[i]
        if pa < 0: continue
        if i not in ro: R[:, i] = np.einsum('nij,jk->nik', R[:, pa], T.lr[i])
        p[:, i] = p[:, pa] + np.einsum('nij,j->ni', R[:, pa], T.loc[i])
    return R, p
def skin(V, W, BR, Bp, R, p):
    A = R @ T3(BR)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); return np.einsum('vj,njab,vb->nva', W, A, V, optimize=True) + np.einsum('vj,nja->nva', W, t, optimize=True)
