"""Step 2d: all clips. Donors' world rotations on our Biped-axed joints (LoMM GOBLIN: attacks, hit, death; MM9 KIRA: stand, gaits, idle),
planted feet by leg IK, the sickle hand solved from the forearm and a roll chosen over the whole clip, twist joints, hanging hair, ribbon
and sleeves simulated. Reads work/rig.npz and work/donor_*.npz, writes work/clips.npz (30 fps, world matrices). claude_shared/gltf_venv."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; CAN = [str(x) for x in g['donor']]
V, W = g['v'], g['w']; PARTS = [str(x) for x in g['parts']]; part = g['part']; NJ = len(NM); loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
X, Y, Z = np.eye(3)
import json; SRC = json.loads((Path(__file__).resolve().parents[1] / 'work/source_clips.json').read_text())      # which donor clip plays which role; the names stay in work/, out of git
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def rv(axis, a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), axis)).as_matrix()
def mul(a, b): return np.einsum('...ij,...jk->...ik', a, b)
# ---- donors
MAPS = {'GOBLIN': {'Pelvis': 'Pelvis', 'Spine': 'Spine1', 'Chest': 'Spine2'}, 'KIRA': {'Pelvis': 'Pelvis', 'Spine': 'Spine1', 'Chest': 'Spine3'}, 'PEASANTHOFEMALE': {'Pelvis': 'Pelvis', 'Spine': 'Spine1', 'Chest': 'Spine2'}}
HEAD_UP = {'GOBLIN': .02, 'KIRA': .20, 'PEASANTHOFEMALE': .1}      # radians: the donors' heads hang forward by different amounts
LEG = np.linalg.norm(Bp[ix['B_L_Thigh']] - Bp[ix['B_L_Calf']]) + np.linalg.norm(Bp[ix['B_L_Calf']] - Bp[ix['B_L_Foot']]); DN = {}
for r in MAPS:
    d = np.load(P / f'work/donor_{r}.npz'); n = [str(x) for x in d['names']]; q = lambda x: d['bind_p'][n.index('Bip01 ' + x)]; k = LEG / (np.linalg.norm(q('L Thigh') - q('L Calf')) + np.linalg.norm(q('L Calf') - q('L Foot')))
    DN[r] = (d, n, [n.index('Bip01 ' + MAPS[r].get(c, c)) if c else -1 for c in CAN], k); print(r, 'leg ratio', round(k, 3))
def donor(rig, name, warp=None, close=0, dur=None):
    """Our joints' world rotations (n,J,3,3), pelvis path, times, at 30 fps. warp: [(new time, donor time)...]; close: seconds from the last key to the first."""
    d, n, mp, k = DN[rig]; R, p, t = d[name + '|R'], d[name + '|p'][:, n.index('Bip01 Pelvis')], d[name + '|t']
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); m = round(T * 30) + 1; tn = np.linspace(0, T, m); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: src = gf(src, 1.2, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    src = np.clip(src, 0, t[-1]); out = np.zeros((m, NJ, 3, 3))
    for i, j in enumerate(mp):
        if j >= 0: out[:, i] = Slerp(t, Ro.from_matrix(R[:, j]))(src).as_matrix()
    for b, f in (('B_Head', 1), ('B_Neck', .5)): out[:, ix[b]] = out[:, ix[b]] @ rv(Y, -HEAD_UP[rig] * f)[0]
    return out, np.stack([np.interp(src, t, p[:, c]) for c in range(3)], 1) * k, tn
# ---- kinematics
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def twist(q, axis=0): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., axis], r[..., 3])
def follow(R, names): 
    for i in names: R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
LOOSE = [i for i, n in enumerate(NM) if n.startswith(('Pony', 'RibbonEnd', 'Sleeve'))]; FING = [i for i, n in enumerate(NM) if n[2:3] in 'LR' and n[4:5] == 'F' and n[-2:].isdigit()]
SOLE = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Boot')]); SL_, SR_ = SOLE & (V[:, 0] > 0), SOLE & (V[:, 0] < 0)
def twists(R):
    """Roll of upper arm and forearm spread on the twist joints."""
    for s in 'LR':
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); Q = lambda i: R[:, i] @ BR[i].T
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rv(X, -.55 * a)
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rv(X, .75 * a); ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    follow(R, [ix['Sword']] + FING + LOOSE); return R
ROLL = {}; REST_L = BR[ix['B_L_Forearm']].T @ BR[ix['B_L_Hand']]
def left_hand(R, share=.35, cap=22):
    """The free hand keeps close to the line of its forearm: a share of the donor's wrist, never more than `cap` degrees."""
    f, h = ix['B_L_Forearm'], ix['B_L_Hand']; rel = np.einsum('ji,nkj,nkl->nil', REST_L, R[:, f], R[:, h]); q = Ro.from_matrix(rel).as_rotvec(); roll = np.clip(q[:, :1] * .5, -.7, .7); b = q * share; b[:, 0] = 0; l = np.linalg.norm(b, axis=1)[:, None]; b *= np.minimum(1, math.radians(cap) / np.maximum(l, 1e-9)); b = gf(b, 1.0, axis=0, mode='nearest'); R[:, h] = R[:, f] @ REST_L @ Ro.from_rotvec(np.c_[roll, b[:, 1:]]).as_matrix(); return R
def soft(x, lo, hi, k=.10): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def grip(R, b, lo=-.52, hi=.36):
    """The sickle hand from the forearm and the wanted handle direction b: hand in line with the forearm, the forearm rolls, the wrist only tips the blade forwards (31 deg) or back (21)."""
    f, h = ix['B_R_Forearm'], ix['B_R_Hand']; e = R[:, f][:, :, 0]; b = unit(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = unit(b - s[:, None] * e); d = np.arcsin(soft(s, lo, hi))[:, None]; y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); return R
