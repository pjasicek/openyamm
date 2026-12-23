"""Step 2d: the clips. Donor world rotations on our joints (same Biped axes), hands solved from the forearm, finger curl set per clip, planted
feet held by leg IK, vest skirt and cord ends simulated. Reads work/rig.npz and donor_*.npz, writes work/clips.npz (30 fps world matrices per
joint) and prints the measurements. gltf_venv.  Args: [clip ...] to redo some only."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
V, W = g['v'], g['w']; PT = np.array([str(x) for x in g['parts']])[g['part']]; loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
DC = json.loads((P / 'work/donor_clips.json').read_text())      # which library clip plays which role (git-ignored: names of library clips stay out of git)
D = {k: np.load(P / f'work/donor_{r}.npz') for k, r in DC['rigs'].items()}; DN = {r: [str(x) for x in d['names']] for r, d in D.items()}
TRUNK = {'P': {}, 'G': {'Bip01 Spine': 'Bip01 Pelvis', 'Bip01 Spine1': 'Bip01 Spine', 'Bip01 Spine2': 'Bip01 Spine1', 'Bip01 Spine3': 'Bip01 Spine2'}}; TRUNK['B'] = TRUNK['G']
STAND = {k: DC['clips'][k + '_stand'][1] for k in DC['rigs']}
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True); rv = lambda v: Ro.from_rotvec(v).as_matrix(); rx = lambda a: rv(np.outer(np.atleast_1d(a), (1, 0, 0)))
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; u = V[sel]; n = len(R); M = (w @ np.concatenate([A.reshape(n, NJ, 9), t], 2).transpose(1, 0, 2).reshape(NJ, -1)).reshape(len(w), n, 12); return (np.einsum('vnab,vb->vna', M[..., :9].reshape(len(w), n, 3, 3), u) + M[..., 9:]).transpose(1, 0, 2)
SOLE = np.array([n.startswith('Boot') and 'cuff' not in n for n in PT]); LEG = {s: np.linalg.norm(Bp[ix[f'B_{s}_Thigh']] - Bp[ix[f'B_{s}_Calf']]) + np.linalg.norm(Bp[ix[f'B_{s}_Calf']] - Bp[ix[f'B_{s}_Foot']]) for s in 'LR'}
def soft(R, sig, wrap=False):
    A = gf(R[:-1] if wrap else R, sig, axis=0, mode='wrap' if wrap else 'nearest'); u, _, v = np.linalg.svd(A); q = u @ v; return np.concatenate([q, q[:1]]) if wrap else q
def donor(rig, name, warp=None, close=0, dur=None, sm=0):
    """Donor clip on our joints at 30 fps: rotations of the joints that have a donor, pelvis path in our size. warp: [(new time, donor time), ..]."""
    d, dn = D[rig], DN[rig]; R, p, t = d[name + '|R'], d[name + '|p'], d[name + '|t']; tr = TRUNK[rig]
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    if sm: R = np.stack([soft(R[:, q], sm) for q in range(R.shape[1])], 1); p = gf(p, sm, axis=0, mode='nearest')
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); src = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: src = gf(src, 1.0, mode='nearest'); src[0], src[-1] = warp[0][1], warp[-1][1]
    src = np.clip(src, 0, t[-1]); O = np.zeros((n, NJ, 3, 3)); O[:] = np.eye(3)
    for i, k in enumerate(g['donor']):
        k = str(k); k = tr.get(k, k)
        if k: O[:, i] = Slerp(t, Ro.from_matrix(R[:, dn.index(k)]))(src).as_matrix()
    sp = d[STAND[rig] + '|p'][0]; q = lambda a: dn.index(a); K = np.mean([LEG[s] / (np.linalg.norm(sp[q(f'Bip01 {s} Thigh')] - sp[q(f'Bip01 {s} Calf')]) + np.linalg.norm(sp[q(f'Bip01 {s} Calf')] - sp[q(f'Bip01 {s} Foot')])) for s in 'LR'])
    h = q('Bip01 L Thigh'), q('Bip01 R Thigh'); mid = p[:, h].mean(1); root = np.stack([np.interp(src, t, mid[:, c]) for c in range(3)], 1) * K; m0 = (Bp[ix['B_L_Thigh']] + Bp[ix['B_R_Thigh']]) / 2 - Bp[0]
    return O, root - np.einsum('nij,j->ni', O[:, 0] @ BR[0].T, m0), tn
FING = [[f'Finger{i}{z}' for z in (1, 2, 3)] for i in range(1, 6)]
FIST = {2: (62, 88, 52), 3: (66, 90, 54), 4: (70, 90, 54), 5: (74, 88, 52)}; REST = {2: (10, 16, 8), 3: (13, 19, 10), 4: (15, 21, 11), 5: (16, 20, 11)}
OPEN_ = {i: tuple(-.7 * a for a in REST[i]) for i in REST}                                    # opened hand, as changes against the rest pose
WIDE = .0176
def fingers(R, s, curl, spread=0):
    """curl 0: the modelled relaxed hand, 1: a closed fist with the thumb across, -1: open."""
    h = ix[f'B_{s}_Hand']; k = 1 if s == 'L' else -1; Q = R[:, h] @ BR[h].T; curl = np.broadcast_to(curl, len(R)); T = BR[h][:, 1] * -k; palm = BR[h][:, 2]; along = -BR[h][:, 0]; sg = 1 if np.cross(T, along) @ palm > 0 else -1
    K_ = {i: float((Bp[ix[f'B_{s}_Finger{i}1']] - Bp[h]) @ T) for i in (2, 3, 4, 5)}; mid_ = K_[3] * .55 + K_[4] * .45; pn = np.cross(along, T); c_ = np.clip(curl, 0, 1)
    for i in (2, 3, 4, 5):                                 # a closing hand brings its fingers together until they touch (WIDE apart), side by side again at the tips
        d_ = -BR[ix[f'B_{s}_Finger{i}1']][:, 0]; fan = math.atan2(d_ @ T, d_ @ along); goal = mid_ + {2: 1.42, 3: .48, 4: -.48, 5: -1.42}[i] * WIDE; dl = math.asin(np.clip((goal - K_[i]) / float(np.linalg.norm(Bp[ix[f'B_{s}_Finger{i}2']] - Bp[ix[f'B_{s}_Finger{i}1']])), -.45, .45)); q = Q
        for z in (1, 2, 3):
            j = ix[f'B_{s}_Finger{i}{z}']; a = np.where(curl > 0, curl * (FIST[i][z - 1] - REST[i][z - 1]), -curl * OPEN_[i][z - 1]); q = q @ rv(np.outer(np.radians(a) * sg, T)); q = q @ rv(np.outer(c_ * (dl - fan), pn)) if z == 1 else q @ rv(np.outer(c_ * .77 * dl, pn)) if z == 3 else q; R[:, j] = q @ BR[j]
    q = Q
    for z in (1, 2, 3): j = ix[f'B_{s}_Finger1{z}']; q = q @ rv(np.outer(np.clip(curl, 0, 1), THUMB[s][z - 1])); R[:, j] = q @ BR[j]
def solve_thumb(s):
    """Turns of the three thumb joints (rest-pose axes) that lay the closed thumb over the middle bones of the first two fingers."""
    global THUMB; h = ix[f'B_{s}_Hand']; R = np.array([BR.copy()]); fingers(R, s, 1.0); p = fk(R, Bp[0][None])[0]; pal = BR[h][:, 2]
    A = lambda i, z: p[ix[f'B_{s}_Finger{i}{z}']]; mid = (A(2, 2) + A(2, 3)) / 2; mid3 = (A(3, 2) + A(3, 3)) / 2; out_ = unit(mid - (A(2, 1) + A(3, 1)) / 2 - 0 * pal); n_ = unit(pal * .85 - BR[h][:, 0] * -.35); goal = mid * .45 + mid3 * .55 + n_ * .0185; gm = A(2, 2) * .3 + mid * .7 + n_ * .017
    from scipy.optimize import minimize
    J = [ix[f'B_{s}_Finger1{z}'] for z in (1, 2, 3)]; tip0 = Bp[J[2]] - BR[J[2]][:, 0] * .026
    def pts(x): q = np.eye(3); o = [Bp[J[0]]]; seg = [Bp[J[1]] - Bp[J[0]], Bp[J[2]] - Bp[J[1]], tip0 - Bp[J[2]]]; [(o.append(o[-1] + (q := q @ Ro.from_rotvec(x[3 * z:3 * z + 3]).as_matrix()) @ seg[z])) for z in range(3)]; return o
    H = [BR[J[z]][:, 1] for z in range(3)]
    def cost(x): o = pts(x); c = 3e4 * ((o[3] - goal) ** 2).sum() + 1e4 * ((o[2] - gm) ** 2).sum() + .06 * (x[:3] ** 2).sum(); return c + sum(1.2 * ((x[3 * z:3 * z + 3] - H[z] * (x[3 * z:3 * z + 3] @ H[z])) ** 2).sum() + .05 * (x[3 * z:3 * z + 3] ** 2).sum() for z in (1, 2)) + sum(8 * max(0, np.linalg.norm(x[3 * z:3 * z + 3]) - 1.0) ** 2 for z in range(3))
    r = min((minimize(cost, x0, method='Powell', options={'maxiter': 6000}) for x0 in (np.zeros(9), np.full(9, .1), np.full(9, -.1))), key=lambda q: q.fun); THUMB[s] = [r.x[:3], r.x[3:6], r.x[6:]]; print('thumb', s, 'miss mm', round(1000 * np.linalg.norm(pts(r.x)[3] - goal), 1), 'turns', [round(math.degrees(np.linalg.norm(x))) for x in THUMB[s]])
THUMB = {s: [np.zeros(3)] * 3 for s in 'LR'}; [solve_thumb(s) for s in 'LR']
ROLL = {}; RREST = {}
for s in 'LR': rel = BR[ix[f'B_{s}_Forearm']].T @ BR[ix[f'B_{s}_Hand']]; RREST[s] = math.atan2(rel[2, 1], rel[1, 1])
def hands(R, pron=0.0, share=.35, flex=(0., 0.), sig=1.2, loop=False, dn0=None):
    """Hands from the forearms: straight on with a little of the donor's own bend, rolled as the donor's hand is (smoothed), plus `pron` (radians, + = palm
    down) per side. The twist joints take the roll."""
    n = len(R); mode = 'wrap' if loop else 'nearest'; ga = lambda x: (gf(x[:-1], sig, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(x, sig, axis=0, mode=mode))
    for s, k, pr in (('L', 1, 0), ('R', -1, 1)):
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); rel = np.einsum('nji,njk->nik', R[:, f], R[:, h]); a = np.unwrap(np.arctan2(rel[:, 2, 1], rel[:, 1, 1])); a -= 2 * math.pi * round((a[0] - RREST[s]) / 2 / math.pi)
        a = RREST[s] + np.clip(ga(a) - RREST[s], -1.35, 1.35); pn = pron[pr] if isinstance(pron, tuple) else pron; a = a + k * np.broadcast_to(pn, n)
        sd = np.clip(ga(rel[:, 1, 0]) * share, -.30, .30); fl = np.clip(ga(rel[:, 2, 0]) * share, -.35, .35) + flex[pr]; x = unit(np.stack([np.ones(n), sd, fl], -1)); y = np.stack([np.zeros(n), np.cos(a), np.sin(a)], -1); y = unit(y - x * (x * y).sum(1)[:, None]); H = np.stack([x, y, np.cross(x, y)], -1); R[:, h] = R[:, f] @ H
        Q = lambda i: R[:, i] @ BR[i].T; tw = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); tw -= 2 * math.pi * round(tw.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(.85 * tw)
        b = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); b -= 2 * math.pi * round(b.mean() / 2 / math.pi); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * b); ROLL[s] = tuple(int(round(math.degrees(q))) for q in (tw.min(), tw.max(), b.min(), b.max()))
    return R
ARM = {s: [ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')] for s in 'LR'}
def swing(R, s, fwd=0, out=0):
    n = len(R); k = 1 if s == 'L' else -1; q = rv(np.c_[-np.broadcast_to(fwd, n), -k * np.broadcast_to(out, n), np.zeros(n)]); R[:, ARM[s]] = np.einsum('nij,nkjl->nkil', q, R[:, ARM[s]]); return R
def straighten(R, s, lim=166):
    """The elbow never locks: its opening stops at lim degrees."""
    u, f, h = ARM[s]; a, b = R[:, u][:, :, 0], R[:, f][:, :, 0]; e = np.arccos(np.clip((a * b).sum(1), -1, 1)); m = math.radians(180 - lim); d = np.maximum(0, m - e) if True else 0; y = R[:, f][:, :, 1]; sg = np.sign((np.cross(a, b) * y).sum(1)); sg[sg == 0] = 1; q = rv(y * (sg * gf(d, 1.0))[:, None]); R[:, [f, h]] = np.einsum('nij,nkjl->nkil', q, R[:, [f, h]]); return R
def legs(R, root, tgt, foot=None, w=1.0, ahead=.25):
    """Two-bone IK: the ankles reach tgt[s] (n,3), knees keep their plane; foot[s] fixed rotations blended in by w."""
    w = np.broadcast_to(w, len(R)); p = fk(R, root)
    for s in 'LR':
        t, c, f, o = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); l1, l2 = np.linalg.norm(loc[c]), np.linalg.norm(loc[f]); A = p[:, t]; T_ = p[:, f] * (1 - w[:, None]) + tgt[s] * w[:, None]; v = T_ - A; L = np.linalg.norm(v, axis=1); Lm = np.minimum(L, (l1 + l2) * .9985); v = v / L[:, None]; kn = p[:, c] - A; kn = unit(kn - v * (kn * v).sum(1)[:, None]); fw = -unit(np.einsum('nij,j->ni', R[:, 0] @ BR[0].T, np.array([0, 1., 0]))); fw = unit(fw - v * (fw * v).sum(1)[:, None]); kn = unit(kn + ahead * fw)
        ca = np.clip((l1 ** 2 + Lm ** 2 - l2 ** 2) / (2 * l1 * Lm), -1, 1); K_ = A + v * (l1 * ca)[:, None] + kn * (l1 * np.sqrt(1 - ca ** 2))[:, None]; F_ = A + v * Lm[:, None]
        for j, a, b in ((t, A, K_), (c, K_, F_)):
            x = -unit(b - a); y0 = R[:, j][:, :, 1]; pl = np.cross(v, kn); y = unit(pl - x * (pl * x).sum(1)[:, None]); y = np.where(((y * y0).sum(1) < 0)[:, None], -y, y); R[:, j] = np.stack([x, y, np.cross(x, y)], -1)
        if foot is not None:
            for j in (f, o): a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(foot[s][j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R
CAPS = [('B_L_Thigh', 'B_L_Calf', .122, .092), ('B_R_Thigh', 'B_R_Calf', .122, .092)]
FCAPS = [('B_L_Thigh', 'B_L_Calf', .172, .142), ('B_R_Thigh', 'B_R_Calf', .172, .142)]      # the trousers stand further out in front
CH = [(f'{a}1_{s}', f'{a}2_{s}') for a in ('VestF', 'VestS', 'VestB') for s in 'LR'] + [(f'Cord1_{s}', f'Cord2_{s}') for s in 'LR']
def hang(R, root, loop):
    """Two-link strips on the pelvis: gravity and drag against the cloth's own shape, kept off the thighs and the floor."""
    n = len(R); p = fk(R, root); S = 4; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); dt = 1 / 30 / S; pq = R[:, 0] @ BR[0].T
    for a, b in CH:
        ids = [ix[a], ix[b]]; cord = a.startswith('Cord'); L = [np.linalg.norm(loc[ids[1]])] * 2; an = p[:, ids[0]]; dr = [-BR[i][:, 0] for i in ids]; rst = [np.r_[0, 0, 0], dr[0] * L[0], dr[0] * L[0] + dr[1] * L[1]]; out_ = Bp[ids[0]] - Bp[0]; out_[2] = 0; out_ = unit(out_); front = a.startswith('VestF'); gap = .012 if cord or front else .028
        rest = np.stack([an + np.einsum('nij,j->ni', pq, r) for r in rst], 1); x = rest[order[0]].copy(); xo = x.copy(); TR = np.zeros((n, 3, 3)); stiff = (.030, .012) if cord else (.075, .035)
        def keep_out(xn, f0, f1, u, o_):
            for _ in range(5):
                for A, B, ra, rb in (FCAPS if front else CAPS):
                    pa = p[f0, ix[A]] * (1 - u) + p[f1, ix[A]] * u; pb = p[f0, ix[B]] * (1 - u) + p[f1, ix[B]] * u; ab = pb - pa
                    for k in (1, 2):
                        t = np.clip((xn[k] - pa) @ ab / (ab @ ab), 0, 1); e = xn[k] - pa - ab * t; need = ra + (rb - ra) * t + gap; l = np.linalg.norm(e)
                        if l < need: ed = unit(e / (l + 1e-9) + o_ * 1.2); c_ = e @ ed; xn[k] += ed * (-c_ + math.sqrt(max(0, c_ * c_ + need * need - l * l)))
                for k in (1, 2): d = xn[k] - xn[k - 1]; xn[k] = xn[k - 1] + d / np.linalg.norm(d) * L[k - 1]
            return xn
        def step(f0, f1, u, x, xo):
            r = rest[f0] * (1 - u) + rest[f1] * u; xn = x + (x - xo) * .91 + np.array([0, 0, -9.8]) * dt * dt; xn[0] = r[0]; xo = x.copy(); o_ = pq[f1] @ out_
            for k in (1, 2): xn[k] += (r[k] - r[0] + xn[0] - xn[k]) * stiff[k - 1]
            xn = keep_out(xn, f0, f1, u, o_)
            xn[1:, 2] = np.maximum(xn[1:, 2], .024)
            return xn, xo
        for _ in range(60 * S): x, xo = step(order[0], order[0], 0, x, xo)
        for c, f in enumerate(order):
            if c:
                f0 = order[c - 1]
                for q in range(S): x, xo = step(f0, f if f else n - 1, (q + 1) / S, x, xo)
            TR[f] = x - x[0]
        TR = gf(TR[:-1], 1.3, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(TR, 1.3 if abs(R[-1, 0][2, 0]) > .7 else 2.2, axis=0, mode='nearest')
        for f in range(n): TR[f] = keep_out(TR[f] + rest[f, 0], f, f, 0, pq[f] @ out_) - rest[f, 0]      # smoothing must not take the cloth back into the leg
        prev = pq
        for k, i in enumerate(ids):
            d = unit(TR[:, k + 1] - TR[:, k]); bx = prev @ BR[i]; c0 = -bx[:, :, 0]; ax = np.cross(c0, d); sn = np.linalg.norm(ax, axis=1); an_ = np.minimum(np.arctan2(sn, (c0 * d).sum(1)), 1.5 if cord or a.startswith('VestF') else .95); q = rv(ax / np.maximum(sn, 1e-9)[:, None] * an_[:, None]); q = soft(q, 1.0 if a.startswith('VestF') else 1.6) if not loop else q; R[:, i] = q @ bx; prev = q @ prev
    return R
def blend(R, root, R0, r0, w):
    for j in range(NJ): a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
def head_up(R, up):                                        # radians upwards; neck takes 40 %
    for n_, k in (('B_Head', 1), ('B_Neck', .4)): R[:, ix[n_]] = np.einsum('nij,njk->nik', rx(np.broadcast_to(-up * k, len(R))), R[:, ix[n_]])
    return R
CL, INFO = {}, {}
def put(name, R, root, loop=False):
    for s in 'LR':                                         # the elbow joint turns half as far as the forearm
        u, f, e = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Elbow')); a = Ro.from_matrix(R[:, u] @ BR[u].T); b = Ro.from_matrix(R[:, f] @ BR[f].T); R[:, e] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * .5)).as_matrix() @ BR[e]
    R = hang(R, root, loop)
    if loop: R[-1], root[-1] = R[0], root[0]
    p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; s = skin(R, p); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine2', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000; so = z[:, SOLE].min(1)
    INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'lowest mm': (int(z.min() * 1000), int(z.min(1).max() * 1000)), 'height0': round(float(np.ptp(z[0])), 3), 'step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'twist fore, upper': dict(ROLL)}
    m = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')): i = np.nonzero(SOLE & (V[:, 0] * sd > 0))[0]; q = s[:, i]; low = q[..., 2].min(1) < .012; c = q.mean(1)[:, :2]; m[n_] = (round(float(low.mean()), 2), int(np.linalg.norm(np.diff(c, axis=0), axis=1)[low[1:] & low[:-1]].sum() * 1000))
    if name in ('Standing', 'Attack', 'Hit', 'Fidget'): INFO[name]['ankle off its spot mm'] = {q: round(1000 * float(np.linalg.norm(p[:, ix[f'B_{q}_Foot']] - p[:1, ix[f'B_{q}_Foot']], axis=2 if False else 1).max()), 1) for q in 'LR'}
    INFO[name]['foot down share, travel while down mm'] = m
want = sys.argv[1:]; W_ = lambda n: n in want if n[-1] in 'BCD' and n[:-1] in ('Attack', 'Hit', 'Fidget', 'Death') else not want or n in want      # ..B, ..C, ..D: donors that were tried and not taken, only on request
if want and (P / 'work/clips.npz').exists(): c_ = np.load(P / 'work/clips.npz'); CL = {k: c_[k] for k in c_.files}
OUT = .10                                                  # arms a little away from the hips (vest, open hands)
def sole_floor(R, root, mode):
    z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root = root.copy(); root[:, 2] -= gf(z[:-1], 1.0, mode='wrap')[np.r_[0:len(z) - 1, 0]] if mode == 'wrap' else gf(z, 1.0, mode='nearest') if mode == 'smooth' else z; return root
# ---- standing: the donor's pose, both soles flat, breathing
R, root, t = donor(*DC['clips']['P_stand'], dur=3.0); br = np.sin(2 * math.pi * t / 3)
for s in 'LR': R = swing(R, s, out=OUT)
FT = {}
for s in 'LR':                                             # level feet, the donor's direction
    f, o = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; fw = -R[0, f][:, 2] * -1 if R[0, f][1, 2] < 0 else -R[0, f][:, 2]; fw = unit(np.array([fw[0], fw[1], 0.])); Z = np.array([0, 0, 1.]); FT[s] = {f: np.c_[Z, np.cross(fw, Z), fw], o: np.c_[-fw, np.cross(fw, Z), Z]}
    R[:, f], R[:, o] = FT[s][f], FT[s][o]
root = sole_floor(R, root, 0); p = fk(R, root); AN = {}
for s in 'LR':                                             # each ankle at the height where its sole touches the floor
    i = SOLE & (V[:, 0] * (1 if s == 'L' else -1) > 0); z0 = skin(R[:1], p[:1], i)[..., 2].min(); AN[s] = p[0, ix[f'B_{s}_Foot']] - [0, 0, z0]
c = (AN['L'] + AN['R']) / 2; c[2] = 0; AN = {s: a - c for s, a in AN.items()}; AN = {s: a * [1, .72, 1] for s, a in AN.items()}
# weight on the right leg: pelvis over it and lower on the free side, the chest leaning back the other way, the free foot a little nearer and forward
root = root - c; ry = lambda d: Ro.from_euler('y', d, degrees=True).as_matrix(); below = {ix[n] for n in ix if any(k in n for k in ('Thigh', 'Calf', 'Foot', 'Toe'))}
for i in range(R.shape[1]): R[:, i] = ry(4.5 if i == ix['B_Pelvis'] else 2. if i == ix['B_Spine'] else 0 if i == ix['B_Spine1'] or i in below or i in (ix['B_Neck'], ix['B_Head']) else -2.) @ R[:, i]
root = root + np.array([-.026, 0, 0]); AN['L'] = AN['L'] + [-.018, -.03, 0]
hp = fk(R, root)[0]; up_ = min((lambda h, a, l: math.sqrt(max(0, l * l - ((h - a)[:2] ** 2).sum())) + a[2] - h[2])(hp[ix[f'B_{s}_Thigh']], AN[s], LEG[s] * .984) for s in 'LR'); print('stand raised mm', round(up_ * 1000)); root[:, 2] += up_ - .006; amp = .0045 * br; root[:, 2] += amp
R = legs(R, root, {s: np.repeat(AN[s][None], len(R), 0) for s in 'LR'}, FT)
for n_, k in (('B_Spine1', .010), ('B_Spine2', .018), ('B_Neck', .006)): R[:, ix[n_]] = np.einsum('nij,njk->nik', rx(k * -br), R[:, ix[n_]])
for s, k in (('L', 1), ('R', -1)): q = rv(np.outer(.020 * br * k, (0, -1, 0))); R[:, ix[f'B_{s}_Clavicle']] = np.einsum('nij,njk->nik', q, R[:, ix[f'B_{s}_Clavicle']])
R = head_up(R, .06); R = hands(R, share=0, loop=True); [fingers(R, s, .0) for s in 'LR']
if W_('Standing') or 'Standing|R' not in CL: put('Standing', R, root, True)
R0, r0 = R[0].copy(), root[0].copy(); A0 = AN
def once(name, rig, src, warp=None, dur=None, ein=.12, eout=.22, out=True, plant=True, up=.06, outa=OUT, pron=0., share=.35, curl=0., lean=None, arms=None, elbow=170, sm=0, drive=None):
    """A clip that starts (and ends) in the standing pose; planted feet stay on their spots."""
    R, root, t = donor(rig, src, warp, dur=dur, sm=sm); st = donor(rig, STAND[rig])[1][0]; root = root - st + r0
    if lean is not None: q = rx(np.interp(t, *zip(*lean))); [R.__setitem__((slice(None), ix[n_]), np.einsum('nij,njk->nik', q if n_ != 'B_Spine' else rx(np.interp(t, *zip(*lean)) * .5), R[:, ix[n_]])) for n_ in ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck') + tuple(f'B_{s}_{x}' for s in 'LR' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand'))]
    for s in 'LR': R = swing(R, s, out=outa)
    if arms: R = arms(R, t)
    for s in 'LR': R = straighten(R, s, elbow)
    R = head_up(R, up); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; pr = tuple(np.interp(t, *zip(*q)) if isinstance(q, list) else q for q in (pron if isinstance(pron, tuple) else (pron, pron))); cu = tuple(np.interp(t, *zip(*q)) if isinstance(q, list) else q for q in (curl if isinstance(curl, tuple) else (curl, curl)))
    R = hands(R, pron=pr, share=share); [fingers(R, s, cu[i]) for i, s in enumerate('LR')]; keep = [R[:, [ix[n] for n in NM if f'_{s}_Finger' in n]].copy() for s in 'LR']; R, root = blend(R, root, R0, r0, w); R = hands_keep(R)
    [fingers(R, s, cu[i] * (1 - w)) for i, s in enumerate('LR')]
    if plant:
        tg = {s: np.repeat(A0[s][None], len(R), 0) for s in 'LR'}
        if drive:                                          # the push of the rear leg: (time, pelvis forward m, right heel up degrees), the foot rolls on its toe joint
            fwd, up_ = (gf(np.interp(t, [d[0] for d in drive], [d[k] for d in drive]), 1.2, mode='nearest') for k in (1, 2)); root = root + np.c_[0 * t, -fwd, -.35 * fwd]; e, o = ix['B_R_Foot'], ix['B_R_Toe0']; fw = -FT['R'][o][:, 0]; roll = Ro.from_rotvec(np.outer(np.radians(up_), np.cross([0, 0, 1.], fw))).as_matrix(); lev = FT['R'][e] @ loc[o]; tg['R'] = tg['R'] + lev - roll @ lev
        R = legs(R, root, tg, FT)
        if drive: R[:, e] = roll @ R[:, e]
    return R, root, t
