"""Step 3b: the lich's clips from LoMM LICH / LICHKING: the donor's world rotations on our joints, the hands solved from the forearms,
authored claws and jaw, shoulder wings that rise with the arms, simulated loincloth, feet on the floor. Reads work/rig.npz and
donor_*.npz, writes work/clips.npz (30 fps, world matrices per joint). clips.py [clip ...] rebuilds only those. claude_shared/gltf_venv.
The donor's own clip names are in work/donor_clips.json (not in git); here they go by role: stand, walk, run, smash, throw, ..."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
V, W, part = g['v'], g['w'], g['part']; PARTS = [str(x) for x in g['parts']]; DON = {k: np.load(P / f'work/donor_{k}.npz') for k in ('LICH', 'LICHKING')}; CLIP = json.loads((P / 'work/donor_clips.json').read_text())['clips']
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)]); rel0 = np.array([BR[par[i]].T @ BR[i] if par[i] >= 0 else BR[i] for i in range(NJ)])
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rv(v): return Ro.from_rotvec(v).as_matrix()
def ax(k, a): a = np.asarray(a, float); q = np.zeros(a.shape + (3,)); q[..., k] = a; return Ro.from_rotvec(q.reshape(-1, 3)).as_matrix().reshape(a.shape + (3, 3))
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def twist(q, a=0): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., a], r[..., 3])
def keys(t, k): return gf(np.interp(t, *zip(*k)), 1.0, mode='nearest')
dL = DON['LICH']; ln = [str(x) for x in dL['names']]; seg = lambda a, b: np.linalg.norm(dL['bind_p'][ln.index('Bip01 ' + a)] - dL['bind_p'][ln.index('Bip01 ' + b)]); K = (np.linalg.norm(Bp[ix['B_L_Thigh']] - Bp[ix['B_L_Calf']]) + np.linalg.norm(Bp[ix['B_L_Calf']] - Bp[ix['B_L_Foot']])) / (seg('L Thigh', 'L Calf') + seg('L Calf', 'L Foot')); P0 = dL[CLIP['stand'] + '|p'][0, ln.index('Bip01 Spine')]
def smooth(R, s, loop=False):
    if not s: return R
    q = Ro.from_matrix(R.reshape(-1, 3, 3)).as_quat().reshape(R.shape[:2] + (4,)); sg = np.sign((q[1:] * q[:-1]).sum(-1)); sg[sg == 0] = 1; q[1:] *= np.cumprod(sg, 0)[..., None]
    if loop: e = np.sign((q[-1] * q[0]).sum(-1)); q = q[:-1]; k = 4 * math.ceil(s); q = gf(np.concatenate([q[-k:] * e[None, :, None], q, q[:k] * e[None, :, None]]), s, axis=0)[k:-k]; q = np.concatenate([q, q[:1]])
    else: a, b = q[0].copy(), q[-1].copy(); q = gf(q, s, axis=0, mode='nearest')
    return Ro.from_quat((q / np.linalg.norm(q, axis=-1, keepdims=True)).reshape(-1, 4)).as_matrix().reshape(R.shape)
def donor(name, warp=None, close=0, dur=None, src='LICH', sm=.6):
    d = DON[src]; k_ = CLIP[name]; R, p, t = d[k_ + '|R'], d[k_ + '|p'], d[k_ + '|t']; dup = np.abs(R[1:] - R[:-1]).max((1, 2, 3)) < 1e-3
    if name == 'run':                                      # animated on every third frame with doubled keys: one key in the middle of each pair
        k = np.nonzero(~np.r_[False, dup])[0]; t = np.array([t[i:(k[n + 1] if n + 1 < len(k) else len(t))].mean() for n, i in enumerate(k)]); R, p = R[k], p[k]; t = t - t[0]
    if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
    T = dur or (warp[-1][0] if warp else t[-1]); n = round(T * 30) + 1; tn = np.linspace(0, T, n); s = np.interp(tn, *zip(*warp)) if warp else tn * t[-1] / T
    if warp: s = gf(s, .8, mode='nearest'); s[0], s[-1] = warp[0][1], warp[-1][1]
    s = np.clip(s, 0, t[-1]); R = np.stack([Slerp(t, Ro.from_matrix(R[:, j]))(s).as_matrix() for j in range(R.shape[1])], 1); p = np.stack([[np.interp(s, t, p[:, j, c]) for c in range(3)] for j in range(p.shape[1])]).transpose(2, 0, 1); L_ = bool(close); R = smooth(R, sm, L_); p = (np.concatenate([gf(p[:-1], sm, axis=0, mode='wrap'), p[:1] * 0]) if L_ else gf(p, sm, axis=0, mode='nearest')) if sm else p; p = np.concatenate([p[:-1], p[:1]]) if L_ else p; return R, p, tn, [str(x) for x in d['names']]
def calmed(R, p, t, a, b, s=2.4):
    """Wind-up and recovery without the donor's small key pulses; the blow between a and b stays as sharp as it is."""
    w = ss(a - .12, a, t) * (1 - ss(b, b + .16, t)); q0, q1 = (Ro.from_matrix(x.reshape(-1, 3, 3)).as_quat().reshape(R.shape[:2] + (4,)) for x in (R, smooth(R, s))); q1 = q1 * np.where((q0 * q1).sum(-1, keepdims=True) < 0, -1, 1); q = q1 + (q0 - q1) * w[:, None, None]
    return Ro.from_quat((q / np.linalg.norm(q, axis=-1, keepdims=True)).reshape(-1, 4)).as_matrix().reshape(R.shape), p * w[:, None, None] + gf(p, s, axis=0, mode='nearest') * (1 - w[:, None, None])
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
SOLE = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith(('Sole', 'Boot'))]); HARD = ~np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith('Cloth')])
def soft(x, lim, k=.35): """Leaves small values alone and eases towards +-lim."""; a = np.abs(x); s = lim * (1 - k); return np.sign(x) * np.where(a > s, s + lim * k * np.tanh((a - s) / (lim * k)), a)
# --- claws: extra bend per finger (thumb, index..little) and phalanx in degrees; 'spread' fans the fingers
CLAW = {'rest': ([14, 26, 30, 32, 34], [12, 22, 24, 26, 26], [10, 18, 18, 18, 20], 0), 'open': ([-14, -10, -10, -8, -6], [4, 18, 18, 18, 20], [6, 20, 20, 20, 22], 7), 'hook': ([10, 16, 18, 20, 22], [26, 50, 52, 52, 54], [22, 38, 38, 38, 40], 5),
        'cup': ([22, 30, 34, 38, 42], [20, 30, 32, 34, 34], [14, 20, 22, 22, 22], 3), 'limp': ([8, 14, 16, 18, 20], [8, 16, 16, 18, 20], [6, 12, 12, 12, 14], 0)}
