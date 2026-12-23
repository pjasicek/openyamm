"""Step 2d: the dark elf woman's clips from LoMM and MM9 donors: the donor's world rotations on our joints, the dagger hand solved from
forearm and blade direction, feet planted by leg IK in every clip that stands, skirts, hair and scabbard simulated. Reads work/rig.npz
and donor_*.npz, writes work/clips.npz (30 fps, world matrices per joint) and prints the measurements. Run with claude_shared/gltf_venv."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); T = json.loads((P / 'scripts/tune.json').read_text())['clips']; ONLY = [x for x in sys.argv[1:] if '=' not in x]
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = np.array([PARTS[i] for i in g['part']]); NJ = len(NM); X_, Y_, Z_ = np.eye(3)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
gf = lambda x, s, loop=False: gaussian_filter1d(x[:-1], s, axis=0, mode='wrap')[np.r_[0:len(x) - 1, 0]] if loop else gaussian_filter1d(x, s, axis=0, mode='nearest')
def bump(t, a, b, c, d): return ss(a, b, t) * (1 - ss(c, d, t))
# ------------------------------------------------------------------ donors
ROLE = {'Pelvis': ('Pelvis', 'Spine'), 'Spine1': ('Spine1', 'Spine'), 'Spine2': ('Spine3', 'Spine2', 'Spine1'), 'Neck': ('Neck',), 'Head': ('Head',)}
class Donor:
    def __init__(s, rig):
        d = s.d = np.load(P / f'work/donor_{rig}.npz'); n = [str(x).replace('FHP ', '').replace('Bip01 ', '') for x in d['names']]; s.f = lambda r: next((n.index(x) for x in ROLE.get(r, (r,)) if x in n), None); s.th = s.f('L Thigh') is not None
        clips = sorted({k.split('|')[0] for k in d.files if '|p' in k}); pe = s.f('Pelvis'); s.pe = pe; s.hip = {}
        for sd in 'LR':                                     # rigs without thigh joints: the hip is the centre of the sphere the knee runs on, seen from the pelvis
            if s.th: s.hip[sd] = None; continue
            q = np.concatenate([np.einsum('nji,nj->ni', d[c + '|R'][:, pe], d[c + '|p'][:, s.f(sd + ' Calf')] - d[c + '|p'][:, pe]) for c in clips]); A = np.c_[2 * q, np.ones(len(q))]; h = np.linalg.lstsq(A, (q * q).sum(1), rcond=None)[0]; s.hip[sd] = h[:3]; print(rig, sd, 'hip', h[:3].round(3), 'thigh', round(math.sqrt(h[3] + h[:3] @ h[:3]), 3))
    def get(s, name, warp=None, dur=None, close=0):
        """Rotations by our joints and pelvis path at 30 fps. warp: [(new time, donor time)]; close: seconds from the last key to the first (loops)."""
        d = s.d; R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']; n0 = len(t); Q = np.repeat(np.eye(3)[None, None], n0, 0).repeat(NJ, 1); hp = {}
        for i, r in enumerate(g['donor']):
            k = s.f(str(r)) if str(r) else None
            if k is not None: Q[:, i] = R[:, k]
        for sd in 'LR':
            c = s.f(sd + ' Calf'); h = p[:, s.f(sd + ' Thigh')] if s.th else p[:, s.pe] + np.einsum('nij,j->ni', R[:, s.pe], s.hip[sd]); hp[sd] = (h, p[:, c], p[:, s.f(sd + ' Foot')])
            if not s.th: x = unit(h - p[:, c]); y = R[:, c][:, :, 1]; y = unit(y - x * (x * y).sum(1)[:, None]); Q[:, ix[f'B_{sd}_Thigh']] = np.stack([x, y, np.cross(x, y)], -1)
        root = (hp['L'][0] + hp['R'][0]) / 2; ank = np.stack([hp['L'][2], hp['R'][2]], 1); L = np.mean([np.linalg.norm(hp[x][0][0] - hp[x][1][0]) + np.linalg.norm(hp[x][1][0] - hp[x][2][0]) for x in 'LR'])
        if close: Q = np.concatenate([Q, Q[:1]]); root = np.concatenate([root, root[:1]]); ank = np.concatenate([ank, ank[:1]]); t = np.r_[t, t[-1] + close]
        D = dur or (warp[-1][0] if warp else t[-1]); n = round(D * 30) + 1; tn = np.linspace(0, D, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / D
        if warp: src = gaussian_filter1d(src, 1.2, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
        src = np.clip(src, 0, t[-1]); q = np.stack([Slerp(t, Ro.from_matrix(Q[:, j]))(src).as_matrix() for j in range(NJ)], 1); it = lambda x: np.stack([np.interp(src, t, x[:, c]) for c in range(3)], 1); K = LEG / L; return q, it(root) * K, np.stack([it(ank[:, k]) for k in (0, 1)], 1) * K, tn
leg = lambda s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']]); LEG = leg('L')
PR, PF, BA = Donor('PRINCESS'), Donor('PEASANTFEMALE'), Donor('BANDIT')
# ------------------------------------------------------------------ our rig
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); HIPL = (Bp[ix['B_L_Thigh']] + Bp[ix['B_R_Thigh']]) / 2 - Bp[0]
SOLE = np.isin(part, ('Shoe.L', 'Sole.L', 'Heel.L', 'Shoe.R', 'Sole.R', 'Heel.R')); SKIRT = np.char.startswith(part, 'Overskirt') | np.char.startswith(part, 'Underskirt'); FLESH = ~SKIRT & ~np.char.startswith(part, 'Hair') & ~np.char.startswith(part, 'Scab')
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def rx(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (1, 0, 0))).as_matrix()
def twist(q, axis=0): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def follow(R, i): R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
def mix(A, B, w): a, b = Ro.from_matrix(A), Ro.from_matrix(B); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.broadcast_to(w, len(A))[:, None])).as_matrix()
UP_SET = ['B_Spine', 'B_Spine1', 'B_Neck', 'B_Head'] + [f'B_{s}_{x}' for s in 'LR' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')]
def turn(R, names, vec):
    """World rotation vector(s) applied to joints."""
    q = Ro.from_rotvec(np.broadcast_to(vec, (len(R), 3))).as_matrix()
    for n in names: R[:, ix[n]] = q @ R[:, ix[n]]
    return R
def arm(R, s, ua, fa, w=1.0):
    """Upper arm and forearm towards given directions, share w."""
    for b, d in (('UpperArm', ua), ('Forearm', fa)):
        x = -unit(np.broadcast_to(np.asarray(d, float), (len(R), 3))); y = unit(X_ - x * x[:, :1]); i = ix[f'B_{s}_{b}']; R[:, i] = mix(R[:, i], np.stack([x, y, np.cross(x, y)], -1), w)
    return R
CARRY = unit(np.array(T['carry'])); UAR, FAR = np.array(T['ua']), np.array(T['fa']); ROLL = {}
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.62, hi=.30):
    """The dagger hand from the forearm and the wanted blade direction b: the wrist only tips the blade towards the fingers (38 degrees) or back (17); the forearm rolls."""
    f, h = ix['B_R_Forearm'], ix['B_R_Hand']; e = R[:, f][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = np.arcsin(soft(s, lo, hi))[:, None]; y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); return R
def wield_to(R, b0, b1, w):
    """The dagger hand without any flip: the blade is carried along with the forearm and rolls to b1 by the share w(t)."""
    e = R[:, ix['B_R_Forearm']][:, :, 0]; b = np.repeat(np.asarray(b0, float)[None], len(R), 0)
    for f in range(1, len(R)):
        ax = np.cross(e[f - 1], e[f]); si = np.linalg.norm(ax); b[f] = Ro.from_rotvec(ax / max(si, 1e-9) * math.atan2(si, e[f - 1] @ e[f])).apply(b[f - 1])
    pa = lambda v, x: unit(v - x * (v @ x)); a, c = pa(b[-1], e[-1]), pa(unit(np.asarray(b1, float)), e[-1]); th0 = math.atan2(np.cross(a, c) @ e[-1], a @ c); s0_, s1_ = b[-1] @ e[-1], unit(np.asarray(b1, float)) @ e[-1]; ex = math.asin(np.clip(s1_, -1, 1)) - math.asin(np.clip(s0_, -1, 1)); best = None
    for th in (th0, th0 - 2 * math.pi, th0 + 2 * math.pi):  # the way round that twists the wrist least
        c = Ro.from_rotvec(e * (th * w)[:, None]).apply(b); q = wield(R.copy(), Ro.from_rotvec(np.cross(unit(np.stack([pa(c[f], e[f]) for f in range(len(R))])), e) * (ex * w)[:, None]).apply(c)); F_, H_ = ix['B_R_Forearm'], ix['B_R_Hand']; tw = np.abs(np.unwrap(twist(np.einsum('nji,njk,nkl->nil', q[:, F_], q[:, H_] @ BR[H_].T @ (q[:, F_] @ BR[F_].T).transpose(0, 2, 1), q[:, F_])))).max(); print('death roll', round(math.degrees(th)), 'twist', round(math.degrees(tw)))
        if best is None or tw < best[0]: best = (tw, q)
    return best[1]
def carry(R, name):
    """The joint keeps its first roll: its frame is taken along with the bone and never spins (the donor's forearm flips when she falls)."""
    i = ix[name]
    for f in range(1, len(R)): x0, x1 = R[f - 1, i][:, 0], R[f, i][:, 0]; ax = np.cross(x0, x1); si = np.linalg.norm(ax); R[f, i] = Ro.from_rotvec(ax / max(si, 1e-9) * math.atan2(si, x0 @ x1)).as_matrix() @ R[f - 1, i]
    return R
def rest_down(R, root, ly):
    """Lying: the back comes down onto the floor (root is moved in place), the legs turn up at the hip as far as their shoes need."""
    F = finish(R.copy()); p = fk(F, root); z = skin(F, p, np.isin(part, ('Bodice', 'Skin', 'Belt', 'Sleeve.L', 'Sleeve.R')))[..., 2].min(1); root[:, 2] -= gaussian_filter1d(np.maximum(z - .004, 0), 1.0, mode='nearest') * ly
    for s_ in 'LR':
        F = finish(R.copy()); p = fk(F, root); z = skin(F, p, np.isin(part, [x + s_ for x in ('Shoe.', 'Sole.', 'Heel.', 'Leg.')]))[..., 2].min(1); d = p[:, ix[f'B_{s_}_Foot']] - p[:, ix[f'B_{s_}_Thigh']]; ax = unit(np.cross(d * [1, 1, 0], Z_)); an = gaussian_filter1d(np.maximum(.004 - z, 0) / np.linalg.norm(d, axis=1), 1.0, mode='nearest') * ly
        for n in ('Thigh', 'Calf', 'Foot', 'Toe0'): i = ix[f'B_{s_}_{n}']; R[:, i] = Ro.from_rotvec(ax * an[:, None]).as_matrix() @ R[:, i]
    return R
def above(R, root, z0=.02):
    """The blade stays over the floor: tipped up where it would go under it."""
    p = fk(R, root); d = ix['Dagger']; follow(R, d); b = R[:, d][:, :, 1]; h = p[:, ix['B_R_Hand']] + np.einsum('nij,j->ni', R[:, ix['B_R_Hand']], loc[d]); m = np.clip((z0 - h[:, 2]) / .385, -.95, .95); low = b[:, 2] < m; bz = np.maximum(b[:, 2], np.maximum(m, gaussian_filter1d(np.where(low, m, b[:, 2]), 1.5, mode='nearest'))); xy = b[:, :2] / np.maximum(np.linalg.norm(b[:, :2], axis=1), 1e-6)[:, None]; b = np.c_[xy * np.sqrt(1 - bz ** 2)[:, None], bz]; return wield(R, b, lo=-.75, hi=.6)
def calm(R, names, s):
    for n in names: m = gaussian_filter1d(R[:, ix[n]], s, axis=0, mode='nearest'); u_, _, v_ = np.linalg.svd(m); R[:, ix[n]] = u_ @ v_
    return R
def left_hand(R, share=.5, lim=.35):
    """The free hand: part of the donor's bend, at most 20 degrees; fingers relaxed."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; rest = BR[f].T @ BR[h]; rel = Ro.from_matrix(np.einsum('ji,njk->nik', rest, np.einsum('nji,njk->nik', R[:, f], R[:, h]))).as_rotvec(); m = np.linalg.norm(rel, axis=1, keepdims=True); rel = rel / np.maximum(m, 1e-9) * lim * np.tanh(m * share / lim); R[:, h] = R[:, f] @ rest @ Ro.from_rotvec(gaussian_filter1d(rel, 1, axis=0, mode='nearest')).as_matrix(); return R
def finish(R, fingers=0.0):
    for s in 'LR':
        u, f, h = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); c = ix[f'B_{s}_Clavicle']; Q = lambda i: R[:, i] @ BR[i].T
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * a)
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(.8 * a); ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    for i, n in enumerate(NM):
        if n == 'Dagger' or 'Finger' in n: follow(R, i)
        if 'Finger' in n and np.any(fingers): R[:, i] = R[:, i] @ Ro.from_rotvec(np.outer(np.broadcast_to(fingers, len(R)), (0, 1, 0))).as_matrix()
    return R
def legs(R, root, ank, foot, mask=None):
    """Two-bone IK: ankles (n,2,3), foot rotations (n,2,3,3); lowers the pelvis where a leg would not reach."""
    n = len(R); p = fk(R, root); need = np.zeros(n)
    for k, s in enumerate('LR'):
        h = p[:, ix[f'B_{s}_Thigh']]; d = ank[:, k] - h; hz = np.hypot(d[:, 0], d[:, 1]); mx = np.sqrt(np.maximum((.993 * leg(s)) ** 2 - hz ** 2, .01)); need = np.maximum(need, -d[:, 2] - mx)
    root = root.copy(); root[:, 2] -= gaussian_filter1d(np.maximum(need, 0), 1.0, mode='nearest') + (.004 if need.max() > 0 else 0); p = fk(R, root)
    for k, s in enumerate('LR'):
        i, j, f = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); h = p[:, i]; a = np.linalg.norm(Bp[i] - Bp[j]); b = np.linalg.norm(Bp[j] - Bp[f]); d = ank[:, k] - h; l = np.minimum(np.linalg.norm(d, axis=1), .9995 * (a + b)); dn = unit(d); fw = -foot[:, k] @ (BR[f].T @ Y_); fw = unit(fw * [1, 1, .0] + R[:, 0] @ (BR[0].T @ -Y_) * .6); fw = unit(fw - dn * (fw * dn).sum(1)[:, None])
        c = np.clip((a * a + l * l - b * b) / (2 * a * l), -1, 1); kn = h + dn * (a * c)[:, None] + fw * (a * np.sqrt(1 - c * c))[:, None]; an = h + dn * l[:, None]; y = unit(np.cross(dn, fw))
        for q, u in ((i, h - kn), (j, kn - an)): x = unit(u); yy = unit(y - x * (x * y).sum(1)[:, None]); R[:, q] = np.stack([x, yy, np.cross(x, yy)], -1)
        R[:, f] = foot[:, k]; follow(R, ix[f'B_{s}_Toe0'])
    return R, root
# ------------------------------------------------------------------ skirts: one cloth grid, twelve chains read from it
SK = g['skirt']; SA = g['skirt_a']; NC, NK = SK.shape[0], SK.shape[1] - 1; M = 2 * NC; RW = 9
def grid0():
    a = SA[0] + np.arange(M) * math.pi / NC; zr = np.linspace(0, NK, RW); r = np.linalg.norm(SK[:, :, :2] - [0, -.022], axis=2); G = np.zeros((RW, M, 3))
    for m in range(M):
        c0, c1 = m // 2, (m // 2 + (m % 2)) % NC
        for q, u in enumerate(zr): rr = .5 * (np.interp(u, range(NK + 1), r[c0]) + np.interp(u, range(NK + 1), r[c1])); G[q, m] = [math.cos(a[m]) * rr, -.022 + math.sin(a[m]) * rr, np.interp(u, range(NK + 1), SK[0, :, 2])]
    return G
G0 = grid0(); LV = np.linalg.norm(G0[1:] - G0[:-1], axis=2); LH = np.linalg.norm(np.roll(G0, -1, 1) - G0, axis=2)
def seg_push(x, A, B, r, xmin=None):
    """Points out of a capsule, radially."""
    ab = B - A; s = np.clip(((x - A) @ ab) / max(ab @ ab, 1e-9), 0, 1); e = x - A - ab * s[..., None]; l = np.linalg.norm(e, axis=-1); k = l < r; e = e / np.maximum(l, 1e-6)[..., None]; return x + e * (np.where(k, r - l, 0))[..., None]
def wrap(x, H, w, sph):
    """Cloth never gets behind a leg: about the line between the two legs every point stays further out than both legs in its direction."""
    e = x - H; h = e @ w; q = e - h[..., None] * w; mid = np.interp(h.ravel(), *sph['mid'][0]).reshape(h.shape), np.interp(h.ravel(), *sph['mid'][1]).reshape(h.shape); q = q - mid[0][..., None] * sph['ax'][0] - mid[1][..., None] * sph['ax'][1]; l = np.linalg.norm(q, axis=-1); d = q / np.maximum(l, 1e-6)[..., None]
    need = np.zeros(l.shape); u, v = d @ sph['ax'][0], d @ sph['ax'][1]
    for hs, a, b, r in sph['s']:
        r2 = r * r - (h - hs) ** 2; ca, cb = a - mid[0], b - mid[1]; pr = u * ca + v * cb; di = r2 - (ca * ca + cb * cb) + pr * pr; ok = (r2 > 0) & (di > 0); need = np.maximum(need, np.where(ok, pr + np.sqrt(np.maximum(di, 0)), 0))
    return x + d * np.maximum(need - l, 0)[..., None]
def spheres(P_, w, H):
    """P_: per leg hip, knee, ankle, heel, toe."""
    a0 = np.cross(w, Y_ if abs(w[1]) < .8 else Z_); a0 = unit(a0); a1 = np.cross(w, a0); s = []; c = {0: [], 1: []}; hh = []
    for leg_ in P_:
        k, n_, f_, he, to_ = leg_; pts = [(leg_[0] + (n_ - k) * t, .108 - .004 * t) for t in np.linspace(0, 1, 9)] + [(n_ + (f_ - n_) * t, .100 - .006 * t) for t in np.linspace(.12, 1, 9)] + [(he + (to_ - he) * t, .135 - .050 * t) for t in np.linspace(0, 1, 7)]; s += [((x - H) @ w, (x - H) @ a0, (x - H) @ a1, r) for x, r in pts]
        hh.append(np.array([[(x - H) @ w, (x - H) @ a0, (x - H) @ a1] for x in (k, n_, f_)]))
    q = np.linspace(0, max(z[-1, 0] for z in hh), 12); lines = [np.stack([np.interp(q, np.maximum.accumulate(z[:, 0]), z[:, k_]) for z in hh]).mean(0) for k_ in (1, 2)]; return dict(s=s, ax=(a0, a1), mid=((q, lines[0]), (q, lines[1])))
def ease(J, c, lim=.40):
    """A sharp bend over a knee is shared with the joints above and below: these move out until the cloth lies in a curve."""
    J = J.copy()
    for _ in range(14):
        for k in (1, 2, 3):
            a, b = J[:, k] - J[:, k - 1], J[:, k + 1] - J[:, k]; an = np.arccos(np.clip((unit(a) * unit(b)).sum(1), -1, 1)); m = J[:, k] - (J[:, k - 1] + J[:, k + 1]) / 2; o = J[:, k] - c; o[:, 2] = 0; w = np.clip(an - lim, 0, .6)[:, None] * ((m * o).sum(1) > 0)[:, None]
            if k > 1: J[:, k - 1] += m * w * .45
            J[:, k + 1] += m * w * .45
    return J
def skirts(R, p, loop, lying=None):
    n = len(R); S = 5; dt = 1 / 30 / S; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); Q = R[:, 0] @ BR[0].T; top = np.einsum('nij,qmj->nqmi', Q, G0 - Bp[0]) + p[:, 0][:, None, None]; res = np.zeros((n, RW, M, 3)); lying = np.zeros(n) if lying is None else lying
    TOE = {s: np.einsum('nij,j->ni', R[:, ix[f'B_{s}_Foot']] @ BR[ix[f'B_{s}_Foot']].T, np.array([0, -.185, -.045])) + p[:, ix[f'B_{s}_Foot']] for s in 'LR'}; HE = {s: np.einsum('nij,j->ni', R[:, ix[f'B_{s}_Foot']] @ BR[ix[f'B_{s}_Foot']].T, np.array([0, .060, -.025])) + p[:, ix[f'B_{s}_Foot']] for s in 'LR'}
    pj = lambda nme, a, b, u: p[a, ix[nme]] * (1 - u) + p[b, ix[nme]] * u; li = lambda D, a, b, u: D[a] * (1 - u) + D[b] * u
    x = top[order[0]].copy(); xo = x.copy(); k_shape = np.interp(np.linspace(0, 1, RW), [0, .15, .4, 1], [1, .25, .05, .018])[:, None, None]; hv = np.interp(np.linspace(0, 1, RW), [0, 1], [.075, .045])
    def step(a, b, u, x, xo, still=False):
        tg = top[a] * (1 - u) + top[b] * u; ly = lying[a] * (1 - u) + lying[b] * u; v = (x - xo) * (.90 if not still else .5); xn = x + v + np.array([0, 0, -9.8]) * dt * dt * (1 - .35 * (1 - ly)); xo = x.copy(); xn += (tg - xn) * k_shape * (1 - ly)
        cp = []
        for s in 'LR': A, B, C = pj(f'B_{s}_Thigh', a, b, u), pj(f'B_{s}_Calf', a, b, u), pj(f'B_{s}_Foot', a, b, u); cp += [(A, B, .105), (B, C, .078), (li(HE[s], a, b, u), li(TOE[s], a, b, u), .062)]
        LP = [(pj(f'B_{s}_Thigh', a, b, u), pj(f'B_{s}_Calf', a, b, u), pj(f'B_{s}_Foot', a, b, u), li(HE[s], a, b, u), li(TOE[s], a, b, u)) for s in 'LR']; H = (LP[0][0] + LP[1][0]) / 2; wx = unit((LP[0][2] + LP[1][2]) / 2 - H); sph = spheres(LP, wx, H)
        for it in range(7):
            xn[0] = tg[0]; xn[1] = tg[1] * .6 + xn[1] * .4 if ly < .5 else xn[1]
            for q in range(RW - 1):                        # length down the cloth, from the waist
                d = xn[q + 1] - xn[q]; l = np.linalg.norm(d, axis=1, keepdims=True); c = np.clip(l, .97 * LV[q][:, None], 1.01 * LV[q][:, None]); d = d / l * (c - l); w = 1.0 if q == 0 else .75; xn[q + 1] += d * w; xn[q] -= d * (1 - w)
            d = np.roll(xn, -1, 1) - xn; l = np.linalg.norm(d, axis=2, keepdims=True); c = np.clip(l, .55 * LH[..., None], 1.22 * LH[..., None]); d = d / np.maximum(l, 1e-6) * (c - l) * .5; xn -= d * .8; xn += np.roll(d, 1, 1) * .8     # width: may gather, gives a little in the flutes
            xn[1:] = wrap(xn[1:], H, wx, sph)
            xn[..., 2] = np.maximum(xn[..., 2], .012)
        return xn, xo
    for _ in range(60 * S): x, xo = step(order[0], order[0], 0, x, xo, True)
    for c, f in enumerate(order):
        if c:
            a = order[c - 1]
            for s in range(S): x, xo = step(a, f, (s + 1) / S, x, xo)
        res[f] = x
    if loop: res[-1] = np.einsum('ij,qmj->qmi', np.eye(3), res[0] - p[0, 0]) + p[-1, 0]
    rel = res - p[:, 0][:, None, None]; rel = gf(rel, T['skirt_smooth'], loop); res = rel + p[:, 0][:, None, None]; u = np.linspace(0, NK, RW)
    JJ = []; mid_ = p[:, 0]
    for c in range(NC):
        col = .5 * res[:, :, 2 * c] + .25 * res[:, :, (2 * c + 1) % M] + .25 * res[:, :, (2 * c - 1) % M]; J = np.stack([np.stack([np.interp(range(NK + 1), u, col[f, :, k]) for k in range(3)], 1) for f in range(n)]); JJ.append([J, ease(J, mid_) - J])
    for c in range(NC):                                     # chain c runs down column 2c, eased with its neighbours
        J = JJ[c][0] + .4 * JJ[c][1] + .3 * JJ[c - 1][1] + .3 * JJ[(c + 1) % NC][1]; prev = R[:, 0] @ BR[0].T; q0 = np.einsum('nij,j->ni', prev, Bp[ix[f'Skirt{c:02d}_1']] - Bp[0]) + p[:, 0]
        for k in range(NK):
            i = ix[f'Skirt{c:02d}_{k + 1}']; b0 = prev @ BR[i]; d = unit(J[:, k + 1] - J[:, k]); l_ = np.linalg.norm(SK[c, k + 1] - SK[c, k]); tl = ss(.10, .5, 1 - (R[:, 0] @ BR[0].T)[:, 2, 2]); dz = np.maximum(d[:, 2], (T['hem_floor'][k] * (1 - tl) + T['hem_floor_lying'][k] * tl - q0[:, 2]) / l_); dz = np.minimum(dz, .98); xy = d[:, :2] / np.maximum(np.linalg.norm(d[:, :2], axis=1), 1e-6)[:, None]; d = np.where((dz > d[:, 2] + 1e-9)[:, None], np.c_[xy * np.sqrt(1 - dz ** 2)[:, None], dz], d); q0 = q0 + d * l_      # the bones keep their length: laid along the floor where they would go under it
            cur = -b0[:, :, 0]; ax = np.cross(cur, d); si = np.linalg.norm(ax, axis=1); co = (cur * d).sum(1); an = np.arctan2(si, co); q = Ro.from_rotvec(ax / np.maximum(si, 1e-9)[:, None] * an[:, None]).as_matrix(); R[:, i] = q @ b0; prev = R[:, i] @ BR[i].T
    return R
# ------------------------------------------------------------------ hair and scabbard
root_of = lambda p: p[:, 0]
def _walls():
    """Back and front surface of the dressed upper body in the chest's frame, y over (x, z), 1 cm cells, widest over 2 cm: what the hair lies on."""
    from scipy.ndimage import maximum_filter
    pf = part[g['f'][:, 0]]; F = g['f'][np.isin(pf, ('Bodice', 'Chemise', 'Strap.L', 'Strap.R', 'Skin')) & (V[g['f']][:, :, 2].max(1) < 1.56)]; rn = np.random.default_rng(1); b = rn.dirichlet((1, 1, 1), 60); q = np.einsum('ba,tac->tbc', b, V[F]).reshape(-1, 3); q = np.r_[q, V[np.unique(F)]]; i, k = np.round((q[:, 0] + .25) * 100).astype(int), np.round((q[:, 2] - 1.) * 100).astype(int); m = (i >= 0) & (i < 51) & (k >= 0) & (k < 57); o = []
    for sg in (1, -1): h = np.full((51, 57), -.5); np.maximum.at(h, (i[m], k[m]), sg * q[m, 1]); h = maximum_filter(h, 3); o.append(sg * np.where(h < -.4, -.4, h))
    return o
WALL = _walls()
def wall(q, back):
    x, z = np.clip((q[:, 0] + .25) * 100, 0, 49.99), np.clip((q[:, 2] - 1.) * 100, 0, 55.99); i, k = x.astype(int), z.astype(int); a, b = x - i, z - k; h = WALL[0 if back else 1]
    return h[i, k] * (1 - a) * (1 - b) + h[i + 1, k] * a * (1 - b) + h[i, k + 1] * (1 - a) * b + h[i + 1, k + 1] * a * b
def hair(R, p, loop, lying=None):
    n = len(R); S = 4; dt = 1 / 30 / S; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); hd, ch = ix['B_Head'], ix['B_Spine1']; QH, QC = R[:, hd] @ BR[hd].T, R[:, ch] @ BR[ch].T; lying = np.zeros(n) if lying is None else lying; CH = []
    for pre in sorted({m.rsplit('_', 1)[0] for m in NM if m.startswith('Hair')}):
        ids = [i for i, m in enumerate(NM) if m.startswith(pre + '_')]; m = len(ids); L = [np.linalg.norm(loc[i]) for i in ids[1:]]; L.append(L[-1]); rest = [Bp[ids[0]]]
        for l, i in zip(L, ids): rest.append(rest[-1] - BR[i][:, 0] * l)
        rest = np.array(rest); back = pre.startswith('HairB'); an = p[:, hd] + np.einsum('nij,j->ni', QH, rest[0] - Bp[hd]); inch = np.einsum('nij,kj->nki', QC, rest - Bp[ch]) + p[:, ch][:, None]; inhd = np.einsum('nij,kj->nki', QH, rest - Bp[hd]) + p[:, hd][:, None]; y0 = rest[:, 1]; off = np.clip((y0[1:] - wall(rest[1:], back)) * (1 if back else -1), .010, .026); TR = np.zeros((n, m + 1, 3)); x = inhd[order[0]].copy(); xo = x.copy(); lp = lambda A, a, b, u: A[a] * (1 - u) + A[b] * u
        for c, f in enumerate([order[0]] * 40 + order):
            a = order[0] if c <= 40 else order[c - 41]
            for s in range(S):
                u = (s + 1) / S; v = (x - xo) * .90; xn = x + v + np.array([0, 0, -9.8]) * dt * dt; xo = x.copy(); xn[1:] += (lp(inhd, a, f, u)[1:] - xn[1:]) * np.linspace(.14, .02, m)[:, None] + (lp(inch, a, f, u)[1:] - xn[1:]) * (np.linspace(.02, .18, m) if back else np.full(m, .012))[:, None]; C = lp(QC, a, f, u); o = lp(p[:, ch], a, f, u)
                for _ in range(5):
                    xn[0] = lp(an, a, f, u)
                    for k in range(m): d = xn[k + 1] - xn[k]; xn[k + 1] = xn[k] + d / np.linalg.norm(d) * L[k]
                    q = (xn - o) @ C + Bp[ch]                 # in the chest's own frame: never deeper into the body than the hair lies at rest
                    h_ = wall(q[1:], back); q[1:, 1] = np.maximum(q[1:, 1], np.where(q[1:, 2] < 1.50, h_ + off, y0[1:] - .012)) if back else q[1:, 1] - (lambda e_: e_ * ss(.075, .030, e_))(np.maximum(q[1:, 1] - np.where(q[1:, 2] < 1.46, h_ - off, 9.), 0));      # a shoulder that comes forward beside a lock does not sweep it across the face
                    q[1, 1] = max(q[1, 1], .9 * (q[0, 1] + q[2, 1]) / 2 + .1 * q[1, 1]) if back else q[1, 1]; xn = (q - Bp[ch]) @ C.T + o; xn[1:, 2] = np.maximum(xn[1:, 2], .014)
                x = xn
            if c >= 40: TR[f] = x - x[0]
        if loop: TR[-1] = TR[0]
        TR = gf(TR, 1.4, loop); CH.append((ids, TR))
    def pose(ids, TR):
        prev = QH
        for k, i in enumerate(ids): b0 = prev @ BR[i]; d = unit(TR[:, k + 1] - TR[:, k]); cur = -b0[:, :, 0]; ax = np.cross(cur, d); si = np.linalg.norm(ax, axis=1); q = Ro.from_rotvec(ax / np.maximum(si, 1e-9)[:, None] * np.arctan2(si, (cur * d).sum(1))[:, None]).as_matrix(); R[:, i] = q @ b0; prev = R[:, i] @ BR[i].T
    def sheet():
        """The back is one sheet: its chains turn together against the head, only a quarter of their differences stays, and the bend at the nape is limited."""
        bk = [x for x in CH if NM[x[0][0]].startswith('HairB')]; m = len(bk[0][0]); r = np.zeros((len(bk), n, m, 3)); ln = []
        for c, (ids, TR) in enumerate(bk):
            d = np.diff(TR, axis=1); l = np.linalg.norm(d, axis=2, keepdims=True); ln.append(l); d = np.einsum('nji,nkj->nki', QH, d / l)
            for k, i in enumerate(ids): d0 = -BR[i][:, 0]; ax = np.cross(d0, d[:, k]); si = np.linalg.norm(ax, axis=1); r[c, :, k] = ax / np.maximum(si, 1e-9)[:, None] * np.arctan2(si, d[:, k] @ d0)[:, None]
        me = r.mean(0); r = me + .25 * (r - me); a_ = np.linalg.norm(r[:, :, 0], axis=2, keepdims=True); lim = .80; r[:, :, 0] *= np.where(a_ > lim, (lim + .25 * np.tanh((a_ - lim) / .25)) / np.maximum(a_, 1e-9), 1)
        for c, (ids, TR) in enumerate(bk):
            d = np.stack([np.einsum('nij,nj->ni', QH, np.einsum('nij,j->ni', Ro.from_rotvec(r[c, :, k]).as_matrix(), -BR[i][:, 0])) for k, i in enumerate(ids)], 1); TR[:, 1:] = np.cumsum(d * ln[c], axis=1)
    sheet()
    for x in CH: pose(*x)
    HANG = {ids[0]: unit(np.diff(TR, axis=1)) for ids, TR in CH}
    from scipy.spatial import cKDTree
    B3 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]); rest = _inside(V, V[HV], B3, cKDTree)[0]; sm = .8 if lying.any() else 1.2
    RN = 9 if lying.any() else 6
    for rnd in range(RN):                                   # the real sheets come out of the body, the sleeves and the floor
        v = np.zeros((n, len(V), 3)); v[:, SEL] = skin(R, fk(R, root_of(p)), SEL); worst = 0; push = [np.zeros((n, len(ids), 3)) for ids, _ in CH]
        for f in range(n):
            x = v[f][HV]; d, nn = _inside(v[f], x, B3, cKDTree); d = d - np.maximum(rest, 0); fl = .006 - x[:, 2]; worst = max(worst, d.max())
            for (ids, _), pu in zip(CH, push):
                for k, i in enumerate(ids):
                    m = np.nonzero(HW[:, i] > .30)[0]; w = np.maximum(d[m], 0)
                    if len(m) and w.sum() > 1e-4: pu[f, k] = (nn[m] * (d[m] + .002)[:, None] * w[:, None]).sum(0) / w.sum() * min(1, (w > .002).mean() / .15)      # what most of the lock needs, not its one deepest corner
                    if len(m): pu[f, k, 2] += max(fl[m].max(), 0)
        if rnd == RN - 1: break
        bk = [i for i, x in enumerate(CH) if NM[x[0][0]].startswith('HairB')]; bk.sort(key=lambda i: Bp[CH[i][0][0]][0]); q = np.array([push[i] for i in bk])      # the back is one sheet: neighbouring locks move together
        big_ = np.take_along_axis(q, np.linalg.norm(q, axis=3, keepdims=True).argmax(0)[None], 0); q = .35 * q + .65 * big_      # what one lock needs, all get
        for i, x in zip(bk, q): push[i] = x
        for (ids, TR), pu in zip(CH, push):
            near = np.maximum(np.linalg.norm(pu, axis=2, keepdims=True), 1e-9); g_ = gf(pu, sm, loop); g_ *= np.minimum(1.6, np.maximum(1, (near / np.maximum(np.linalg.norm(g_, axis=2, keepdims=True), 1e-9)) ** .5)); acc = np.cumsum(g_, axis=1); TR[:, 1:] += .8 * acc; d = unit(np.diff(TR, axis=1))
            for k in range(1, d.shape[1]):                 # no sharp fold in a lock
                c = (d[:, k] * d[:, k - 1]).sum(1); an = np.arccos(np.clip(c, -1, 1)); t = unit(d[:, k] - d[:, k - 1] * c[:, None]); a_ = np.minimum(an, .60 if NM[ids[0]].startswith('HairB') else .40); d[:, k] = d[:, k - 1] * np.cos(a_)[:, None] + t * np.sin(a_)[:, None]
            ln = np.linalg.norm(np.diff(TR, axis=1), axis=2, keepdims=True); TR[:, 1:] = np.cumsum(d * ln, axis=1)
        sheet()
        for x in CH: pose(*x)
    for ids, TR in CH:                                      # a side lock whose tip still lies in a raised shoulder swings forward over it: along the chest's front, never sideways into the face
        if NM[ids[0]].startswith('HairB'): continue
        for _ in range(12):
            v = np.zeros((n, len(V), 3)); v[:, SEL] = skin(R, fk(R, root_of(p)), SEL); need = np.zeros(n); mine = np.nonzero(HW[:, ids].sum(1) > .5)[0]
            for f in range(n): x = v[f][HV][mine]; d = _inside(v[f], x, B3, cKDTree)[0] - np.maximum(rest[mine], 0); need[f] = np.clip(np.sort(d)[-3], 0, .05)
            need = np.maximum(gf(need[:, None], 1.5, loop)[:, 0], .85 * need); need = gf(need[:, None], .8, loop)[:, 0]
            if need.max() < .006: break
            fw = -np.einsum('nij,j->ni', QC, np.array([.35 * np.sign(Bp[ids[0]][0]), .94, 0])); s_ = np.linspace(0, 1, TR.shape[1])[None, :, None] ** .8; ln = np.linalg.norm(np.diff(TR, axis=1), axis=2, keepdims=True); d_ = unit(np.diff(TR + fw[:, None] * need[:, None, None] * s_ * 1.3, axis=1)); TR[:, 1:] = np.cumsum(d_ * ln, axis=1); pose(ids, TR)
        print('   ', NM[ids[0]], 'swung forward, left', round(float(need.max()) * 1000), 'mm')
    for ids, TR in CH:                                      # the push out of a raised shoulder may turn a side lock 20 to 32 degrees from its own hang, not more: it stood out like a hook to the chin (Attack 3 to 10)
        if NM[ids[0]].startswith('HairB'): continue
        h_ = HANG[ids[0]]; d = unit(np.diff(TR, axis=1)); ln = np.linalg.norm(np.diff(TR, axis=1), axis=2, keepdims=True); c = np.clip((d * h_).sum(2, keepdims=True), -1, 1); a_ = np.arccos(c); t = d - h_ * c; t /= np.maximum(np.linalg.norm(t, axis=2, keepdims=True), 1e-9); q = np.where(a_ > .35, .35 + .2 * np.tanh((a_ - .35) / .2), a_)
        if a_.max() > .35: TR[:, 1:] = np.cumsum((h_ * np.cos(q) + t * np.sin(q)) * ln, axis=1); pose(ids, TR); print('   ', NM[ids[0]], 'turned from its hang by', round(float(np.degrees(a_.max()))), 'degrees, held at', round(float(np.degrees(q.max()))))
    print('   hair cleared, left inside', round(worst * 1000), 'mm'); return R