def reach(R, s, tgt, w, pole=(0, 0, -1)):
    """Wrist of side s to tgt (n,3, clip space with the pelvis at the origin), blended by w; the elbow keeps its own side."""
    u, f, h = ARM[s]; p = fk(R, np.zeros((len(R), 3))); l1, l2 = np.linalg.norm(loc[f]), np.linalg.norm(loc[h]); A = p[:, u]; T = p[:, h] * (1 - w[:, None]) + tgt * w[:, None]; v = T - A; L = np.linalg.norm(v, axis=1); Lm = np.clip(L, abs(l1 - l2) * 1.05, (l1 + l2) * .995); v /= L[:, None]; e = p[:, f] - A + (np.outer(w, pole) if np.ndim(pole) == 1 else w[:, None] * pole) * .45; e = unit(e - v * (e * v).sum(1)[:, None]); ca = np.clip((l1 ** 2 + Lm ** 2 - l2 ** 2) / (2 * l1 * Lm), -1, 1); K_ = A + v * (l1 * ca)[:, None] + e * (l1 * np.sqrt(1 - ca ** 2))[:, None]; F_ = A + v * Lm[:, None]
    for j, a, b in ((u, A, K_), (f, K_, F_)):
        o_ = -R[:, j][:, :, 0]; d = unit(b - a); ax = np.cross(o_, d); sn = np.linalg.norm(ax, axis=1); q = rv(ax / np.maximum(sn, 1e-9)[:, None] * np.arctan2(sn, (o_ * d).sum(1))[:, None]); R[:, ([u, f, h] if j == u else [f, h])] = np.einsum('nij,nkjl->nkil', q, R[:, ([u, f, h] if j == u else [f, h])])
    return R