CARRY = unit(np.array([.10, -.34, .93]))                   # the handle at rest: up, a little ahead; the crescent opens forwards and to her left
OUT = [(2303, 402), (2288, 374), (2222, 322), (2197, 250), (2206, 160), (2250, 92), (2318, 52), (2382, 41), (2452, 60), (2510, 100), (2541, 146)]; BL = np.array([[(x - 2315) * .000794, (400 - y) * .000794 + .088, 0] for x, y in OUT] + [[0, -.074, 0], [0, .06, 0], [0, 0, 0]]); TIP = 10
def about(R, names, q): R[:, names] = np.einsum('nij,nkjl->nkil', q, R[:, names]); return R
ARM = {s: [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')] for s in 'LR'}
def arm(R, s, fwd=0, out=0, turn=0):
    """Whole arm about the shoulder (radians): forwards, away from the body, turned about the vertical (towards the front)."""
    n = len(R); k = 1 if s == 'L' else -1; q = mul(Ro.from_rotvec(np.outer(np.broadcast_to(turn, n), (0, 0, -k))).as_matrix(), Ro.from_rotvec(np.c_[-np.broadcast_to(fwd, n), -k * np.broadcast_to(out, n) * 1.0, np.zeros(n)]).as_matrix()); return about(R, ARM[s], q)
FF = g['f']; HIP_ = np.isin(part, [i for i, n in enumerate(PARTS) if n.split('.')[0] in ('Trousers', 'Sash', 'Blouse', 'Vest')]); HF = FF[HIP_[FF[:, 0]]]
def clear_arm(R, root, s, gap=.006, loop=False, env=None):
    """Turns the whole arm away from the body until the real hand clears the real clothes; the correction is smooth over time."""
    from scipy.spatial import cKDTree
    hd = np.nonzero(part == PARTS.index('Hand.' + s))[0]; hv, hf = np.unique(HF, return_inverse=True); hf = hf.reshape(-1, 3); n = len(R); tot = np.zeros(n); R = R.copy()
    for _ in range(14):
        q = twists(R.copy()); p = fk(q, root); X, XH = skin(q, p, hv), skin(q, p, hd); add = np.zeros(n)
        for f in range(n):
            T_ = X[f][hf]; c = T_.mean(1); nr = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); d, i = cKDTree(c).query(XH[f], distance_upper_bound=.09); k = np.isfinite(d)
            if k.any(): add[f] = max(0, gap - ((XH[f][k] - c[i[k]]) * nr[i[k]]).sum(1).min())
        if add.max() < .001: break
        a = np.clip(add / .42, 0, .08) if env is None else env * min(.05, add.max() / .42); a = a if env is not None else gf(np.r_[a[:-1], a[:-1], a[:-1]] if loop else a, 1.6, mode='nearest'); a = np.r_[a[n - 1:2 * n - 2], a[n - 1]] if loop else a; tot += a * 1.15; R = arm(R, s, out=a * 1.15) if env is None else arm(R, s, out=a * .35, turn=-a)
    print('   clear', s, 'arm turned out by up to', round(math.degrees(tot.max()), 1), 'deg, left', round(1000 * add.max(), 1), 'mm'); return R
def bend_elbow(R, s, a):
    """Forearm and hand about the elbow hinge (radians, positive closes)."""
    f = ix[f'B_{s}_Forearm']; ax = R[:, f][:, :, 1]; q = Ro.from_rotvec(ax * np.broadcast_to(a, len(R))[:, None]).as_matrix(); return about(R, ARM[s][1:], q)
def legs(R, root, tgt, foot, fwd, sides='LR'):
    """Two-bone legs: ankles at tgt[s] (n,3), feet turned foot[s] (n,3,3), knees towards fwd[s] (n,3)."""
    for s in sides:
        th, ca, fo, to = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); hip = root + np.einsum('nij,j->ni', R[:, ix['B_Pelvis']], loc[th]); a, b = np.linalg.norm(loc[ca]), np.linalg.norm(loc[fo]); v = tgt[s] - hip; l = np.linalg.norm(v, axis=1); lim = (a + b) * .9985; STRETCH.append(float((l - lim).max())); u = v / l[:, None]; l = np.minimum(l, lim); z = unit(fwd[s] - (fwd[s] * u).sum(1)[:, None] * u); c = (a * a + l * l - b * b) / (2 * a * l); sn = np.sqrt(1 - c * c); kn = u * (a * c)[:, None] + z * (a * sn)[:, None]; an = u * l[:, None]
        for j, q in ((th, kn), (ca, an - kn)): x = -unit(q); y = unit(np.cross(z, x)); R[:, j] = np.stack([x, y, np.cross(x, y)], -1)
        R[:, fo] = foot[s]; R[:, to] = foot[s] @ BR[fo].T @ BR[to]
    return R