HV = np.nonzero(np.char.startswith(part, 'Hair_back') | np.char.startswith(part, 'Hair_lock'))[0]; HW = W[HV]; _pf = part[g['f'][:, 0]]
CF = g['f'][np.any([np.char.startswith(_pf, x) for x in ('Bodice', 'Chemise', 'Strap', 'Sleeve', 'Armband')], 0) & ~np.char.endswith(_pf, '_in') | ((_pf == 'Skin') & (V[g['f']][:, :, 2].max(1) < 1.53))]
_e = V[CF] - V[CF][:, [1, 2, 0]]; CF = CF[np.linalg.norm(np.cross(_e[:, 0], _e[:, 1]), axis=1) / np.linalg.norm(_e, axis=2).max(1) > .003]      # slivers say nothing about inside and outside
SEL = np.unique(np.r_[CF.ravel(), HV])
def _inside(v, x, B3, KD):
    t = v[CF]; nr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-12; s_ = np.einsum('ba,tac->tbc', B3, t); q = KD(s_.reshape(-1, 3)); far, i = q.query(x); nn = nr[i // len(B3)]; d = ((s_.reshape(-1, 3)[i] - x) * nn).sum(1); d[far > .07] = -1; return d, nn
SCV = np.isin(part, ('Scabbard', 'Scab_tip', 'Scab_mouth')); SKV = np.isin(part, ('Overskirt',)); SKF = g['f'][np.isin(part[g['f'][:, 0]], ('Overskirt',))]
def scabbard(R, root, loop):
    """The scabbard hangs from the belt and is carried by the skirt under it: turned about its loop until it clears the cloth and the floor."""
    i = ix['Scabbard']; follow(R, i); n = len(R); p = fk(R, root); v = skin(R, p); o = p[:, i]; out = np.zeros((n, 3)); Q = R[:, 0] @ BR[0].T; sc_ = v[:, SCV]; sk = v[:, np.unique(SKF)]
    for f in range(n):
        tip = Q[f] @ (V[part == 'Scab_tip'].mean(0) - Bp[i]); ln = np.linalg.norm(tip); far = np.linalg.norm(sc_[f] - o[f], axis=1) > .45 * ln; lat = Q[f] @ unit(np.array([math.cos(math.radians(38)), math.sin(math.radians(38)), 0])); ax = unit(np.cross(tip, lat)); 
        c = (sk[f] - p[f, 0]) @ Q[f]; ang = np.arctan2(c[:, 1], c[:, 0]); rad = np.hypot(c[:, 0], c[:, 1])
        a2 = unit(np.cross(ax, tip)); keep = np.nonzero(far)[0][::2]; pr = out[f - 1] if f else np.zeros(3); found = None; key = lambda ab: math.hypot(*ab) + .5 * np.linalg.norm(np.degrees(ax * math.radians(ab[0]) + a2 * math.radians(ab[1]) - pr))
        for ab in sorted([(a, b) for a in range(-6, 72, 3) for b in ([0] if a < 60 and p[f, 0, 2] > .6 else range(-75, 78, 6))], key=key):
            q = Ro.from_rotvec(ax * math.radians(ab[0]) + a2 * math.radians(ab[1])).as_matrix(); s = (sc_[f] - o[f]) @ q.T + o[f]
            if s[:, 2].min() < .008: continue
            k = (s - p[f, 0]) @ Q[f]; ka = np.arctan2(k[:, 1], k[:, 0]); kr = np.hypot(k[:, 0], k[:, 1]); m = (np.abs(np.angle(np.exp(1j * (ang[None] - ka[keep][:, None])))) < .28) & (np.abs(c[None, :, 2] - k[keep, 2][:, None]) < .07)
            if (kr[keep] < np.where(m, rad[None], -1).max(1) + .004).any() and m.any(): continue
            found = ab; break
        found = found or (0, 0)
        out[f] = ax * math.radians(found[0]) + a2 * math.radians(found[1])
    out = gf(np.array([out[max(0, f - 1):f + 2][np.argmax(np.linalg.norm(out[max(0, f - 1):f + 2], axis=1))] for f in range(n)]), 1.5, loop); R[:, i] = Ro.from_rotvec(out).as_matrix() @ R[:, i]; return R, math.degrees(np.linalg.norm(out, axis=1).max())
# ------------------------------------------------------------------ assembling
CL, INFO = {}, {}
def put(name, R, root, loop=False, fingers=0.0, lying=None):
    R = finish(R, fingers); p = fk(R, root); R = skirts(R, p, loop, lying); R = hair(R, p, loop, lying); R, sc = scabbard(R, root, loop)
    if loop: R[-1] = R[0]
    p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; z = skin(R, p)[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000
    INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL), 'scabbard deg': round(sc)}