MOUTH = Bp[ix['B_Head']] + [0, -.128, -.012]
def cough(R, t):                                           # the native fidget: bends over and coughs into his fist, two jerks
    k = ss(.25, .95, t) * ss(2.75, 2.2, t); jerk = np.exp(-((t - 1.15) / .085) ** 2) + .8 * np.exp(-((t - 1.62) / .085) ** 2) + .5 * np.exp(-((t - 1.98) / .08) ** 2)
    for n_, a in (('B_Spine1', .045), ('B_Spine2', .055), ('B_Neck', .05), ('B_Head', .06)):
        q = rx(a * jerk); j0 = ix[n_]; kids = [j0] if n_ in ('B_Neck', 'B_Head') else [i for i in range(NJ) if i == j0 or n_ == 'B_Spine2' and NM[i].startswith(('B_L_', 'B_R_')) and not any(x in NM[i] for x in ('Thigh', 'Calf', 'Foot', 'Toe'))]; R[:, kids] = np.einsum('nij,nkjl->nkil', q, R[:, kids])
    p = fk(R, np.zeros((len(R), 3))); H = R[:, ix['B_Head']] @ BR[ix['B_Head']].T; m = p[:, ix['B_Head']] + np.einsum('nij,j->ni', H, MOUTH - Bp[ix['B_Head']]); f = np.einsum('nij,j->ni', H, np.array([0., -1, 0])); side = np.einsum('nij,j->ni', H, np.array([-1., 0, 0])); ch = R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T; out_ = np.einsum('nij,j->ni', ch, np.array([-.80, -.45, -.40])); arc = np.sin(math.pi * k)[:, None] * np.einsum('nij,j->ni', ch, np.array([-.09, -.21, 0])); return reach(R, 'R', m + f * .140 + side * .080 + [0, 0, -.046] + arc, k, out_ * np.clip(1 / np.sqrt(np.maximum(k, 1e-3)), 1, 4)[:, None])