STRETCH = []
def ankles(R, root): p = fk(R, root); return {s: p[:, ix[f'B_{s}_Foot']] for s in 'LR'}, {s: R[:, ix[f'B_{s}_Foot']].copy() for s in 'LR'}, {s: R[:, ix[f'B_{s}_Thigh']][:, :, 2].copy() for s in 'LR'}
def blend(R, R0, w):
    w = np.broadcast_to(w, len(R)); o = R.copy()
    for j in range(NJ):
        if np.abs(R[:, j]).sum() < 1e-9: continue
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.broadcast_to(R0[j] if R0.ndim == 3 else R0[:, j], (len(R), 3, 3))); o[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return o
# ---- hanging parts
CAPS = {'Pony': [('B_Spine', 'B_Spine1', .145), ('B_Spine1', 'B_Neck', .115), ('B_Neck', 'B_Head', .085), ('B_L_Clavicle', 'B_L_UpperArm', .10), ('B_R_Clavicle', 'B_R_UpperArm', .10)], 'RibbonEnd': [('B_Spine1', 'B_Neck', .115), ('B_Neck', 'B_Head', .085), ('B_L_Clavicle', 'B_L_UpperArm', .06), ('B_R_Clavicle', 'B_R_UpperArm', .06)], 'Sleeve': [('B_Pelvis', 'B_Spine1', .178), ('B_L_Thigh', 'B_R_Thigh', .138), ('B_L_Thigh', 'B_L_Calf', .108), ('B_R_Thigh', 'B_R_Calf', .108)]}
BEND = {'Pony': (55, 40), 'RibbonEnd': (75, 50), 'SleeveL': (62, 30), 'SleeveR': (62, 30)}      # most a piece turns against the one above, degrees
def limit(d, r, a):
    """Direction d at most a degrees from r."""
    c = d @ r; m = math.cos(math.radians(a))
    if c >= m: return d
    o = d - r * c; l = np.linalg.norm(o); return r * m + (o / l if l > 1e-6 else o) * math.sqrt(1 - m * m)
def hang(R, p, pre, loop):
    ids = [i for i, n in enumerate(NM) if n.startswith(pre)]; pi = par[ids[0]]; sl = pre.startswith('Sleeve'); caps = CAPS['Sleeve' if sl else pre]; end = {'Pony': .16, 'RibbonEnd': .13}.get(pre, .10); L = [np.linalg.norm(loc[i]) for i in ids[1:]] + [end]; n = len(R); S = 5; dt = 1 / 30 / S; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); rest = R[:, pi] @ BR[pi].T; an = p[:, ids[0]]; dirs0 = [-BR[i][:, 0] for i in ids]
    x = np.array([an[0]] + [an[0] + sum(rest[0] @ dirs0[q] * L[q] for q in range(k + 1)) for k in range(len(ids))]); xo = x.copy(); TR = np.zeros((n, len(ids) + 1, 3)); drag = {'Pony': .93, 'RibbonEnd': .90}.get(pre, .86); stiff = {'Pony': (.030, .016), 'RibbonEnd': (.03, .012)}.get(pre, (.05, .03))
    def step(f0, f1, u, x, xo):
        a = an[f0] * (1 - u) + an[f1] * u; Q = rest[f1]; v = (x - xo) * drag; xn = x + v + np.array([0, 0, -9.8]) * dt * dt; q = a
        for k in range(len(ids)): xn[k + 1] += (q + Q @ dirs0[k] * L[k] - xn[k + 1]) * stiff[0 if k == 0 else 1]; q = xn[k + 1]
        xo = x.copy(); xn[0] = a
        for _ in range(5):
            for k in range(len(ids)): e = unit(xn[k + 1] - xn[k]); e = limit(e, Q @ dirs0[0] if k == 0 else unit(xn[k] - xn[k - 1]), BEND[pre][min(k, 1)]); xn[k + 1] = xn[k] + e * L[k]
            for A, B, r in caps:
                pa = p[f0, ix[A]] * (1 - u) + p[f1, ix[A]] * u; pb = p[f0, ix[B]] * (1 - u) + p[f1, ix[B]] * u; ab = pb - pa
                for k in range(1, len(ids) + 1):
                    s = np.clip((xn[k] - pa) @ ab / (ab @ ab), 0, 1); e = xn[k] - pa - ab * s; l = np.linalg.norm(e)
                    if l < r: xn[k] += e / l * (r - l)
            xn[1:, 2] = np.maximum(xn[1:, 2], .045 if pre == 'Pony' else .02)
        return xn, xo
    for _ in range(120 * S): x, xo = step(order[0], order[0], 0, x, xo)
    for c, f in enumerate(order):
        if c:
            a = order[c - 1]
            for s in range(S): x, xo = step(a, f if not (loop and f == 0) else n - 1, (s + 1) / S, x, xo) if not (loop and f == 0) else step(a, n - 1, (s + 1) / S, x, xo)
        TR[f] = x - x[0]
    TR = gf(TR[:-1], 1.2, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(TR, 1.0, axis=0, mode='nearest')
    for f in range(n):
        pr = rest[f]
        for k, i in enumerate(ids): bx = pr @ BR[i]; q, _ = Ro.align_vectors([unit(TR[f, k + 1] - TR[f, k])], [-bx[:, 0]]); m = q.as_matrix() @ bx; R[f, i] = m; pr = m @ BR[i].T      # least turn from the piece above
    return R
COV = {'Sleeve': ('Trousers', 'Sash', 'Blouse', 'Vest', 'Trim', 'Hem', 'Boot'), 'Pony': ('Vest', 'Trim', 'Collar', 'Skin', 'Sleeve', 'Blouse', 'Hair'), 'RibbonEnd': ('Vest', 'Trim', 'Collar', 'Skin', 'Sleeve')}
BCP = np.array([(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.45, .1, .45), (.1, .45, .45)])
def lift_off(R, root, pre, loop, gap=.004, turns=24):
    """What hangs is turned about its root until the real mesh clears the real clothes; the correction is smooth over time."""
    from scipy.spatial import cKDTree
    ids = [i for i, n in enumerate(NM) if n.startswith(pre)]; me_ = np.nonzero(W[:, ids].sum(1) > .5)[0]; own = set(part[me_].tolist()); fam = COV['Sleeve' if pre.startswith('Sleeve') else pre]; far_ = W[:, ids].sum(1) < .02
    ok = np.isin(part, [i for i, n in enumerate(PARTS) if n.split('.')[0].split('_')[0] in fam and i not in own]) & far_
    if pre == 'Pony': ok &= ~(np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Skin', 'Hair')]) & (V[:, 2] > 1.485)); me_ = me_[V[me_, 2] < 1.500]      # its free length clears nape and hair too, the root sits on the head
    F_ = FF[ok[FF].all(1)]; hv, hf = np.unique(F_, return_inverse=True); hf = hf.reshape(-1, 3); n = len(R); tot = np.zeros((n, 3)); first = last = 0; base = R[:, ids].copy(); pi = ids[0]
    for it in range(turns):
        p = fk(R, root); XB, XH = skin(R, p, hv), skin(R, p, me_); add = np.zeros((n, 3)); worst = 0
        for f in range(n):
            T_ = XB[f][hf]; nr = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); c = np.einsum('kj,tjx->tkx', BCP, T_).reshape(-1, 3); d, i = cKDTree(c).query(XH[f], distance_upper_bound=.07); k = np.isfinite(d)
            lowz = XH[f][:, 2] < gap; q = np.r_[np.nonzero(k)[0], np.nonzero(lowz)[0]]
            if not len(q): continue
            m = nr[i[k] // len(BCP)]; s = ((XH[f][k] - c[i[k]]) * m).sum(1); e = gap - s; e[np.abs(s) < .45 * d[k]] = 0; m = np.r_[m, np.tile([0., 0., 1.], (int(lowz.sum()), 1))]; e = np.r_[e, gap - XH[f][lowz, 2]]; bad = e > .001      # the floor counts as cloth
            if not bad.any(): continue
            j = e.argmax(); worst = max(worst, e[j]); w = np.where(bad, e, 0); dr = unit((m * w[:, None]).sum(0)); r = XH[f][q[j]] - p[f, pi]; ax = np.cross(r, dr); l = np.linalg.norm(ax)
            if l > .02: add[f] = ax / l * min(.14, e[j] / l)
        if it == 0: first = worst
        last = worst
        if worst < .0015: break
        add = gf(np.r_[add[:-1], add[:-1], add[:-1]] if loop else add, 1.3, axis=0, mode='wrap' if loop else 'nearest'); add = np.r_[add[n - 1:2 * n - 2], add[n - 1:n]] if loop else add; tot += add * 1.25; a = np.linalg.norm(tot, axis=1)[:, None]; tot *= np.minimum(1, 1.0 / np.maximum(a, 1e-9)); R[:, ids] = np.einsum('nij,nkjl->nkil', Ro.from_rotvec(tot).as_matrix(), base)
    print('   lift off', pre, 'from', round(first * 1000), 'to', round(last * 1000), 'mm, turned', round(math.degrees(np.linalg.norm(tot, axis=1).max())), 'deg'); return R
CL, INFO = {}, {}
JOBS = []
def put(name, R, root, loop=False): JOBS.append((name, R.copy(), root.copy(), loop, dict(ROLL)))
def finish(job):
    """Hair, ribbon and sleeves of one clip; the clips are independent and run side by side."""
    name, R, root, loop, roll_ = job
    print(name)
    for q in ('Pony', 'RibbonEnd', 'SleeveL', 'SleeveR'): R = lift_off(hang(R, fk(R, root), q, loop), root, q, loop)
    if loop: R[-1] = R[0]
    p = fk(R, root); s = skin(R, p); z = s[..., 2]; st = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000
    return name, R, p, {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis/chest/head/RH/LH': st.max(0).round().astype(int).tolist(), 'roll': roll_}
def keep(r): CL[r[0] + '|R'], CL[r[0] + '|p'], INFO[r[0]] = r[1], r[2], r[3]
# ---- standing: KIRA's hold, weight on the right leg, breathing and a slow shift layered on planted feet
def standing(T=4.0):
    n = round(T * 30) + 1; t = np.linspace(0, T, n); D, _, _ = donor('KIRA', SRC['stand']); R = np.repeat(D[:1], n, 0); a = 2 * math.pi * t / T; br, sh = np.sin(2 * a), np.sin(a + .6)
    R[:, ix['B_Pelvis']] = mul(rv(Y, .050 + .010 * sh), rv(Z, .10 + .012 * sh)) @ BR[ix['B_Pelvis']]; R[:, ix['B_Spine']] = mul(mul(rv(X, .012 * br), rv(Y, -.012 - .008 * sh)), rv(Z, .05 + .004 * sh)) @ BR[ix['B_Spine']]; R[:, ix['B_Spine1']] = mul(mul(rv(X, .035 - .017 * br), rv(Y, -.030 - .006 * sh)), rv(Z, .02)) @ BR[ix['B_Spine1']]
    R[:, ix['B_Neck']] = mul(rv(X, .04 + .006 * br), rv(Z, -.03 + .01 * sh)) @ BR[ix['B_Neck']]; R[:, ix['B_Head']] = mul(mul(rv(X, .02 + .008 * np.sin(a + 2)), rv(Y, .035 - .008 * sh)), rv(Z, -.06 + .035 * np.sin(a))) @ BR[ix['B_Head']]
    R = arm(R, 'R', fwd=.012 * br + .02, out=.17 + .010 * br, turn=.06); R = arm(R, 'L', fwd=-.02 - .008 * br, out=.19 + .012 * br); R = bend_elbow(R, 'R', .0)
    for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = mul(rv(Y, -k * .014 * br), R[:, ix[f'B_{s}_Clavicle']])
    root = np.c_[-.018 - .007 * sh, -.004 + .003 * br, np.full(n, Bp[0][2] - .012)] ; root[:, 2] += .0015 * br
    for s, k, x, y, yaw in (('L', 1, .150, -.055, .30), ('R', -1, -.128, .035, .20)):
        f = ix[f'B_{s}_Foot']; q = rv(Z, k * yaw - .0)[0]; FT[s] = np.repeat((q @ BR[f])[None], n, 0); AK[s] = np.repeat(np.array([[x, y, Bp[f][2]]]), n, 0); FW[s] = np.repeat((q @ np.array([0, -1., 0]))[None], n, 0)
    R = legs(R, root, AK, FT, FW); R = left_hand(R, .8, 25); R = grip(R, CARRY); return twists(R), root
FT, AK, FW = {}, {}, {}; R, root = standing(); z0 = skin(R, fk(R, root), SOLE)[..., 2].min(); AK = {s: a - [0, 0, z0] for s, a in AK.items()}; root[:, 2] -= z0; R = twists(legs(R, root, AK, FT, FW)); put('Standing', R, root, True); keep(finish(JOBS.pop())); S0, s0 = CL['Standing|R'][0].copy(), CL['Standing|p'][0, 0].copy(); print('sole at', round(z0 * 1000, 1), 'mm; leg stretch', round(max(STRETCH), 4)); A0 = {s: a[0] for s, a in AK.items()}; F0 = {s: f[0] for s, f in FT.items()}; K0 = {s: f[0] for s, f in FW.items()}
UP = [ix[x] for x in NM if x.startswith(('B_Spine', 'B_Neck', 'B_Head')) or 'Clavicle' in x or 'UpperArm' == x[4:] or 'Forearm' == x[4:] or 'Hand' == x[4:]]
def once(rig, clip, warp=None, dur=None, ein=.12, eout=.22, share=.8, pel=.8, out=True):
    """Donor's upper body blended in and out of the standing pose; the pelvis moves by a share of the donor's; both feet stay where they stand."""
    D, q, t = donor(rig, clip, warp, dur=dur); n = len(t); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; pi = ix['B_Pelvis']; R = blend(D, S0, w)
    d = Ro.from_matrix(D[:, pi] @ D[0, pi].T).as_rotvec() * pel * (1 - w)[:, None]; R[:, pi] = Ro.from_rotvec(d).as_matrix() @ S0[pi]; root = s0 + (q - q[0]) * share * (1 - w)[:, None]; return R, root, t, w, D
def reach(R, root):
    """The pelvis goes no further than both planted legs allow."""
    r = root.copy(); a, b = np.linalg.norm(loc[ix['B_L_Calf']]), np.linalg.norm(loc[ix['B_L_Foot']]); m = (a + b) * .992
    for _ in range(40):
        for s in 'LR': v = r + np.einsum('nij,j->ni', R[:, ix['B_Pelvis']], loc[ix[f'B_{s}_Thigh']]) - A0[s]; l = np.linalg.norm(v, axis=1); r -= v / l[:, None] * np.maximum(0, l - m)[:, None] * .7
    d = r - root; d = gf(d, 1.2, axis=0, mode='nearest') if len(d) > 4 else d; return root + d * 1.08
def stepping(R, root, t, step, lifts, fwd):
    """Feet that leave their places: step[s] = [(time, forward m)], lifts[s] = [(time, heel lift radians, sole height m)], fwd = the pelvis forward (time, m); the ball of the foot stays down while the heel is up."""
    n = len(t); smooth_ = lambda k, c: (lambda x: gf(x, 1.0, mode='nearest'))(np.interp(t, [q[0] for q in k], [q[c] for q in k])); A, F, K = {}, {}, {}; root = root.copy(); root[:, 1] -= smooth_(fwd, 1)
    for s in 'LR':
        f = ix[f'B_{s}_Foot']; toe = F0[s] @ BR[f].T @ (Bp[ix[f'B_{s}_Toe0']] - Bp[f]); d = np.zeros((n, 3)); d[:, 1] = -smooth_(step.get(s, [(0, 0)]), 1); L = lifts.get(s, [(0, 0, 0)]); a, up = smooth_(L, 1), smooth_(L, 2); ax = unit(np.cross(toe * [1, 1, 0], Z)); q = Ro.from_rotvec(np.outer(-a, ax)).as_matrix(); d[:, 2] += up; ball = toe + [0, 0, .0]
        A[s] = A0[s] + ball - np.einsum('nij,j->ni', q, ball) + d; F[s] = q @ F0[s]; K[s] = np.repeat(K0[s][None], n, 0)
    r = root.copy(); m = (np.linalg.norm(loc[ix['B_L_Calf']]) + np.linalg.norm(loc[ix['B_L_Foot']])) * .992
    for _ in range(40):
        for s in 'LR': v = r + np.einsum('nij,j->ni', R[:, ix['B_Pelvis']], loc[ix[f'B_{s}_Thigh']]) - A[s]; l = np.linalg.norm(v, axis=1); r -= v / l[:, None] * np.maximum(0, l - m)[:, None] * .7
    root = root + gf(r - root, 1.2, axis=0, mode='nearest') * 1.08; R = legs(R, root, A, F, K); to = {s: ix[f'B_{s}_Toe0'] for s in 'LR'}
    for s in 'LR': R[:, to[s]] = np.repeat((F0[s] @ BR[ix[f'B_{s}_Foot']].T @ BR[to[s]])[None], n, 0)      # the toes stay flat
    g_ = np.maximum(0, -skin(R, fk(R, root), SOLE)[..., 2].min(1)); print('   step: pelvis forward mm', round(1000 * (root[0, 1] - root[:, 1].min())), 'down', round(1000 * (root[0, 2] - root[:, 2].min())), 'sole under the floor mm', round(1000 * g_.max(), 1)); return R, root
def planted(R, root, sides='LR'): n = len(R); root[:] = reach(R, root) if sides == 'LR' else root; return legs(R, root, {s: np.repeat(A0[s][None], n, 0) for s in 'LR'}, {s: np.repeat(F0[s][None], n, 0) for s in 'LR'}, {s: np.repeat(K0[s][None], n, 0) for s in 'LR'}, sides)
def even_blow(rig, clip, keys, a, b, peak, floor=.30):
    """Retimes the donor between the new times a..b so that the hand's path has one rise and one fall of speed, fastest at `peak`."""
    for _ in range(4):
        R, p, t = donor(rig, clip, keys); q = fk(R, p); h = q[:, ix['B_R_Hand']] - R[:, ix['B_R_Hand']][:, :, 0] * .12; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]; w = (t >= a - 1e-6) & (t <= b + 1e-6); ti = t[w]; sp = floor + np.where(ti < peak, ss(a - .02, peak, ti), 1 - ss(peak, b + .10, ti)); g_ = np.r_[0, np.cumsum((sp[1:] + sp[:-1]) / 2 * np.diff(ti))]; g_ = g_ / g_[-1] * (s[w][-1] - s[w][0]) + s[w][0]; src = np.interp(t, *zip(*keys)); new = np.interp(g_, s[w] + np.arange(w.sum()) * 1e-7, src[w]); k0 = [k for k in keys if k[0] < a - 1e-6]; k1 = [k for k in keys if k[0] > b + 1e-6]; keys = k0 + [(float(x), float(y)) for x, y in zip(ti, new)] + k1
    return keys
def repace(R, root, segs, up=10):
    """New pace, same poses: in each segment (source from, to, new from, to, place of the peak, its share of slow speed) the sickle's tip gets one rise and one fall of speed."""
    n = len(R); ts = np.arange(n) / 30; tu = np.linspace(0, ts[-1], (n - 1) * up + 1); p = fk(R, root); sw = ix['Sword']; tp = np.einsum('nij,j->ni', R[:, sw], BL[TIP]) + p[:, sw]; tp = np.stack([np.interp(tu, ts, gf(tp[:, c], .8, mode='nearest')) for c in range(3)], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tp, axis=0), axis=1) + .25 / 30 / up)]
    m = round(segs[-1][3] * 30) + 1; tn = np.arange(m) / 30; src = np.zeros(m)
    for a, b, a2, b2, q, fl in segs:
        u = np.linspace(0, 1, 400); v = fl + (1 - fl) * np.where(u < q, ss(0, q, u), 1 - ss(q, 1, u)); g_ = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; g_ /= g_[-1]; w = (tn >= a2 - 1e-9) & (tn <= b2 + 1e-9); sa, sb = np.interp([a, b], tu, s); src[w] = np.interp(sa + (sb - sa) * np.interp((tn[w] - a2) / (b2 - a2), u, g_), s, tu)
    o = np.zeros((m, NJ, 3, 3))
    for j in range(NJ): o[:, j] = Slerp(ts, Ro.from_matrix(R[:, j]))(np.clip(src, 0, ts[-1])).as_matrix()
    return o, np.stack([np.interp(src, ts, root[:, c]) for c in range(3)], 1), tn