FOOT0 = np.stack([Ro.from_rotvec([0, 0, math.radians(a)]).as_matrix() @ BR[ix[f'B_{s}_Foot']] for s, a in (('L', T['toe'][0]), ('R', T['toe'][1]))]); STEP = np.array(T['stance'], float)      # ankle ground positions of the standing pose, left and right
ANK0 = np.c_[STEP, [Bp[ix['B_L_Foot']][2]] * 2]
def base(D, name, **k):
    """Donor rotations with the head level, elbows free of the skirt."""
    R, hip, ank, t = D.get(name, **k); R = turn(R, ['B_Head'], (T['head_up'], 0, 0)); R = turn(R, ['B_Neck'], (T['neck'], 0, 0)); R = turn(R, ['B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'], (0, -T['out_l'], 0)); return R, hip, ank, t
def hold(R, w=1.0, blade=None): R = arm(R, 'R', UAR, FAR, w); return wield(R, CARRY if blade is None else blade)
def rootof(hip, R): return hip - np.einsum('nij,j->ni', R[:, 0] @ BR[0].T, HIPL)
# standing
R, hip, ank, t = base(PR, 'stand', dur=3.0); R[:] = R[:1]; hip[:] = hip[:1]; br = np.sin(2 * math.pi * t / 3)
R = turn(R, ['B_Spine1', 'B_Neck', 'B_Head'], np.outer(.012 * br, X_)); R = turn(R, ['B_Neck', 'B_Head'], np.outer(-.012 * br, X_))
for s, k in (('L', 1), ('R', -1)): R = turn(R, [f'B_{s}_Clavicle'], np.outer(-.02 * br * k, Y_))
R = left_hand(hold(R)); hip0 = np.array([.006, STEP[:, 1].mean() + T['hip_y'], 0]); root = np.repeat(rootof(np.array([[*hip0[:2], LEG + ANK0[0, 2] - T['knee']]]), R[:1]), len(R), 0); root = root + np.outer(br, [0, 0, .002]) + np.outer(np.sin(2 * math.pi * t / 3 + .8), [.004, 0, 0]); R, root = legs(R, root, np.repeat(ANK0[None], len(R), 0), np.repeat(FOOT0[None], len(R), 0)); R[-1], root[-1] = R[0], root[0]
put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), root[0].copy(); BODYJ = [i for i, n in enumerate(NM) if not n.startswith(('Skirt', 'Hair', 'Scab'))]; HIP0 = s0 + (S0[0] @ BR[0].T) @ HIPL
def ends(R, root, t, ein, eout):
    w = np.maximum(1 - ss(0, ein, t), ss(t[-1] - eout, t[-1], t) if eout else 0)
    for i in BODYJ: R[:, i] = mix(R[:, i], np.repeat(S0[i][None], len(R), 0), w)
    return R, root * (1 - w[:, None]) + s0 * w[:, None]