def hands_keep(R):                                         # after a blend the twist joints are read off the hands again
    for s in 'LR':
        f, h, u, c = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand', 'UpperArm', 'Clavicle')); Q = lambda i: R[:, i] @ BR[i].T
        tw = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); tw -= 2 * math.pi * round(tw.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(.85 * tw)
        b = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); b -= 2 * math.pi * round(b.mean() / 2 / math.pi); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * b)
    return R
def calm(R, k):
    """Quieter head in a gait (opus_wave/HEAD_BOB.md): the swing of trunk, neck and head about its mean over the loop, scaled per joint by k[joint] = (turn, nod, side lean).
    Pelvis and legs stay; the collar bones go with the chest, the arms keep their direction, so their swing stays."""
    for n_, f in k.items():
        j = ix[n_]; Q = R[:, j] @ BR[j].T; e = np.unwrap(Ro.from_matrix(Q).as_euler('ZXY'), axis=0); m = e[:-1].mean(0); q = Ro.from_euler('ZXY', m + (e - m) * f).as_matrix(); R[:, j] = q @ BR[j]
        if n_ == 'B_Spine2':
            for s in 'LR': c = ix[f'B_{s}_Clavicle']; R[:, c] = q @ Q.transpose(0, 2, 1) @ R[:, c]
    return R