# ---- the roll of the sickle over a whole clip
BODY = [('B_Pelvis', 'B_Spine1', .155), ('B_Spine1', 'B_Neck', .125), ('B_Neck', 'B_Head', .10), ('B_Head', 'B_Head', .135), ('B_L_UpperArm', 'B_L_Forearm', .065), ('B_L_Forearm', 'B_L_Hand', .075), ('B_L_Thigh', 'B_L_Calf', .10), ('B_R_Thigh', 'B_R_Calf', .10), ('B_L_Calf', 'B_L_Foot', .08), ('B_R_Calf', 'B_R_Foot', .08), ('B_R_UpperArm', 'B_R_Forearm', .070)]
def roll(R, root, t, tip, blow=None, start=CARRY, end=CARRY, smooth=.30, step=20, edge=60.0, want=None, sig=1.4, floor=True):
    """Handle direction for every frame: the forearm's roll found over the whole clip (Viterbi). It keeps the sickle out of the body and the floor,
    leads with the edge round the blow and turns as little as it can. tip: wrist tip per frame, sin of the angle towards the forearm."""
    n = len(R); R = grip(R, start); p = fk(R, root); e = R[:, ix['B_R_Forearm']][:, :, 0]; ref = np.zeros((n, 3)); ref[0] = unit(start - (start @ e[0]) * e[0])
    for f in range(1, n): q, _ = Ro.align_vectors([e[f]], [e[f - 1]]); a = np.cross(e[f - 1], e[f]); l = np.linalg.norm(a); ang = math.atan2(l, e[f - 1] @ e[f]); m = Ro.from_rotvec(a / l * ang).as_matrix() if l > 1e-9 else np.eye(3); v = m @ ref[f - 1]; ref[f] = unit(v - (v @ e[f]) * e[f])
    side = np.cross(e, ref); G = np.radians(np.arange(-200, 201, 4.0)); C = np.zeros((n, len(G))); T = np.broadcast_to(tip, n); ca, sa = np.sqrt(1 - T ** 2), T
    c0 = np.empty((n, len(G), len(BL), 3)); AX = np.empty((n, len(G), 3, 3)); h = ix['B_R_Hand']; sw = ix['Sword']
    for k, a in enumerate(G):
        pr = math.cos(a) * ref + math.sin(a) * side; y = ca[:, None] * pr + sa[:, None] * e; x = ca[:, None] * e - sa[:, None] * pr; H = np.stack([x, y, np.cross(x, y)], -1); Sw = H @ BR[h].T @ BR[sw]; AX[:, k] = Sw; c0[:, k] = np.einsum('nij,kj->nki', Sw, BL) + (p[:, h] + np.einsum('nij,j->ni', H, loc[sw]))[:, None]
    for a_, b_, r in BODY:
        A, B = p[:, ix[a_]], p[:, ix[b_]]
        if a_ == b_: A = A + R[:, ix[a_]] @ np.array([-.02, 0, .02]); B = A - R[:, ix[a_]][:, :, 0] * .10
        ab = (B - A)[:, None, None]; q = c0 - A[:, None, None]; u = np.clip((q * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-9), 0, 1); dd = np.linalg.norm(q - ab * u[..., None], axis=-1); rr = r + .02; C += 9e3 * np.maximum(0, rr - (dd[..., 1:12] if a_ == 'B_R_UpperArm' else dd)).max(-1) + 900 * (np.maximum(0, rr - dd).max(-1) > .02)
    U_ = R[:, ix['B_R_UpperArm']][:, :, 0]; nu = U_ - (U_ * e).sum(1)[:, None] * e; bent_ = np.linalg.norm(nu, axis=1); nu = unit(nu); y_ = AX[..., 1] - np.einsum('nkj,nj->nk', AX[..., 1], e)[..., None] * e[:, None]; y_ = unit(y_); ro = np.degrees(np.arctan2(np.einsum('nkj,nj->nk', np.cross(nu[:, None], y_), e), np.einsum('nj,nkj->nk', nu, y_))); C += (np.minimum(1, bent_ / .35)[:, None]) * 60 * (np.maximum(0, np.abs(ro) - 85) / 20) ** 2      # a forearm rolls about 85 degrees either way from thumb-up
    if floor: C += 4e4 * np.maximum(0, .02 - c0[..., 2]).max(-1)
    if blow:
        vel = np.gradient(c0[:, :, TIP], axis=0) * 30; sp = np.linalg.norm(vel, axis=-1) + 1e-6; vn = vel / sp[..., None]; F, Tt, N = AX[..., 0], AX[..., 1], AX[..., 2]; win = np.exp(-((t - blow) / .13) ** 2)[:, None]; C += edge * win * ((vn * N).sum(-1) ** 2 + 1.6 * np.maximum(0, .35 - ((F - Tt) * vn).sum(-1) / math.sqrt(2)) ** 2)
    if want is not None:                                   # soft wish for a direction: (n,3) with weights in its length
        l = np.linalg.norm(want, axis=1); C += (l[:, None] * (1 - np.einsum('nkj,nj->nk', AX[..., 1], unit(want))) * 8)
    dg = np.degrees(G); C[0] += 1e4 * np.abs(dg)
    if end is not None: pr = unit(end - (e[-1] @ end) * e[-1]); r1 = math.degrees(math.atan2(np.cross(ref[-1], pr) @ e[-1], ref[-1] @ pr)); q = np.abs((dg - r1 + 180) % 360 - 180); C[-1] += 1e4 * q; C[-2] += 40 * q
    D = (dg[:, None] - dg[None]) ** 2 * smooth * .1 + 1e4 * (np.abs(dg[:, None] - dg[None]) > step); J = C[0].copy(); back = []
    for f in range(1, n): m = J[None] + D; back.append(m.argmin(1)); J = m.min(1) + C[f]
    k = [int(J.argmin())]; [k.append(int(b[k[-1]])) for b in back[::-1]]; k = k[::-1]; r = dg[k]
    if end is not None: r[-1] = r1 + 360 * round((r[-1] - r1) / 360)
    r0, rl = r[0], r[-1]; r = gf(r, sig, mode='nearest'); q = ss(0, 4, np.arange(n)); r = r0 * (1 - q) + r * q; q = ss(n - 1, n - 5, np.arange(n)); r = rl * (1 - q) + r * q
    print('   roll', r.round().astype(int).tolist()); a = np.radians(r)[:, None]; pr = np.cos(a) * ref + np.sin(a) * side; y = ca[:, None] * pr + sa[:, None] * e; x = ca[:, None] * e - sa[:, None] * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); return R