def claws(R, t, s, ks):
    """ks: [(time, pose name)]; the fingers follow each other by 25 ms from the index to the little one."""
    for f in range(5):
        tt = t - .025 * max(f - 1, 0); a = [np.radians(np.interp(tt, [k[0] for k in ks], [CLAW[k[1]][i][f] for k in ks])) for i in range(3)]; sp = np.radians(np.interp(tt, [k[0] for k in ks], [CLAW[k[1]][3] for k in ks])) * (0, 1.5, .5, -.5, -1.6)[f]
        a = [gf(x, 1.3, mode='nearest') + .035 * np.sin(t * 2.1 + f * .9 + i) * (f > 0) for i, x in enumerate(a)]
        for i in range(3): j = ix[f'B_{s}_Finger{f}{"" if i == 0 else i}']; q = ax(1, a[i]); q = ax(2, sp * (1 if s == 'L' else -1)) @ q if i == 0 else q; R[:, j] = R[:, par[j]] @ rel0[j] @ q
WR = {}
def hands(R, side=22, flex=42, aim=None, relax=None):
    """The hand from the forearm: the donor's wrist is kept only inside a real wrist's range (sideways and flexion in degrees, per frame
    allowed). aim: {'L': (weight per frame, palm direction)} turns the palm to a target by forearm roll and wrist bend within the same range."""
    for s in 'LR':
        f, h, tw = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand', 'ForearmTwist')); H = R[:, h].copy(); fx = R[:, f][:, :, 0]
        if relax is not None: H = np.stack([(Ro.from_matrix(a) * Ro.from_rotvec((Ro.from_matrix(a).inv() * Ro.from_matrix(b)).as_rotvec() * w)).as_matrix() for a, b, w in zip(H, R[:, f] @ BR[f].T @ BR[h], np.broadcast_to(relax, len(H)))])
        if aim and s in aim:
            w, d = aim[s]; d = unit(np.broadcast_to(d, fx.shape)); zp = H[:, :, 2]; q_ = np.cross(zp, d); T = rv(unit(q_) * np.arctan2(np.linalg.norm(q_, axis=1), (zp * d).sum(1))[:, None]) @ H; H = np.stack([(Ro.from_matrix(a) * Ro.from_rotvec((Ro.from_matrix(a).inv() * Ro.from_matrix(b)).as_rotvec() * q)).as_matrix() for a, b, q in zip(H, T, np.broadcast_to(w, len(H)))])
        e = np.einsum('nji,nj->ni', H, fx); si = np.arctan2(e[:, 1], np.hypot(e[:, 0], e[:, 2])); fl = np.arctan2(e[:, 2], e[:, 0]); raw = (np.degrees(np.abs(si).max()), np.degrees(fl.min()), np.degrees(fl.max()))
        si = soft(si, np.radians(side)); fl = soft(fl, np.radians(flex)); n = np.stack([np.cos(si) * np.cos(fl), np.sin(si), np.cos(si) * np.sin(fl)], -1); c = np.cross(n, e); sn = np.linalg.norm(c, axis=1); an = np.arctan2(sn, (n * e).sum(1)); H = H @ rv(c / (sn[:, None] + 1e-9) * an[:, None])
        Q = lambda R_, i: R_ @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(H, h) @ Q(R[:, f], f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi)
        a2 = gf(soft(a, math.radians(95)), .6, mode='nearest'); H = ax_about(R[:, f][:, :, 0], a2 - a) @ H; R[:, h] = H; R[:, tw] = R[:, f] @ ax(0, .85 * a2); WR[s] = {'side': round(float(np.degrees(np.abs(si).max()))), 'flex': (round(float(np.degrees(fl.min()))), round(float(np.degrees(fl.max())))), 'raw': tuple(round(float(x)) for x in raw), 'roll': (round(math.degrees(a2.min())), round(math.degrees(a2.max())), 'raw', round(math.degrees(a.min())), round(math.degrees(a.max()))), 'roll step': round(float(np.degrees(np.abs(np.diff(a2)).max())))}