def planted(R, hip, t, ein, eout, share=1.0, ankz=None, foot=None, low=None):
    """A clip on the standing feet: the pelvis follows the donor's from where she stands."""
    h = HIP0 + (hip - hip[0]) * share; root = rootof(h, R); R, root = ends(R, root, t, ein, eout); n = len(R); A = np.repeat(ANK0[None], n, 0) if ankz is None else ankz; F = np.repeat(FOOT0[None], n, 0) if foot is None else foot; return legs(R, root, A, F)
want = lambda n: not ONLY or n in ONLY
# walk and run: the donor's legs, the dagger arm carried with part of the swing
def gait(name, D, src, close, dur, w, sh, sig, lift=.0, turn_in=0):
    R, hip, ank, t = base(D, src, close=close, dur=dur); q = hip[:-1].mean(0); hip = hip - q + [HIP0[0], HIP0[1], q[2]]; hip[:, 0] = HIP0[0] + gf(hip[:, 0] - HIP0[0], 1, True)
    A = R[:, ix['B_R_Forearm']][:, :, 0]; R = arm(R, 'R', UAR, FAR, w); R = turn(R, ['B_R_UpperArm', 'B_R_Forearm'], (0, sh, 0)); dv = -(A - A[:-1].mean(0)); R = wield(R, unit(CARRY + T['sway'] * gf(dv, 1.5, True) * [0, .3, 1])); R = left_hand(R); root = rootof(hip, R)
    for s in 'LR': follow_foot = None
    R[-1], root[-1] = R[0], root[0]; z = skin(finish(R.copy()), fk(finish(R.copy()), root), SOLE)[..., 2].min(1); root[:, 2] -= gf(z, sig, True) if not lift else np.percentile(z, 4); z = skin(finish(R.copy()), fk(finish(R.copy()), root), SOLE)[..., 2].min(1); root[:, 2] += max(0, -z.min() - .002); R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