def tips(t, keys): e = S0[ix['B_R_Forearm']][:, 0]; c = float(soft(CARRY @ e, -.52, .36)); return gf(np.interp(t, *zip(*[(a, c if b is None else b) for a, b in keys])), 1.3, mode='nearest') * 1.0
def seal(R, root):                                         # first and last frame are the standing pose itself
    return R, root
# ---- the sickle slash: LoMM goblin's swing from behind the right shoulder across the front, down to her left hip
ATT_BLOW = .733; ATT_SEG = [(0, .42, 0, .50, .5, .12), (.42, .97, .50, 1.07, .72, .10), (.97, 1.60, 1.07, 1.733, .4, .10)]
def attack():
    keys = even_blow('GOBLIN', SRC['attack'], [(0, 0), (.36, .20), (.50, .27), (.62, .37), (.80, .57), (.96, .72), (1.10, .80), (1.60, 1.033)], .50, .96, ATT_BLOW)
    R, root, t, w, D = once('GOBLIN', SRC['attack'], keys, ein=.22, eout=.42, share=.9, pel=.8)
    R = arm(R, 'L', out=-.10 * (1 - w)); R = planted(R, root); R = left_hand(R)
    R = roll(R, root, t, tips(t, [(0, None), (.12, None), (.42, .28), (.56, .20), (.72, -.35), (.95, -.42), (1.25, -.1), (1.45, None), (1.60, None)]), blow=ATT_BLOW, sig=2.0); R, root, t = repace(twists(R), root, ATT_SEG)
    # the weight: her left foot goes a short step ahead and lands before the blow, the right heel comes up as the hip follows, then both go back
    R, root = stepping(R, root, t, {'L': [(0, 0), (.51, 0), (.69, .17), (1.21, .17), (1.42, 0), (2, 0)]}, {'L': [(0, 0, 0), (.44, 0, 0), (.53, .12, .050), (.64, .06, .050), (.73, 0, 0), (1.13, 0, 0), (1.23, .12, .050), (1.38, .06, .050), (1.47, 0, 0), (2, 0, 0)], 'R': [(0, 0, 0), (.60, 0, 0), (.88, .50, 0), (1.08, .50, 0), (1.32, 0, 0), (2, 0, 0)]}, [(0, 0), (.24, -.025), (.46, -.015), (.70, .075), (.90, .125), (1.12, .120), (1.44, .010), (1.6, 0), (2, 0)])
    return twists(R), root, t