def ax_about(u, a): return rv(u * np.asarray(a)[:, None])
ABD = 4.5
def pose(R, p, nm, up=.0, lean=0., spread=0., chin=0.):
    n = len(R); out = np.zeros((n, NJ, 3, 3)); idx = {q: i for i, q in enumerate(nm)}
    for i, k in enumerate(map(str, g['donor'])):
        if k and k in idx: out[:, i] = R[:, idx[k]]
        elif k.endswith('Hand') or k.endswith('Toe0'): out[:, i] = out[:, par[i]] @ rel0[i]
    for i, n_ in enumerate(NM):                            # extra bend forward (radians) growing up the spine
        f = .5 if n_ == 'B_Spine' else 1 if n_ in ('B_Spine1', 'B_Neck') or any(x in n_ for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')) else .4 if n_ == 'B_Head' else 0
        if f: out[:, i] = ax(0, np.broadcast_to(lean, n) * f) @ out[:, i]
    for n_, k in (('B_Neck', .35), ('B_Head', 1)): out[:, ix[n_]] = ax(0, np.broadcast_to(-up, n) * k) @ out[:, ix[n_]]
    for s, k in (('L', 1), ('R', -1)):
        for x in ('Thigh', 'Calf'): i = ix[f'B_{s}_{x}']; out[:, i] = rv([0, -k * math.radians(spread), 0]) @ out[:, i]
    for i in range(NJ):
        if np.abs(out[0, i]).max() < 1e-6: out[:, i] = out[:, par[i]] @ rel0[i]
    for s, k in (('L', 1), ('R', -1)):                     # arms a little away from the body: his claws are longer than the donor's
        for i, n_ in enumerate(NM):
            if n_.startswith(f'B_{s}_') and any(x in n_ for x in ('UpperArm', 'Sleeve', 'Forearm', 'Hand', 'Finger')): out[:, i] = out[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ rv([0, -k * math.radians(ABD), 0]) @ BR[ix['B_Spine1']] @ out[:, ix['B_Spine1']].transpose(0, 2, 1) @ out[:, i]
    root = (p[:, idx['Bip01 Spine']] - P0) * K + [Bp[0, 0], Bp[0, 1], K * P0[2]]; return out, root
def follow(R):
    """Shoulder wings, sleeves and sockets from the solved arms."""
    PP = fk(R, np.zeros((len(R), 3)))
    for s, k in (('L', 1), ('R', -1)):
        c, u, w, sl = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Wing', 'Sleeve')); ch = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; C = ch
        d = np.einsum('nji,nj->ni', C, -R[:, u][:, :, 0]); th = np.arccos(np.clip(-d[:, 2], -1, 1)); a = unit(np.cross([0, 0, -1.], d)); lift = np.radians(62) * ss(math.radians(38), math.radians(145), th); back = np.clip(d[:, 1], 0, 1) * .25
        R[:, w] = C @ rv(a * (gf(lift, .7, mode='nearest') * (1 - back))[:, None]) @ BR[w]
        x = -R[:, u][:, :, 0]; dn = np.array([0, 0, -1.]); q = np.cross(x, dn); an = np.arcsin(np.clip(np.linalg.norm(q, axis=1), 0, 1)); q = gf(q * np.linalg.norm(q, axis=1)[:, None] * math.radians(13), 2.0, axis=0, mode='nearest'); D_ = np.einsum('nij,nj->ni', rv(q), x)
        for _ in range(4):                                 # sags with its weight, but lies on the breastplate instead of in it
            for r_ in (.10, .15, .20):
                O_ = np.einsum('nji,nj->ni', C, D_) * r_ + np.einsum('nji,nj->ni', C, PP[:, sl] - PP[:, ix['B_Spine1']]) + Bp[ix['B_Spine1']] - [0, .018, 0]; e2 = np.stack([O_[:, 0] / .152, O_[:, 1] / .122], 1); l2 = np.linalg.norm(e2, axis=1) + 1e-6; gap = (l2 - 1) * .135; need = np.maximum(0, .066 - gap) * ss(1.10, 1.20, O_[:, 2]); nn = unit(np.stack([e2[:, 0] / .152, e2[:, 1] / .122, 0 * l2], 1)); D_ = unit(D_ + np.einsum('nij,nj->ni', C, nn) * (need / r_ * .6)[:, None])
        q = np.cross(x, D_); R[:, sl] = rv(gf(unit(q) * np.arcsin(np.clip(np.linalg.norm(q, axis=1), 0, .7))[:, None], 1.0, axis=0, mode='nearest')) @ R[:, u]
    for i, n_ in enumerate(NM):
        if n_.startswith('Socket'): R[:, i] = R[:, par[i]] @ rel0[i]
def jaw(R, t, ks): R[:, ix['B_Jaw']] = R[:, ix['B_Head']] @ rel0[ix['B_Jaw']] @ ax(1, np.radians(keys(t, ks)))
def floor(R, root, sel=SOLE, sig=1., mode='nearest'): z = skin(R, fk(R, root), sel)[..., 2].min(1); root = root.copy(); root[:, 2] -= gf(z, sig, mode=mode) if sig else z; return root
COLS = {}; STIFF = (.12, .05, .03); WIDE = .0; SMO = .8
for n_ in NM:
    if n_.startswith('Cloth_'): COLS.setdefault(n_[6:-1], []).append(ix[n_])
def cloth(R, root, loop):
    """The two torn strips: three chains side by side in front and three behind, Verlet with drag. They hang and swing between the thighs: a leg
    pushes a strip towards the middle, never outwards over the bone. In loops the last of three rounds is used."""
    p = fk(R, root); n = len(R); S = 4; dt = 1 / 30 / S; pi = ix['B_Pelvis']; cn = ['FR', 'F', 'FL', 'BR', 'B', 'BL']; M = 4; LS = .100; PQ = R[:, pi] @ BR[pi].T; order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); X0 = np.zeros((6, M, 3))
    for k, c in enumerate(cn):
        for i, j in enumerate(COLS[c]): X0[k, i] = Bp[j]; X0[k, i + 1] = Bp[j] - BR[j][:, 0] * LS
    Xr = X0 - Bp[pi]; D0 = np.linalg.norm(X0[[1, 2, 4, 5]] - X0[[0, 1, 3, 4]], axis=-1); A_, B_ = [0, 1, 3, 4], [1, 2, 4, 5]; cap = [('B_L_Thigh', 'B_L_Calf', .046, .058, -1), ('B_R_Thigh', 'B_R_Calf', .046, .058, 1), ('B_L_Calf', 'B_L_Foot', .058, .092, -1), ('B_R_Calf', 'B_R_Foot', .058, .092, 1)]
    lerp = lambda A, f0, f1, u: A[f0] * (1 - u) + A[f1] * u; tgt = lambda f: np.einsum('ij,klj->kli', PQ[f], Xr) + p[f, pi]; x = tgt(order[0]); xo = x.copy(); res = np.zeros((n,) + x.shape)
    def width(x, k_=.5):
        for _ in range(2): d = x[B_] - x[A_]; l = np.linalg.norm(d, axis=-1) + 1e-9; c = (d * ((l - D0) / l * k_ * .5)[..., None]); c[:, 0] = 0; np.add.at(x, A_, c); np.add.at(x, B_, -c)
        return x
    def push(x, f0, f1, u):
        for A, B, ra, rb, sd in cap:
            a, b = lerp(p[:, ix[A]], f0, f1, u), lerp(p[:, ix[B]], f0, f1, u); ab = b - a; ax_ = ab / np.linalg.norm(ab); o = PQ[f1] @ np.array([sd, 0, 0.]); o = o - ax_ * (o @ ax_); o /= np.linalg.norm(o)
            s = np.clip(((x - a) @ ab) / (ab @ ab), 0, 1); e = x - a - s[..., None] * ab; r = ra + (rb - ra) * s; al = e @ o; lat2 = np.maximum((e * e).sum(-1) - al ** 2, 0); need = np.sqrt(np.maximum(r * r - lat2, 0)) - al; need = np.where((lat2 < r * r) & (need > 0) & (need < .22), need, 0); need[:, 0] = 0; x = x + o * need[..., None]
        q = (x[:, 1] - p[f1, pi]) @ PQ[f1] + Bp[pi]; q[:3, 1] = np.minimum(q[:3, 1], -.070); q[3:, 1] = np.maximum(q[3:, 1], .098); x[:, 1] = (q - Bp[pi]) @ PQ[f1].T + p[f1, pi]; return x      # stays off the pelvis bones
    def limit(e, q, LIM): c_ = (e * q).sum(-1, keepdims=True); lat = unit(e - q * c_ + 1e-6); return np.where(c_ < LIM, q * LIM + lat * math.sqrt(1 - LIM ** 2), e)
    def step(f0, f1, u, x, xo):
        T = tgt(f0) * (1 - u) + tgt(f1) * u; v = (x - xo) * .915; xo = x.copy(); x = x + v + np.array([0, 0, -9.8]) * dt * dt; x = x + (T - x) * np.array([1, *STIFF])[None, :, None]
        for _ in range(5):
            x[:, 0] = T[:, 0]; x = width(x)
            for k in range(1, M): e = unit(x[:, k] - x[:, k - 1]); q = unit(T[:, 1] - T[:, 0]) if k == 1 else unit(x[:, k - 1] - x[:, k - 2]); x[:, k] = x[:, k - 1] + limit(e, q, (.25, .45, .55)[k - 1]) * LS      # cloth bends, it does not fold back on itself
            x = push(x, f0, f1, u); x[..., 2] = np.maximum(x[..., 2], .022)
        x[:, 0] = T[:, 0]; return x, xo
    for _ in range(80 * S): x, xo = step(order[0], order[0], 0, x, xo)
    res[order[0]] = x
    for c in range(1, len(order)):
        a, b = order[c - 1], order[c]; b_ = n - 1 if loop and b == 0 else b
        for s in range(S): x, xo = step(a, b_, (s + 1) / S, x, xo)
        res[b] = x
    if loop: res[-1] = res[0]
    sm = lambda e, k: gf(e[:-1], k, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(e, k, axis=0, mode='nearest')
    A = res - res[:, :, :1]; res = sm(A, 1.2) + res[:, :, :1]; T1 = np.stack([tgt(f) for f in range(n)])
    for _ in range(4):                                     # out of the legs, then back to full length
        res = np.stack([push(width(res[f].copy(), .8), f, f, 0) for f in range(n)])
        for k in range(1, M): e = unit(res[:, :, k] - res[:, :, k - 1]); q = unit(T1[:, :, 1] - T1[:, :, 0]) if k == 1 else unit(res[:, :, k - 1] - res[:, :, k - 2]); e = unit(sm(limit(e, q, (.25, .40, .50)[k - 1]), SMO * (.8, 1., 1.3)[k - 1])); zp = res[:, :, k - 1, 2]; ez = np.clip((np.maximum(zp + e[..., 2] * LS, .022) - zp) / LS, -1, 1); ho = np.linalg.norm(e[..., :2], axis=-1) + 1e-9; e = np.concatenate([e[..., :2] * (np.sqrt(1 - ez ** 2) / ho)[..., None], ez[..., None]], -1); res[:, :, k] = res[:, :, k - 1] + e * LS
    for k, c in enumerate(cn):
        for i, j in enumerate(COLS[c]):
            base = R[:, par[j]] @ rel0[j]; d = unit(res[:, k, i + 1] - res[:, k, i]); a = -base[:, :, 0]; q = np.cross(a, d); sn = np.linalg.norm(q, axis=1); R[:, j] = rv(unit(q) * np.arctan2(sn, (a * d).sum(1))[:, None]) @ base
    return R
def blend(R, root, R0, r0, w):
    for j in range(NJ):
        a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
def plant(R, root, feet, heel=None):
    """Two-bone leg solution: a planted ankle stays exactly where the standing pose has it. feet: {'L': weight per frame}; heel: {'R': degrees per
    frame} rolls that foot up over its ball, which stays on its spot."""
    p = fk(R, root); over = np.zeros(len(R)); GO, FR_ = {}, {}
    for s in feet:
        F, T0 = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; h = np.radians(np.broadcast_to((heel or {}).get(s, 0.), len(R))); ball = S0p[T0]; f = unit((ball - S0p[F]) * [1, 1, 0]); Q = rv(np.cross([0, 0, 1.], f)[None] * h[:, None]); GO[s] = ball + np.einsum('nij,j->ni', Q, S0p[F] - ball); FR_[s] = Q @ S0[F]
    for s, w in feet.items():                              # hips come down until a planted foot is within reach
        T, C, F = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); w = np.broadcast_to(w, len(R)); g_ = p[:, F] * (1 - w[:, None]) + GO[s] * w[:, None]; e = p[:, T] - g_; L_ = (np.linalg.norm(loc[C]) + np.linalg.norm(loc[F])) * .9985; over = np.maximum(over, (e[:, 2] - np.sqrt(np.maximum(L_ ** 2 - e[:, 0] ** 2 - e[:, 1] ** 2, .01))) * (w > .5))
    if over.max() > 0: over = np.maximum(gf(over, 1.5, mode='nearest'), over); root[:, 2] -= gf(over, .7, mode='nearest') + .0008; p = fk(R, root)
    for s, w in feet.items():
        T, C, F = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); a, b, c = p[:, T], p[:, C], p[:, F]; w = np.broadcast_to(w, len(R))[:, None]; g_ = c * (1 - w) + GO[s] * w; l1, l2 = np.linalg.norm(loc[C]), np.linalg.norm(loc[F]); d = g_ - a; D = np.clip(np.linalg.norm(d, axis=1), .1, (l1 + l2) * .9995); u = unit(d); kn = b - a; kn = unit(kn - u * (kn * u).sum(1)[:, None]); ca = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1); k = a + u * (ca * l1)[:, None] + kn * (np.sqrt(1 - ca ** 2) * l1)[:, None]; e = a + u * D[:, None]
        for j, q0, q1 in ((T, b - a, k - a), (C, c - b, e - k)): x, y = unit(q0), unit(q1); q = np.cross(x, y); sn = np.linalg.norm(q, axis=1); R[:, j] = rv(unit(q) * np.arctan2(sn, (x * y).sum(1))[:, None]) @ R[:, j]
        for x, G_ in (('Foot', FR_[s]), ('Toe0', np.repeat(S0[ix[f'B_{s}_Toe0']][None], len(R), 0))): j = ix[f'B_{s}_{x}']; A = Ro.from_matrix(R[:, j]); B = Ro.from_matrix(G_); R[:, j] = (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * w)).as_matrix()
    return R