if want('Walk2'): gait('Walk2', PR, 'walk', 0, T['walk_s'], .55, T['out_walk'], 1.2)
if want('Running'): gait('Running', PF, 'run', 0, T['run_s'], .55, T['out_run'], 1.2, lift=1)
if want('Attack'):
    A = T['attack']; R, hip, ank, t = base(BA, DC['attack'], warp=A['warp']); n = len(t); hip = HIP0 + (hip - hip[0]) * A['hip']
    s1, s2, s3, s4 = A['step']; k = ss(s1, s2, t) - ss(s3, s4, t); lift = np.sin(math.pi * np.clip((t - s1) / (s2 - s1), 0, 1)) + np.sin(math.pi * np.clip((t - s3) / (s4 - s3), 0, 1)); ank_ = np.repeat(ANK0[None], n, 0); ank_[:, 0] += np.outer(k, [0, -A['len'], 0]) + np.outer(lift, [0, 0, .055]); foot = np.repeat(FOOT0[None], n, 0)
    hl = A['heel'] * k; q = q_h = Ro.from_rotvec(np.outer(hl, X_)).as_matrix(); ball = Ro.from_rotvec([0, 0, math.radians(T['toe'][1])]).as_matrix() @ (Bp[ix['B_R_Toe0']] - Bp[ix['B_R_Foot']]) * [1, 1, 0] - [0, 0, ANK0[1, 2] * .75]; foot[:, 1] = q @ foot[:, 1]; ank_[:, 1] += ball - np.einsum('nij,j->ni', q, ball); q = Ro.from_rotvec(np.outer(.25 * np.sin(math.pi * np.clip((t - s1) / (s2 - s1), 0, 1)), X_)).as_matrix(); foot[:, 0] = np.einsum('nij,njk->nik', q, foot[:, 0])      # right heel rises about the ball of the foot
    hip[:, 1] = HIP0[1] - A['len'] * A['weight'] * gaussian_filter1d(k, 2.0, mode='nearest'); hip[:, 0] = HIP0[0] + .02 * k; hip[:, 2] = HIP0[2] - A['drop'] * gaussian_filter1d(k, 1.5, mode='nearest')
    R = turn(R, UP_SET, np.outer(A['lean'] * bump(t, *A['lean_t']), X_)); R = arm(R, 'R', A['ua'], A['fa'], A['arm_w'] * bump(t, *A['arm_t'])); R = arm(R, 'R', A['ua0'], A['fa0'], A['arm0_w'] * bump(t, *A['arm0_t'])); root = rootof(hip, R); R, root = ends(R, root, t, .16, .30)
    kb = np.array([[x[0]] for x in A['blade']])[:, 0]; b = unit(gaussian_filter1d(unit(np.stack([np.interp(t, kb, [unit(np.array(x[1:]))[c] for x in A['blade']]) for c in range(3)], 1)), 1.5, axis=0, mode='nearest')); b[0] = b[-1] = CARRY; R = wield(R, b, lo=-.68); R = left_hand(R); R = turn(R, ['B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'], np.outer(-A.get('left_out', .14) * bump(t, .42, .62, .80, 1.10), Y_)); R, root = legs(R, root, ank_, foot); R[:, ix['B_R_Toe0']] = np.einsum('nji,njk->nik', q_h, R[:, ix['B_R_Toe0']]); put('Attack', R, root, fingers=-.15 * bump(t, .1, .3, 1.0, 1.4))