def gait(name, src, close, dur=None, up=.08, curl=0., outa=OUT, share=.35, elbow=170, low=.55, step=1., quiet=None):
    R, root, t = donor(*DC['clips'][src], close=close, dur=dur); root[:, :2] -= root[:-1, :2].mean(0) - r0[:2]
    for s in 'LR': R = swing(R, s, out=outa); R = straighten(R, s, elbow)
    R = calm(head_up(R, up), quiet or {}); R = hands(R, share=share, loop=True); [fingers(R, s, curl) for s in 'LR']; z = skin(R, fk(R, root), SOLE)[..., 2].min(1); sm = lambda x: gf(x[:-1], 1.2, mode='wrap')[np.r_[0:len(x) - 1, 0]]
    if step != 1:                                          # shorter steps, for the speed the game moves him at: the ankles' way forward and back scaled round its middle
        p = fk(R, root); tg = {}
        for s in 'LR': q = p[:, ix[f'B_{s}_Foot']].copy(); mid = q[:-1, 1].mean(); q[:, 1] = mid + step * (q[:, 1] - mid); tg[s] = q
        root[:, 2] -= .010; R = legs(R, root, tg, ahead=3.); z = skin(R, fk(R, root), SOLE)[..., 2].min(1)
    root[:, 2] -= np.percentile(z, 8); z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] -= sm(np.minimum(z, 0)) + low * sm(np.maximum(z, 0)); z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] += max(0, -z.min() - .003); R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