FT = {s: np.nonzero(np.isin(part, [i for i, n in enumerate(PARTS) if n == f'Sole.{s}']))[0] for s in 'LR'}
def reach(R, root, goal, wrap=True):
    """Both ankles to given places (n,3); the feet keep their turn, the hips sink as little as the reach needs."""
    p = fk(R, root); over = np.zeros(len(R)); md = 'wrap' if wrap else 'nearest'; sm_ = lambda x, k: gf(x[:-1], k, mode=md)[np.r_[0:len(x) - 1, 0]] if wrap else gf(x, k, mode=md)
    for s, g_ in goal.items(): T, C, F = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); e = p[:, T] - g_; L_ = (np.linalg.norm(loc[C]) + np.linalg.norm(loc[F])) * .996; over = np.maximum(over, e[:, 2] - np.sqrt(np.maximum(L_ ** 2 - e[:, 0] ** 2 - e[:, 1] ** 2, .01)))
    q = np.maximum(over, 0)
    for _ in range(30): q = np.maximum(sm_(q, 1.6), np.maximum(over, 0))
    root = root.copy(); root[:, 2] -= sm_(q, .8) + .002; p = fk(R, root)
    for s, g_ in goal.items():
        T, C, F = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); a, b, c = p[:, T], p[:, C], p[:, F]; l1, l2 = np.linalg.norm(loc[C]), np.linalg.norm(loc[F]); d = g_ - a; D = np.clip(np.linalg.norm(d, axis=1), .1, (l1 + l2) * .9995); u = unit(d); kn = b - a; kn = unit(kn - u * (kn * u).sum(1)[:, None] + np.array([0, -.03, 0])); kn = unit(kn - u * (kn * u).sum(1)[:, None]); ca = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1); k = a + u * (ca * l1)[:, None] + kn * (np.sqrt(1 - ca ** 2) * l1)[:, None]; e = a + u * D[:, None]
        for j, q0, q1 in ((T, b - a, k - a), (C, c - b, e - k)): x, y = unit(q0), unit(q1); q = np.cross(x, y); sn = np.linalg.norm(q, axis=1); R[:, j] = rv(unit(q) * np.arctan2(sn, (x * y).sum(1))[:, None]) @ R[:, j]
    return R, root