if want('Hit'):
    H = T['hit']; R, hip, ank, t = base(PR, DC['hit'], warp=H['warp']); w = H['carry']; R = arm(R, 'R', UAR, FAR, w); e = bump(t, .02, .2, .45, .8); R = arm(R, 'R', H['ua'], H['fa'], bump(t, *H['fling'])); R = wield(R, CARRY); R = calm(calm(R, ['B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand'], H['calm_l']), ['B_Head', 'B_Neck'], H['calm']); R = left_hand(R, .5); R, root = planted(R, hip, t, .10, .22, H['share']); R = wield(R, CARRY); put('Hit', R, root, fingers=-.25 * e)
if want('Fidget'):
    H = T['fidget']; R, hip, ank, t = base(PF, DC['fidget'], warp=H['warp']); e = bump(t, *H['t']); R = arm(R, 'R', UAR, FAR, 1 - e); R = arm(R, 'R', H['ua'], H['fa'], e * H['w']); R = turn(R, ['B_Head'], np.outer(H['nod'] * e, X_) + np.outer(H['look'] * e, Z_)); b = unit(CARRY * (1 - e[:, None]) + unit(np.array(H['blade'])) * e[:, None]); R = wield(R, b); R = left_hand(R); R, root = planted(R, hip, t, .3, .45, .8); R = wield(R, b); put('Fidget', R, root)