print('Attack'); R, root, t = attack(); put('Attack', R, root)
# ---- the kick: right leg from the donor, she stands on the left one
def kick():
    R, root, t, w, D = once('GOBLIN', SRC['kick'], [(0, 0), (.16, .10), (.30, .21), (.42, .327), (.52, .40), (.80, .57), (1.30, 1.0)], ein=.16, eout=.45, share=.55, pel=.75)
    lift = ss(.08, .24, t) * (1 - ss(.52, .82, t)); root[:, 0] += .055 * lift; root[:, 1] += .02 * lift; R = planted(R, root); q = R.copy()
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): i = ix[f'B_R_{x}']; q[:, i] = D[:, i]
    m = blend(R, q, lift)
    for x in ('Thigh', 'Calf', 'Foot', 'Toe0'): i = ix[f'B_R_{x}']; R[:, i] = m[:, i]
    for _ in range(3):                                     # the kicking foot never goes under the floor
        z = gf(np.maximum(0, .004 - skin(R, fk(R, root), SR_)[..., 2].min(1)), .8); a, f, k = ankles(R, root)
        if z.max() < .001: break
        a['R'] = a['R'] + np.outer(z * 1.1, Z); R = legs(R, root, a, f, k, 'R')
    R = left_hand(R); c = np.repeat(CARRY[None], len(R), 0) * 1.2; R = roll(R, root, t, tips(t, [(0, None), (.2, .1), (.9, .1), (1.2, None), (1.3, None)]), want=c); return twists(R), root, t