def gait(R, root, v, win, clear=.018):
    """Ground contact of a loop: while a foot stands (phase window) its sole lies on the floor and travels back at the one speed v; in the air it swings
    from one contact to the next. win: {'L': (from, to)} in parts of the loop, `to` may pass 1."""
    N = len(R) - 1; p = fk(R, root); goal = {}
    for s, (a, b) in win.items():
        X = skin(R, p, FT[s])[:-1]; lo = X[..., 2].min(1); vm = np.zeros(N)
        for f in range(N): m = X[f, :, 2] < lo[f] + .012; vm[f] = np.median(X[(f + 1) % N][m, 1] - X[f][m, 1])
        i0, i1 = round(a * N), round(b * N); st = np.arange(i0, i1 + 1); dy = np.r_[0, np.cumsum(v / 30 - vm[st[:-1] % N])]; dy -= dy.mean(); dz = -lo[st % N]
        fr = np.r_[st, i0 + N]; H = lambda y, s0, s1: (lambda t: (lambda h, u: (2 * u ** 3 - 3 * u ** 2 + 1) * y[-1] + (u ** 3 - 2 * u ** 2 + u) * h * s0 + (-2 * u ** 3 + 3 * u ** 2) * y[0] + (u ** 3 - u ** 2) * h * s1)(N - (i1 - i0), (t - i1) / (N - (i1 - i0))))
        sw = np.arange(i1 + 1, i0 + N); oy, oz = np.zeros(N), np.zeros(N); oy[st % N] = dy; oz[st % N] = dz; oy[sw % N] = H(dy, dy[-1] - dy[-2], dy[1] - dy[0])(sw); oz[sw % N] = H(dz, 0, 0)(sw); h = np.sin(math.pi * (sw - i1) / (i0 + N - i1)) ** .7 * clear; oz[sw % N] += np.maximum(0, h - (lo + oz)[sw % N])
        k = np.r_[0:N, 0]; goal[s] = p[:, ix[f'B_{s}_Foot']] + np.c_[0 * k, oy[k], oz[k]]
    R, root = reach(R, root, goal); R[-1], root[-1] = R[0], root[0]; return R, root
def level(R, tilt, nod):
    """Side tilt and nod of trunk, neck and head about their means, scaled: {joint: factor}. The turn and all other joints keep their directions, so the swing of the arms stays."""
    for n_, k in tilt.items():
        i = ix[n_]; q = Ro.from_matrix(R[:, i]); m = q[:-1].mean(); v = (q * m.inv()).as_rotvec(); v[:, 1] *= k; v[:, 0] *= nod; R[:, i] = (Ro.from_rotvec(v) * m).as_matrix()
    return R
def feet_roll(R, root, win, heel=18., down=12., clear=.022, back=0., push=0.):
    """Boots of a walk, after gait(): the swinging boot points its toe down by `down` degrees at most, and it lands on the heel, toe up by `heel`, and rolls flat in five frames. The heel of the boot behind comes up over the ball by `push` before the
    boot leaves. The landing heel keeps the ground speed of the planted sole. Returns the ankle places (`back` metres further back under the hips) and turns the boots in R."""
    p = fk(R, root); n = len(R) - 1; k = np.r_[0:n, 0]; goal = {}
    for s, (a, b) in win.items():
        F, T0 = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; A = p[:-1, F].copy(); q = Ro.from_matrix(R[:-1, F]); pit = (q * Ro.from_matrix(S0[F]).inv()).as_rotvec()[:, 0]; i0, i1 = round(a * n), round(b * n); u = (np.arange(n) - i0) % n; u = np.where(u > n / 2, u - n, u); air = np.ones(n); air[np.arange(i0, i1 + 1) % n] = 0
        X = skin(R, p, FT[s])[:-1]; flat = X[(i0 + 6) % n] - A[(i0 + 6) % n]; low = flat[flat[:, 2] < flat[:, 2].min() + .012]; hl = np.array([0, low[:, 1].max(), low[:, 2].min()]); ball = np.array([0, np.quantile(low[:, 1], .2), low[:, 2].min()])      # he faces -y
        m = math.radians(down); v_ = (np.arange(n) - i1) % n; w = air * np.interp(v_, [0, 1, 5], [0, .1, 1]); want_ = np.where(pit > m, m + (pit - m) * .25, pit); d1 = gf((want_ - pit) * w, 1.0, mode='wrap'); d2 = -math.radians(heel) * np.interp(u, [-7, -5, -3, -1, 0, 1, 2, 3, 4, 5], [0, .15, .55, .95, 1, .86, .60, .32, .10, 0]) - np.where((u >= -5) & (u <= 5), np.interp(u, [-5, -1, 1, 5], [0, 1, 1, 0]) * (pit + d1), 0)
        e_ = (np.arange(n) - i1) % n; e_ = np.where(e_ > n / 2, e_ - n, e_); d3 = math.radians(push) * np.exp(-(e_ + 2.) ** 2 / 8.)
        for d, o in ((d1, ball), (d2, hl), (d3, ball)):
            Q0 = rv(np.c_[pit, 0 * pit, 0 * pit]); Q = rv(np.c_[d, 0 * d, 0 * d]); c = np.einsum('nij,j->ni', Q0, o); A += c - np.einsum('nij,nj->ni', Q, c); pit = pit + d
            for x in (F, T0): R[:-1, x] = Q @ R[:-1, x]
        R[-1] = R[0]; p2 = fk(R, root); X = skin(R, p2, FT[s])[:-1] - p2[:-1, F][:, None] + A[:, None]; lo = X[..., 2].min(1); h = np.where(air > 0, np.sin(math.pi * np.clip(v_ / (n - (i1 - i0)), 0, 1)) ** .7 * clear, 0)
        dz = np.where(air > 0, np.maximum(0, h - lo), -lo); dz = np.where(air > 0, gf(dz, 1.0, mode='wrap'), dz); dz = np.where(air > 0, np.maximum(dz, -lo), dz); A[:, 2] += dz; A[:, 1] += back; goal[s] = A[k]
    return goal