if want('Death'):
    H = T['death']; R, hip, ank, t = base(PF if H['rig'] == 'PF' else PR, H['clip'], warp=H['warp']); n = len(t); h = HIP0 + (hip - hip[0]); h[:, 2] = hip[:, 2] + (HIP0[2] - hip[0, 2]) * (1 - ss(0, .5, t)); root = rootof(h, R); R = arm(R, 'R', UAR, FAR, 1 - ss(.05, .35, t)); R, root = ends(R, root, t, .14, 0); ly = ss(*H['lying'], t)
    R = arm(R, 'R', H['ua'], H['fa'], ly * H['arm_w']); R = arm(R, 'L', H['ual'], H['fal'], ly * H['arm_w']); R = calm(R, ['B_R_UpperArm', 'B_R_Forearm', 'B_L_UpperArm', 'B_L_Forearm'], .8); R = carry(R, 'B_R_Forearm'); R = wield_to(R, CARRY, H['blade'][-1][1:], ss(.3, 1.1, t)); R = left_hand(R)
    F = finish(R.copy()); z = skin(F, fk(F, root), FLESH)[..., 2].min(1); root[:, 2] -= gaussian_filter1d(np.minimum(z, 0) * 1.0, 1.0, mode='nearest') + gaussian_filter1d(np.maximum(z, 0), 1.5, mode='nearest') * ss(H['lying'][0] - .15, H['lying'][1], t); R = rest_down(R, root, ly); F = finish(R.copy()); z = skin(F, fk(F, root), FLESH)[..., 2].min(1); root[:, 2] += gaussian_filter1d(np.maximum(0, .002 - z), 1.0, mode='nearest'); R = above(R, root); put('Death', R, root, lying=ly); m = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], m, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], m, 0)
# ------------------------------------------------------------------ measurements
for c in ('Walk2', 'Running'):                              # stride: speed of the planted sole
    if c + '|R' not in CL: continue
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < .014) & (lo[1:] < .014); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((float(k.mean().round(2)), float(np.median(vy[k]).round(3)) if k.any() else None))
    D = (len(s) - 1) / 30; INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * D, 3)
for c in ('Standing', 'Attack', 'Hit', 'Fidget'):           # does a planted foot slide?
    if c + '|R' not in CL: continue
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; q = s[:, i]; low = q[..., 2] < .008; k = low[1:] & low[:-1]; st = np.linalg.norm(np.diff(q[..., :2], axis=0), axis=2) * k; o[n_] = (round(float(low.any(1).mean()), 2), int(st.max(1).sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
import os
if os.environ.get('PART'): np.savez_compressed(os.environ['PART'], **CL); [print(k, v) for k, v in INFO.items() if k in ONLY]; sys.exit()
if ONLY and (P / 'work/clips.npz').exists(): old = np.load(P / 'work/clips.npz'); CL = {**{k: old[k] for k in old.files}, **CL}
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]