print('Kick'); R, root, t = kick(); put('Kick', R, root)
# ---- struck: the donor's wince on planted feet
R, root, t, w, D = once('GOBLIN', SRC['hit'], dur=.8, ein=.08, eout=.35, share=.8, pel=.8); R = left_hand(planted(R, root)); print('Hit'); R = roll(R, root, t, tips(t, [(0, None), (.2, .15), (.5, .15), (.8, None)]), want=np.repeat(CARRY[None], len(R), 0) * 1.5); put('Hit', twists(R), root)
# ---- idle
R, root, t, w, D = once('KIRA', SRC['idle'], ein=.45, eout=.55, share=.7, pel=.6); R = arm(R, 'R', out=.20 * (1 - w), turn=-.22 * (1 - w)); R = arm(R, 'L', out=.18 * (1 - w)); R = bend_elbow(R, 'L', -.12 * (1 - w)); R = clear_arm(left_hand(planted(R, root)), root, 'L', env=ss(.0, .8, 1 - w)); print('Fidget'); R = grip(R, unit(CARRY * w[:, None] + np.outer(1 - w, unit(np.array([-.16, -.66, .74]))))); put('Fidget', twists(R), root)
# ---- gaits
def even_steps(R, t):
    """Pelvis and legs averaged with their own mirror image half a cycle later: both steps get the same length."""
    S_ = np.diag([-1., 1, 1]); T = t[-1]; o = R.copy(); th = (t + T / 2) % T
    for a, b in [('B_Pelvis', 'B_Pelvis')] + [(f'B_{s}_{x}', f'B_{q}_{x}') for s, q in ('LR', 'RL') for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]:
        i, j = ix[a], ix[b]; D_ = np.diag(np.sign(np.diag((S_ @ BR[j]).T @ BR[i]))); m = S_ @ Slerp(t, Ro.from_matrix(R[:, j]))(th).as_matrix() @ D_; r = Ro.from_matrix(R[:, i]); o[:, i] = (r * Ro.from_rotvec((r.inv() * Ro.from_matrix(m)).as_rotvec() * .5)).as_matrix()
    return o
def swing(R, s, phase, mid, amp, el0, el1, out):
    """A free arm swings from the shoulder against the leg of its own side: phase +1 = hand in front (degrees); the elbow closes a little on the way forward."""
    u, f, h = ARM[s]; k = 1 if s == 'L' else -1; a = np.radians(mid + amp * phase); e = np.radians(el0 + el1 * phase); o = math.radians(out); n = len(R)
    def way(q, o_): return unit(np.stack([np.full(n, k * math.sin(o_)), -np.sin(q) * math.cos(o_), -np.cos(q) * math.cos(o_)], 1))
    d1, d2 = way(a, o), way(a + e, o * .35); y = -unit(np.cross(d1, d2))
    for j, d in ((u, d1), (f, d2)): R[:, j] = np.stack([-d, y, np.cross(-d, y)], -1)
    R[:, h] = R[:, f] @ BR[f].T @ BR[h]; return R
def gait(name, clip, dur, spread, carry, out, elbow, arms, rise=0.0, step=1, lift=1):
    D, q, t = donor('KIRA', clip, dur=dur); n = len(t); R = D
    R = even_steps(R, t)
    for s, k in (('L', 1), ('R', -1)): R = about(R, [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf')], rv(Y, np.full(n, -k * math.radians(spread))))
    q = q - q[:-1].mean(0); root = np.c_[q[:, 0], q[:, 1], np.zeros(n) + s0[2] + q[:, 2] * lift];
    if step != 1:                                          # a shorter, lower run: the ankles' path scaled about the hips, the feet pitch less
        a, fo, kn = ankles(R, root); lo = min(a[s][:, 2].min() for s in 'LR')
        for s in 'LR':
            hy = root[:, 1]; a[s] = np.c_[a[s][:, 0], hy + (a[s][:, 1] - hy) * step, lo + (a[s][:, 2] - lo) * lift]; o_ = Ro.from_matrix(fo[s]); level = Ro.from_matrix(np.repeat(F0[s][None], n, 0)); fo[s] = (o_ * Ro.from_rotvec((o_.inv() * level).as_rotvec() * (1 - lift))).as_matrix()
        root[:, 2] -= .012; R = legs(R, root, a, fo, kn)
    R = arm(R, 'R', out=out); R = arm(R, 'L', out=out * .8); R = bend_elbow(R, 'R', elbow); ph = -R[:, ix['B_R_Thigh']][:, :, 0] @ np.array([0, -1., 0]) + R[:, ix['B_L_Thigh']][:, :, 0] @ np.array([0, -1., 0]); ph = gf(ph[:-1], 1.5, mode='wrap')[np.r_[0:n - 1, 0]]; ph = ph / np.abs(ph).max(); R = swing(R, 'L', ph, *arms); R = arm(R, 'R', fwd=-ph * math.radians(arms[1]) * .35); R = left_hand(R, .6, 25); R = clear_arm(R, root, 'L', .034, True)
    b = R[:, ix['B_R_Forearm']][:, :, 0]; sw = gf(b[:-1] - b[:-1].mean(0), 1.5, axis=0, mode='wrap')[np.r_[0:n - 1, 0]]; R = grip(R, unit(carry - .35 * sw)); R = twists(R); z = skin(R, fk(R, root), SOLE)[..., 2].min(1)
    if name == 'Walking': root[:, 2] -= gf(z[:-1], 1.3, mode='wrap')[np.r_[0:n - 1, 0]]
    else: root[:, 2] -= np.percentile(z, 8); z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] -= .72 * gf(np.maximum(z, 0)[:-1], 1.2, mode='wrap')[np.r_[0:n - 1, 0]]
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] += gf(np.maximum(0, -z)[:-1], .8, mode='wrap')[np.r_[0:n - 1, 0]] + rise; R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
gait('Walking', SRC['walk'], 1.1, 1.5, unit(np.array([.12, -.62, .78])), .16, .35, (4, 20, 18, 8, 17)); gait('Jog', SRC['run'], .633, 1.5, unit(np.array([.12, -.66, .74])), .20, .15, (-4, 24, 74, 14, 14), .002, .50, .62)
def lay(R, root, s, off, k):
    """The arm comes to rest on the floor: hand at off from the shoulder (its height from the floor), elbow towards the feet."""
    p = fk(R, root); u, f, h = ARM[s]; A = p[:, u]; tg = np.c_[A[:, 0] + off[0], A[:, 1] + off[1], np.full(len(R), off[2])]; a, b = np.linalg.norm(loc[f]), np.linalg.norm(loc[h]); v = tg - A; l = np.minimum(np.linalg.norm(v, axis=1), (a + b) * .985); q = unit(v); z = np.array([0, -1., -.25]); z = unit(z - (q @ z)[:, None] * q); c = (a * a + l * l - b * b) / (2 * a * l); d1 = q * c[:, None] + z * np.sqrt(1 - c * c)[:, None]; E = A + d1 * a; d2 = unit(A + q * l[:, None] - E); y = -unit(np.cross(d1, d2)); o = R.copy()
    for j, d in ((u, d1), (f, d2)): o[:, j] = np.stack([-d, y, np.cross(-d, y)], -1)
    o[:, h] = o[:, f] @ BR[f].T @ BR[h]
    for j in (u, f, h): r = Ro.from_matrix(R[:, j]); o[:, j] = (r * Ro.from_rotvec((r.inv() * Ro.from_matrix(o[:, j])).as_rotvec() * k[:, None])).as_matrix()
    return o