def calm_hips(R, root, goal, travel, side, fwd=1., limp=.012, lock=.988):
    """Hips of a walk: three harmonics, as high as the longer leg allows on every frame (no knee is locked), at most `travel` metres up and down, the uneven part (once per loop) at most `limp`; sway and
    surge scaled by `side` and `fwd`. Then both legs are solved to the ankle places `goal`."""
    from scipy.optimize import linprog
    n = len(R) - 1; k = np.r_[0:n, 0]; c = root[:-1].mean(0); root = root.copy(); root[:, 0] = c[0] + (root[:, 0] - c[0]) * side; root[:, 1] = c[1] + (root[:, 1] - c[1]) * fwd; q = fk(R, root); top = np.full(n, 9.)
    for s, g_ in goal.items(): T, C, F = (ix[f'B_{s}_{y}'] for y in ('Thigh', 'Calf', 'Foot')); e = (q[:, T] - g_)[:-1]; L_ = (np.linalg.norm(loc[C]) + np.linalg.norm(loc[F])) * lock; top = np.minimum(top, np.sqrt(np.maximum(L_ ** 2 - e[:, 0] ** 2 - e[:, 1] ** 2, .01)) - (e[:, 2] - root[:-1, 2]))
    t = 2 * math.pi * np.arange(n) / n; B = np.stack([f_(h * t) for h in (1, 2, 3) for f_ in (np.cos, np.sin)], 1); o, z_ = np.ones((n, 1)), np.zeros((n, 1))      # unknown: mean, six amplitudes, highest, lowest
    A_ = np.r_[np.c_[o, B, z_, z_], np.c_[o, B, -o, z_], np.c_[-o, -B, z_, o], [[0] * 7 + [1, -1]]]; b_ = np.r_[top, np.zeros(2 * n), travel]; lim = [(None, None)] + [(-limp, limp)] * 2 + [(None, None)] * 2 + [(-.006, .006)] * 2 + [(None, None)] * 2; r = linprog(np.r_[-1, np.zeros(8)], A_ub=A_, b_ub=b_, bounds=lim); z = r.x[0] + B @ r.x[1:7]
    print('hips: mean', round(root[:-1, 2].mean(), 3), '->', round(z.mean(), 3), 'travel', round(np.ptp(z), 3), 'room above', np.round((top - z) * 100, 1).tolist()); root[:, 2] = z[k]; R, root = reach(R, root, goal); R[-1], root[-1] = R[0], root[0]; print('ankles off mm', round(float(max(np.abs(fk(R, root)[:, ix[f'B_{s}_Foot']] - goal[s]).max() for s in 'LR')) * 1000, 2)); return R, root