QUIET = {'Walking': {'B_Spine1': (1, .8, .8), 'B_Spine2': (.85, .6, .45), 'B_Neck': (.6, .5, .5), 'B_Head': (1, .4, .4)},
         'Running': {'B_Spine1': (1, .8, .7), 'B_Spine2': (.9, .7, .4), 'B_Neck': (.6, .7, .4), 'B_Head': (1, 1, .28)}}
if W_('Walking'): gait('Walking', 'walk', .033, dur=1.2, outa=.05, step=.80, quiet=QUIET['Walking'])
if W_('Running'): gait('Running', 'run', .0, up=.14, curl=.93, step=.85, quiet=QUIET['Running'])
# the blow falls at 0.867 s = the native action (14 ticks of the walk sprite, 0.875 s)
if W_('Attack'): R, root, t = once('Attack', *DC['clips']['attack'], warp=[(0, 0), (.28, .10), (.54, .24), (.74, .34), (.90, .50), (.987, .57), (1.17, .72), (1.533, 1.0333)], sm=.9, ein=.18, eout=.30, curl=[(0, 0), (.30, 1), (1.21, 1), (1.46, 0)], pron=(0., [(0, 0), (.747, .1), (.90, 1.0), (1.03, .9), (1.27, 0)]), elbow=166, drive=[(0, 0, 0), (.45, -.02, 0), (.72, -.025, 0), (.90, .075, 26), (1.02, .08, 28), (1.25, .02, 5), (1.45, 0, 0)]); put('Attack', R, root)
if W_('AttackB'): R, root, t = once('AttackB', *DC['clips']['attackB'], curl=[(0, 0), (.16, 1), (.78, 1), (1.0, 0)]); put('AttackB', R, root)
if W_('AttackC'): R, root, t = once('AttackC', *DC['clips']['attackC'], dur=1.0, curl=[(0, 0), (.16, 1), (.78, 1), (1.0, 0)]); put('AttackC', R, root)
if W_('AttackD'): R, root, t = once('AttackD', *DC['clips']['attackD'], curl=[(0, 0), (.16, 1), (1.1, 1), (1.36, 0)]); put('AttackD', R, root)
if W_('Hit'): R, root, t = once('Hit', *DC['clips']['hit'], dur=.8, sm=.7, curl=-.5); put('Hit', R, root)
if W_('HitB'): R, root, t = once('HitB', *DC['clips']['hitB'], dur=.9, curl=-.5); put('HitB', R, root)
if W_('Fidget'): R, root, t = once('Fidget', *DC['clips']['fidget'], ein=.35, eout=.45, sm=1.0, curl=(0., [(0, 0), (.45, 0), (.85, .92), (2.35, .92), (2.8, 0)]), arms=cough); put('Fidget', R, root)
if W_('FidgetB'): R, root, t = once('FidgetB', *DC['clips']['fidgetB'], ein=.2, eout=.3, curl=[(0, 0), (.4, .9), (1.0, .7), (1.4, 0)]); put('FidgetB', R, root)
def fall(name, rig, src, dur=None, warp=None, **k):
    R, root, t = once(name, rig, src, warp=warp, dur=dur, out=False, plant=False, **k); w = 1 - ss(.10, .42, t); R = legs(R, root, {s: np.repeat(A0[s][None], len(R), 0) for s in 'LR'}, FT, w)
    z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gf(np.minimum(z, 0), 1.0, mode='nearest'); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] -= gf(np.maximum(z, 0), 1.2, mode='nearest') * np.where(t > .4, 1, .0) ; z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += np.maximum(0, .001 - z);
    k = ss(.80, 1.30, t); p = fk(R, root); X = skin(R, p)      # he comes to rest: heels, elbows and hands on the ground
    gap = {s: float(X[-1, SOLE & (V[:, 0] * sg > 0), 2].min()) for s, sg in (('L', 1), ('R', -1))}; R = legs(R, root, {s: p[:, ix[f'B_{s}_Foot']] - np.array([0, 0, max(0, gap[s] - .002)]) for s in 'LR'}, None, k)
    for s, sg in (('L', 1), ('R', -1)):
        HV = W[:, [i for i, m in enumerate(NM) if m.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) > .6; q = fk(R, root)
        for _ in range(3): z = float(skin(R, fk(R, root))[-1, HV, 2].min()); tg = fk(R, root)[:, ix[f'B_{s}_Hand']] - root - np.array([0, 0, z - .004]); R = reach(R, s, tg, k, (0, 0, -.6))
    R = hands_keep(R); z = skin(R, fk(R, root))[..., 2].min(1); root[:, 2] += gf(np.maximum(0, .001 - z), 1.0) * k; put(name, R, root); print('rest gaps mm', {s: round(1000 * g_) for s, g_ in gap.items()}); return R, root, t
if W_('Death'): fall('Death', *DC['clips']['death'], sm=.6, curl=[(0, 0), (.3, -.6), (1.0, 0), (1.46, .15)])
if W_('DeathB'): fall('DeathB', *DC['clips']['deathB'], curl=0.)
if 'Death|R' in CL: CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], 2, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], 2, 0)
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]