# ---- death: struck off her feet backwards
def death():
    D, q, t = donor('GOBLIN', SRC['death'], dur=1.5); w = 1 - ss(0, .16, t); R = blend(D, S0, w); pi = ix['B_Pelvis']; root = s0 + (q - q[0]) * [1, 1, 1]; R = left_hand(R); R = twists(grip(R, CARRY)); n = len(t); body = ~np.isin(part, [PARTS.index(x) for x in PARTS if x.startswith(('Sleeve', 'Tail', 'Ribbon_end'))])
    z = skin(R, fk(R, root), body)[..., 2].min(1); k = ss(.70, 1.1, t); root[:, 2] -= gf(np.where(z < .0, z, 0), 1.0); z = skin(R, fk(R, root), body)[..., 2].min(1); root[:, 2] -= gf(z, 1.2, mode='nearest') * np.maximum(k, .92); z = skin(R, fk(R, root), body)[..., 2].min(1); root[:, 2] += np.maximum(0, .001 - z)
    k = ss(.55, 1.15, t); kh = ss(.30, .72, t); R[:, [ix['B_Head'], ix['B_Neck']]] = np.stack([rv(X, .45 * kh) @ rv(Y, -.95 * kh) @ R[:, ix['B_Head']], rv(X, .28 * kh) @ rv(Y, -.35 * kh) @ R[:, ix['B_Neck']]], 1)      # the head rolls to one side, the tail lies beside it
    for _ in range(2):
        R = lay(R, root, 'R', np.array([-.40, .02, .045]), k); R = lay(R, root, 'L', np.array([.36, -.20, .040]), k); z = skin(R, fk(R, root), body)[..., 2].min(1); root[:, 2] += gf(np.maximum(0, .001 - z), .8)
    trunk = np.isin(part, [i for i, n_ in enumerate(PARTS) if n_ in ('Vest', 'Trim', 'Sash', 'Trousers', 'Blouse')]); k2 = ss(.80, 1.15, t); z = skin(R, fk(R, root), trunk)[..., 2].min(1); root[:, 2] -= gf(z - .001, 1.0, mode='nearest') * k2      # her back lies on the floor, not on the hands
    R = lay(R, root, 'R', np.array([-.40, .02, .046]), k); R = lay(R, root, 'L', np.array([.36, -.20, .048]), k)
    for s, sm in (('L', SL_), ('R', SR_)):                 # and the heels too
        for q_ in range(6):
            z = skin(R, fk(R, root), sm)[..., 2].min(1); a = (z - .002) / .84; a = np.clip(a, 0, .2) * ss(1.10, 1.40, t) if q_ < 2 else np.minimum(a, 0); a = gf(a, 1.0 if q_ < 5 else .4, mode='nearest') * (1.3 if q_ > 1 else 1); R = about(R, [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')], rv(X, a))
    z = skin(R, fk(R, root), body)[..., 2].min(1); root[:, 2] += gf(np.maximum(0, .001 - z), .8, mode='nearest'); R = left_hand(R); R = roll(R, root, t, tips(t, [(0, None), (.4, .1), (.9, .0), (1.5, .0)]), start=CARRY, end=unit(np.array([-.12, 1., .02])), smooth=.5); return twists(R), root, t
print('Death'); R, root, t = death(); put('Death', R, root); n = 31
from multiprocessing import get_context
with get_context('fork').Pool(6) as po: [keep(r) for r in po.imap_unordered(finish, JOBS, 1)]
CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
# ---- measurements
for c in ('Walking', 'Jog'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = []; lim = .012 if c == 'Walking' else .03
    for sd in (1, -1): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < lim) & (lo[1:] < lim); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((float(k.mean().round(2)), float(np.median(vy[k]).round(3)) if k.any() else None))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * (len(s) - 1) / 30, 3)
for c in ('Standing', 'Attack', 'Kick', 'Hit', 'Fidget'):
    s = skin(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')): i = np.nonzero((V[SOLE][:, 0] * sd > 0) & (V[SOLE][:, 2] < .05))[0]; q = s[:, i]; low = q[..., 2].min(1) < .010; m = q.mean(1)[:, :2]; o[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(m, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    INFO[c]['foot down share, slide mm'] = o
S = CL['Attack|R'][:, ix['Sword']]; q = CL['Attack|p'][:, ix['Sword']]; tp = np.einsum('nij,j->ni', S, BL[TIP]) + q; v = np.gradient(tp, axis=0) * 30; sp = np.linalg.norm(v, axis=1); vn = v / np.maximum(sp, 1e-6)[:, None]; print('ATTACK tip speed', sp.round(1).tolist()); print('   out of the blade plane', (vn * S[:, :, 2]).sum(1).round(2).tolist()); print('   edge side', ((S[:, :, 0] - S[:, :, 1]) * vn).sum(1).__truediv__(2 ** .5).round(2).tolist()); print('   tip z', tp[:, 2].round(2).tolist(), 'peak frame', int(sp.argmax()), round(sp.argmax() / 30, 3))
print('leg stretch max', round(max(STRETCH), 4)); np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]