CL, INFO = {}, {}; OUTF = P / 'work/clips.npz'; ONLY = sys.argv[1:]
if ONLY and OUTF.exists(): CL.update(np.load(OUTF))
def put(name, R, root, loop=False):
    R = cloth(R, root, loop); p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R.astype('f4'), p.astype('f4'); z = skin(R, p, HARD)[..., 2]; jt = [ix[x] for x in ('B_Pelvis', 'B_Head', 'B_R_Hand', 'B_L_Hand')]; ST = np.degrees([max(np.linalg.norm(Ro.from_matrix(R[:-1, i].transpose(0, 2, 1) @ R[1:, i]).as_rotvec(), axis=1).max() for i in j_) for j_ in ([ix['B_L_Hand']], [ix['B_R_Hand']], [ix['B_Head']], sum(COLS.values(), []))])
    INFO[name] = {'s': round((len(R) - 1) / 30, 3), 'lowest mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'turn/frame LH RH head cloth': ST.round().astype(int).tolist(), 'wrist': {k: dict(v) for k, v in WR.items()}}; print(name, INFO[name], flush=True)
want = lambda n: not ONLY or n in ONLY
UP, LEAN = .10, -.02
def once(src, warp=None, dur=None, sm=.6, ein=.10, eout=.22, lean=0., up=UP, d='LICH', out=True, plantL=1., plantR=1., side=22, flex=42, aim=None, claw=None, jw=None, relax=None, fl=True, calm=None, heel=None, drive=None):
    R, p, t, nm = donor(src, warp, dur=dur, src=d, sm=sm); R, p = calmed(R, p, t, *calm) if calm else (R, p); lean = LEAN + (np.interp(t, *zip(*lean)) if isinstance(lean, list) else lean); R, root = pose(R, p, nm, up, lean); hands(R, side, flex, {k: (keys(t, w), v) for k, (w, v) in (aim or {}).items()}, relax)
    for s in 'LR': claws(R, t, s, (claw or {}).get(s, [(0, 'rest'), (1, 'rest')]))
    jaw(R, t, jw or [(0, 0), (1, 0)]); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; R, root = blend(R, root, S0, S0p[0], w)
    if drive: root[:, 1] -= keys(t, drive) * (1 - w)           # the pelvis goes forward into the blow and comes back
    back_ = 'L' if S0p[ix['B_L_Foot'], 1] > S0p[ix['B_R_Foot'], 1] else 'R'
    if fl: R = plant(R, root, {s: (np.interp(t, *zip(*q)) if isinstance(q, list) else q) for s, q in (('L', plantL), ('R', plantR)) if q is not None}, {back_: keys(t, heel)} if heel else None)
    follow(R); return R, root, t
# --- standing
R, p, t, nm = donor('stand', dur=2.7); R[-1] = R[0]; p[-1] = p[0]; br = np.sin(2 * math.pi * t / 2.7); R, root = pose(R, p, nm, UP, LEAN + .010 * br); hands(R)
for s in 'LR': claws(R, t * 0 + .0, s, [(0, 'rest'), (1, 'rest')]); 
for s, k0 in (('L', 0.), ('R', 1.3)):
    for f in range(1, 5): j = ix[f'B_{s}_Finger{f}']; a = .10 * np.sin(2 * math.pi * t / 2.7 + k0 - f * .55); R[:, j] = R[:, j] @ ax(1, a); [R.__setitem__((slice(None), ix[f'B_{s}_Finger{f}{i}']), R[:, ix[f'B_{s}_Finger{f}{"" if i == 1 else i - 1}']] @ rel0[ix[f'B_{s}_Finger{f}{i}']] @ ax(1, math.radians(CLAW['rest'][i][f]) + a * .6)) for i in (1, 2)]
R[:, ix['B_Jaw']] = R[:, ix['B_Head']] @ rel0[ix['B_Jaw']] @ ax(1, np.radians(-1.5 + 1.5 * br)); follow(R); root = root - [0, 0, skin(R[:1], fk(R[:1], root[:1]), SOLE)[..., 2].min()]; S0, S0p = R[0].copy(), fk(R[:1], root[:1])[0]; R = plant(R, root, {'L': 1., 'R': 1.}); R[-1], root[-1] = R[0], root[0]
if want('Standing') or 'Standing|R' not in CL: put('Standing', R, root, True)
def loop(name, src, close, dur=None, sm=.8, up=UP, lean=0., sig=1.2, claw='rest', low=0., feet=None, calm=None):
    R, p, t, nm = donor(src, close=close, dur=dur, sm=sm); R, root = pose(R, p, nm, up, LEAN + lean); R = level(R, *calm[:2]) if calm else R; hands(R)
    for s in 'LR': claws(R, t * 0, s, [(0, claw), (1, claw)])
    jaw(R, t, [(0, 0), (1, 0)]); follow(R); root[:, :2] -= root[:-1].mean(0)[:2] - S0p[0][:2]; R[-1], root[-1] = R[0], root[0]; z = skin(R, fk(R, root), SOLE)[..., 2].min(1); zz = gf(z[:-1], sig, mode='wrap')[np.r_[0:len(z) - 1, 0]]; root[:, 2] -= zz * (1 - low) + low * np.percentile(z, 5); z = skin(R, fk(R, root), SOLE)[..., 2].min(1); root[:, 2] += np.maximum(0, -z.min() - .003); R, root = gait(R, root, *feet) if feet else (R, root); R, root = calm_hips(R, root, feet_roll(R, root, feet[1], **calm[2]), **calm[3]) if calm else (R, root); put(name, R, root, True)
if want('Walking'): loop('Walking', 'walk', .033, dur=1.067, feet=(1.60, {'L': (.475, 1.05), 'R': (.025, .55)}), calm=({'B_Spine': .8, 'B_Spine1': .6, 'B_Neck': .8, 'B_Head': .45}, .55, dict(heel=18., down=12., back=.018, push=12.), dict(travel=.052, side=.42)))      # user, 23 December: the head went 12 cm up and down and 10 cm sideways
if want('Running'): STIFF, WIDE, SMO = (.24, .13, .09), .018, 1.7; loop('Running', 'run', .05, dur=.733, sm=1.1, lean=.05, claw='hook', low=.5, feet=(3.60, {'L': (.273, .50), 'R': (.727, .955)}))
STIFF, WIDE, SMO = (.12, .05, .03), .010, 1.5
# --- attacks. Two-handed smash: both claws rise over the head, hang there for a moment and rake down.
F_ = np.array([0, -1., -.05])
if want('Attack'):
    R, root, t = once(calm=(.48, .85), heel=[(0, 0), (.38, 0), (.62, 30), (.80, 34), (1.05, 12), (1.25, 0), (1.57, 0)], drive=[(0, 0), (.30, -.025), (.42, -.02), (.66, .070), (.82, .080), (1.10, .03), (1.35, 0), (1.57, 0)], src='smash', warp=[(0, 0), (.14, .075), (.28, .155), (.485, .235), (.586, .285), (.633, .325), (.697, .385), (.80, .47), (.97, .56), (1.25, .72), (1.567, 1.0)], claw={s: [(0, 'rest'), (.13, 'rest'), (.35, 'open'), (.56, 'open'), (.71, 'hook'), (.97, 'hook'), (1.32, 'rest')] for s in 'LR'}, jw=[(0, 0), (.20, 2), (.47, 16), (.77, 14), (1.07, 4), (1.37, 0)], side=22, flex=40); put('Attack', R, root)
if want('Swipe'):
    R, root, t = once(calm=(.62, .99), src='swipe', warp=[(0, 0), (.23, .08), (.50, .19), (.64, .255), (.725, .30), (.792, .345), (.865, .40), (.98, .53), (1.18, .70), (1.6, 1.0)], claw={'L': [(0, 'rest'), (.4, 'open'), (.72, 'open'), (.86, 'hook'), (1.1, 'hook'), (1.4, 'rest')], 'R': [(0, 'rest'), (.4, 'hook'), (1.1, 'hook'), (1.4, 'rest')]}, jw=[(0, 0), (.35, 3), (.65, 14), (.9, 8), (1.3, 0)], side=22, flex=40); put('Swipe', R, root)
if want('Cast'):
    R, root, t = once(calm=(.43, .77), heel=[(0, 0), (.36, 0), (.62, 20), (.85, 22), (1.1, 6), (1.25, 0), (1.55, 0)], drive=[(0, 0), (.28, -.02), (.40, -.015), (.64, .040), (.85, .045), (1.15, .01), (1.3, 0), (1.55, 0)], src='throw', warp=[(0, 0), (.19, .12), (.375, .25), (.505, .32), (.58, .375), (.65, .44), (.88, .56), (1.22, .78), (1.567, 1.2)], claw={'L': [(0, 'rest'), (.22, 'cup'), (.49, 'cup'), (.61, 'open'), (.90, 'open'), (1.25, 'rest')], 'R': [(0, 'rest'), (.28, 'hook'), (.9, 'hook'), (1.25, 'rest')]}, jw=[(0, 0), (.26, 4), (.53, 17), (.82, 12), (1.2, 0)], side=22, flex=52, aim={'L': ([(0, 0), (.45, 0), (.59, 1), (.90, .9), (1.18, 0), (1.567, 0)], F_)}); put('Cast', R, root)
if want('Hit'): R, root, t = once('hit', [(0, 0), (.06, .04), (.16, .13), (.28, .27), (.54, .62), (1.0, 1.4)], claw={s: [(0, 'rest'), (.14, 'open'), (.4, 'hook'), (.85, 'rest')] for s in 'LR'}, jw=[(0, 0), (.12, 15), (.4, 8), (.8, 0)], eout=.25); put('Hit', R, root)
if want('Fidget'): R, root, t = once('fidget', dur=2.0, claw={s: [(0, 'rest'), (.5, 'open'), (.9, 'hook'), (1.3, 'hook'), (1.8, 'rest')] for s in 'LR'}, jw=[(0, 0), (.4, 2), (.8, 10), (1.2, 7), (1.7, 0)]); put('Fidget', R, root)
if want('Taunt'): R, root, t = once('taunt', claw={s: [(0, 'rest'), (.6, 'open'), (1.2, 'hook'), (1.8, 'rest')] for s in 'LR'}, jw=[(0, 0), (.6, 10), (1.2, 10), (1.8, 0)]); put('Taunt', R, root)
if want('Look'): R, root, t = once('look', plantL=1., plantR=1.); put('Look', R, root)
def settle(R, root, u, lie=.025):
    """The body comes to rest: the trunk sinks onto the chest plate, then head, arms and legs turn at neck, shoulder and hip until each lies on the ground. Before this
    he lay on one boot tip with the chest 5 cm and the other boot 12 cm in the air. The trunk keeps 2.5 cm, or the loincloth under it sinks deeper than the floor gate allows."""
    R, root = R.copy(), root.copy(); dom = W.argmax(1); soft_ = np.isin(part, [i for i, n in enumerate(PARTS) if n.startswith(('Cloth', 'Sleeve', 'Wing', 'Hem'))])
    def below(j):
        m = np.zeros(NJ, bool); m[ix[j]] = 1
        for i in range(NJ):
            if par[i] >= 0 and m[par[i]]: m[i] = 1
        return m
    limbs = [below(j) for j in ('B_Neck', 'B_L_UpperArm', 'B_R_UpperArm', 'B_L_Thigh', 'B_R_Thigh')]; trunk = np.flatnonzero(~soft_ & ~np.any(limbs, 0)[dom]); k1, k2 = ss(.58, .80, u), ss(.70, .97, u)
    root[:, 2] -= gf((skin(R, fk(R, root), trunk)[..., 2].min(1) - lie) * k1, 1., mode='nearest'); f0 = int(np.argmax(k1 > 0)); down = np.array([0, 0, -1.])
    for j, D, sg in [(j, D, sg) for sg in (1.2, .7, .4) for j, D in zip(('B_Neck', 'B_L_UpperArm', 'B_R_UpperArm', 'B_L_Thigh', 'B_R_Thigh'), limbs)]:      # three rounds: smooth, then what the smoothing left
        sel = np.flatnonzero(D[dom] & ~soft_); p = fk(R, root); X = skin(R, p, sel); th = np.zeros(len(R)); axs = np.zeros((len(R), 3))
        for f in range(f0, len(R)):
            q = X[f] - p[f, ix[j]]; h = q.mean(0) * [1, 1, 0]; axs[f] = unit(np.cross(h, down)); lo, hi = -.6, .6; z = lambda a: (q @ rv(axs[f] * a).T)[:, 2].min() + p[f, ix[j], 2]
            for _ in range(24): m = (lo + hi) / 2; lo, hi = (m, hi) if z(m) > .002 else (lo, m)
            th[f] = min(lo, 0) * k1[f] + max(lo, 0) * k2[f]
        axs[:f0] = axs[f0]; axs = unit(gf(axs, 1., axis=0, mode='nearest')); th = gf(th, sg, mode='nearest')
        for f in range(len(R)): R[f, D] = rv(axs[f] * th[f]) @ R[f, D]
        print('SETTLE', j, np.degrees(th[[f0, (f0 + len(R)) // 2, -1]]).round(1))
    z = skin(R, fk(R, root), np.flatnonzero(~soft_))[..., 2].min(1); print('SETTLE lowest hard mm', (z[f0:] * 1000).round().astype(int)); root[:, 2] += gf(np.maximum(0, -z - .002), .6, mode='nearest'); return R, root
def fall(R, root, t):
    """The way down, on the ground all the time: boots, then knees carry him until the chest lands (the donor hung 5 to 9 cm in the air, came down on the hips and threw both
    legs up). The hips wait a little, a thigh never rises above its knee's place on the ground, the shins swing half as high. The last frames stay the donor's."""
    R, root, f = R.copy(), root.copy(), t * 30; hard = lambda: skin(R, fk(R, root), HARD)[..., 2].min(1); root[:, 2] -= gf(hard(), 1., mode='nearest'); root[:, 2] += .075 * ss(22, 27, f) * (1 - ss(28.5, 34, f)); w1, w2 = ss(20, 26, f) * (1 - ss(37, 43, f)), .5 * ss(10, 15, f) * (1 - ss(40, 46, f))
    def turn(j, e, w):                                     # joint j's bone to the elevation e (n,), with everything below it
        p = fk(R, root); k = ix[j.replace('Thigh', 'Calf') if 'Thigh' in j else j.replace('Calf', 'Foot')]; b = unit(p[:, k] - p[:, ix[j]]); h = unit(b * [1, 1, 0] + [0, 1e-3, 0]); a = gf((e(p, k) - np.arcsin(b[:, 2])) * w, 1.2, mode='nearest'); q = rv(unit(np.cross(h, [0, 0, 1.])) * a[:, None]); m = np.zeros(NJ, bool); m[ix[j]] = 1
        for i in range(NJ): m[i] |= par[i] >= 0 and m[par[i]]
        R[:, m] = q[:, None] @ R[:, m]; return b[:, 2]
    for s in 'LR':
        T, C = ix[f'B_{s}_Thigh'], ix[f'B_{s}_Calf']; el = lambda p, a, b: np.arcsin(unit(p[:, b] - p[:, a])[:, 2]); p = fk(R, root); shin = el(p, C, ix[f'B_{s}_Foot'])
        turn(f'B_{s}_Thigh', lambda p, k: np.minimum(el(p, T, k), np.arcsin(np.clip((.058 - p[:, T, 2]) / np.linalg.norm(loc[C]), -1, 0))), w1); turn(f'B_{s}_Calf', lambda p, k: np.where(shin > 0, (1 - w2) * shin, shin), 1.)
        p = fk(R, root); F, B = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; a, b = unit(p[:, B] - p[:, F]), unit(p[:, F] - p[:, C]); q = rv(unit(np.cross(a, b)) * gf(np.maximum(np.arccos((a * b).sum(1)) - math.radians(18), 0) * ss(11, 17, f) * (1 - ss(26, 36, f)), 1., mode='nearest')[:, None])      # toes back, or they hold the knees off the ground
        for j in (F, B): R[:, j] = q @ R[:, j]
    root[:, 2] -= gf(hard(), .8, mode='nearest'); return R, root
def die(name, src, d, dur=None, warp=None):
    R, root, t = once(src, warp, dur=dur, d=d, sm=1.3, out=False, up=0., claw={s: [(0, 'rest'), (.2, 'open'), (.7, 'hook'), (1.2, 'limp')] for s in 'LR'}, jw=[(0, 0), (.25, 16), (.8, 10), (1.4, 13)], plantL=[(0, 1), (.12, 1), (.35, 0)], plantR=[(0, 1), (.12, 1), (.35, 0)]); R, root = fall(R, root, t); R, root = settle(R, root, t / t[-1]); put(name, R, root)
STIFF, WIDE, SMO = (.14, .06, .04), .010, 1.3
if want('Death'): die('Death', 'death', 'LICH')
if 'Death_b' in ONLY: die('Death_b', 'death_b', 'LICH')
if 'Death_c' in ONLY: die('Death_c', 'death_c', 'LICHKING')
CL['Dead|R'], CL['Dead|p'] = (np.repeat(CL['Death|' + x][-1:], 31, 0) for x in 'Rp'); np.savez_compressed(OUTF, **CL)
