"""Step 2d: the clips. Donor world rotations on our joints (work/donors.json), feet planted by leg IK, arms steered to authored hand paths
where the donor's would leave the body plan, hands solved from the forearm, cloth simulated (sim.py). Writes work/clips.npz (30 fps) and prints the
numbers. Run with claude_shared/gltf_venv."""
import sys, math, json
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rt; from rt import ss, unit, twist, rx, ry, rz, P; import sim
r = rt.Rig('work/rig.npz'); ix, NM, BR, Bp, loc = r.ix, r.NM, r.BR, r.Bp, r.loc; S_ = sim.Sim(r); D = {}; only = sys.argv[1:]
PT = np.array([str(x) for x in r.g['parts']])[r.g['part']]; SOLE = np.char.startswith(PT, 'Shoe'); HARD = ~np.isin(PT, ('Skirt', 'Banner.L', 'Banner.R', 'Rope_end.L', 'Rope_end.R', 'Tunic', 'Hair'))
def don(n): D[n] = D.get(n) or rt.Donor(r, n); return D[n]
def keys(t, ks, sm=.8):
    """Keyed vectors or numbers: [(time, value), ...], eased by a small filter."""
    kt = [k[0] for k in ks]; v = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in ks]); o = np.stack([np.interp(t, kt, v[:, c]) for c in range(v.shape[1])], 1); o = gaussian_filter1d(o, sm, axis=0, mode='nearest') if sm else o; return o if v.shape[1] > 1 else o[:, 0]
def mix(A, B, w):
    """Share w (n) of rotation B in A, (n,3,3)."""
    a, b = Ro.from_matrix(A), Ro.from_matrix(np.broadcast_to(B, A.shape)); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.broadcast_to(w, len(A))[:, None])).as_matrix()
LEN = lambda a: np.linalg.norm(loc[ix[a]])
def limb(R, root, up, lo, end, T, pole, stretch=.992):
    """Two-bone IK: up, lo, end joint names, T (n,3) target of the end joint, pole (n,3)."""
    p = r.fk(R, root); S = p[:, ix[up]]; a, b = LEN(lo), LEN(end); d = T - S; l = np.linalg.norm(d, axis=1); l2 = np.minimum(l, (a + b) * stretch); d = d / l[:, None]; pl = unit(pole - d * (pole * d).sum(1)[:, None]); c = np.clip((a * a + l2 * l2 - b * b) / (2 * a * l2), -1, 1); U = d * c[:, None] + pl * np.sqrt(1 - c * c)[:, None]; F = unit(d * l2[:, None] - U * a); h = unit(np.cross(d, pl))
    for n, q in ((up, U), (lo, F)): y = unit(h + q * 0 - q * (h * q).sum(1)[:, None]); R[:, ix[n]] = np.stack([-q, y, np.cross(-q, y)], -1)
    return R
def elbow_pole(R, root, s): p = r.fk(R, root); S, E, H = (p[:, ix[f'B_{s}_{x}']] for x in ('UpperArm', 'Forearm', 'Hand')); d = unit(H - S); q = E - S; return q - d * (q * d).sum(1)[:, None]
def carry(R):
    """Joints that ride rigidly on their parent."""
    for i, n in enumerate(NM):
        if n == 'Crescent' or n.startswith('Rod_') or 'Finger' in n: R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i]
    return R
ROLL = {}
def forearm_roll(R, s, dors, e, lim=95):
    """Back-of-hand direction square to the forearm: as close to `dors` as an arm can turn (at most `lim` degrees from the modelled arm), smooth over time."""
    f, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; g0 = -(BR[f].T @ BR[h][:, 2]); g0[0] = 0; g0 /= np.linalg.norm(g0); G0 = R[:, f] @ g0; Q0 = np.cross(R[:, f][:, :, 0], G0); a, b = (dors * G0).sum(1), (dors * Q0).sum(1); w = np.hypot(a, b); des = np.arctan2(b, a); gr = np.radians(np.arange(-lim, lim + 1, 5.)); C = w[:, None] * (1 - np.cos(gr[None] - des[:, None])) * 1.0; D_ = (gr[:, None] - gr[None]) ** 2 * 1.2; Jc = C[0].copy(); bk = []
    for q in range(1, len(R)): T = Jc[None] + D_; bk.append(T.argmin(1)); Jc = T.min(1) + C[q]
    k = [int(Jc.argmin())]; [k.append(int(x[k[-1]])) for x in bk[::-1]]; ro = gaussian_filter1d(gr[k[::-1]], 1.4, mode='nearest'); return G0 * np.cos(ro)[:, None] + Q0 * np.sin(ro)[:, None]
def hand(R, s, dors, beta=0., side=0., curl=0., thumb=0., spread=0.):
    """The hand from the forearm: dors = where the back of the hand looks (world), beta = degrees the hand is bent back, side = degrees towards the
    little finger; curl closes (+) or opens (-) the fingers from the modelled loose claw."""
    n = len(R); f, h, tw = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand'], ix[f'B_{s}_ForearmTwist']; e = -R[:, f][:, :, 0]; g = forearm_roll(R, s, np.broadcast_to(dors, e.shape), e); b = np.radians(np.broadcast_to(beta, n))[:, None]; q = np.cos(b) * e + np.sin(b) * g; m = -(np.cos(b) * g - np.sin(b) * e); a = np.radians(np.broadcast_to(side, n))[:, None] * (1 if s == 'R' else -1); q = np.cos(a) * q + np.sin(a) * np.cross(m, q); R[:, h] = np.stack([-q, np.cross(m, -q), m], -1)
    Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, tw] = R[:, f] @ rx(.62 * a); ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    for k in range(1, 6):
        c = np.radians(np.broadcast_to(thumb if k == 1 else curl, n)); sp = np.radians(np.broadcast_to(spread, n)) * (0, 0, 1, .3, -.4, -1)[k] * (1 if s == 'R' else -1)
        for j in (1, 2): i = ix[f'B_{s}_Finger{k}{j}']; R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i] @ ry(c * (1 if j == 1 else .8)) @ (rz(sp) if j == 1 else np.eye(3))
    return R
def uptwist(R):
    for s in 'LR':
        c, u = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); a = 1.5 * np.tanh(a / 1.5); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * a); ROLL[s + 'u'] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
    return R
def low(R, root, sel=SOLE): return r.skin(R, r.fk(R, root), sel)[..., 2].min(1)
def torso(R, names, B, k):                                 # calm the donor's trunk towards the rotations B
    for n in names: R[:, ix[n]] = mix(R[:, ix[n]], B[ix[n]], k)
    return R
def local_y(R, root, X):
    """How far behind the chest (metres, + = back) points X (n,3) lie, in the chest's frame."""
    i = ix['B_Spine1']; Q = R[:, i] @ BR[i].T; p = r.fk(R, root); return np.einsum('nji,nj->ni', Q, X - p[:, i]) + Bp[i]
def not_behind(R, root, s, lim=.0, out=.62):
    """The hand never swings behind the back, where the banner hangs."""
    p = r.fk(R, root); H = p[:, ix[f'B_{s}_Hand']]; q = local_y(R, root, H); y = q[:, 1]; k = .10; y2 = np.where(y > lim - k, lim - k + k * np.tanh((y - lim + k) / k), y); i = ix['B_Spine1']; Q = R[:, i] @ BR[i].T; T = H + Q[:, :, 1] * (y2 - y)[:, None]; pole = elbow_pole(R, root, s); return limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', T, pole)
def plant(R, root, k=1.0):
    """Both feet exactly where Standing has them, knees forward and a little out."""
    for s, q in (('L', 1), ('R', -1)):
        T = np.repeat(FOOT[s][0][None], len(R), 0); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, np.broadcast_to([q * .22, -1., 0], T.shape), .998)
        for n in ('Foot', 'Toe0'): R[:, ix[f'B_{s}_{n}']] = FOOT[s][1][n]
    return R
CL, INFO, SIMX = {}, {}, {}
def put(name, R, root, t, loop=False, limp=None, end=True, cloth=True):
    p = r.fk(R, root)
    if cloth is True: X = S_.run(R, p, loop, limp); X = X if loop else S_.settle_in(X, SIMX['Standing'][0], t, end=end)
    else: X = cloth
    if cloth is True: X = S_.refine(R, root, X, loop); X = X if loop else S_.settle_in(X, SIMX['Standing'][0], t, k=.10, end=end); print(name, 'refine (mm: floor, shoe through skirt, banner in body):', S_.log, flush=True)
    SIMX[name] = X; R = S_.write(R, X); p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p; v = r.skin(R, p); z = v[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000
    INFO[name] = {'s': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
# ---- Standing: narrow, dignified; the arms hang away from the body as in the sprite, the claws loose
def stand_arms(R, root, dy=0., dz=0.):
    p = r.fk(R, root); c = p[:, ix['B_Spine1']]; c0 = Bp[ix['B_Spine1']]
    for s, k, T in (('L', 1, (.350, -.245, 1.085)), ('R', -1, (-.335, -.225, 1.070))): R = limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', c - c0 + np.array(T) + np.stack([0 * c[:, 0], np.broadcast_to(dy, len(c)), np.broadcast_to(dz, len(c))], 1), np.broadcast_to([k * 1.0, .42, -.1], c.shape))
    return R
DORS = {'L': np.array([.60, -.72, .45]), 'R': np.array([-.60, -.72, .45])}; REST = {'L': dict(beta=-4, curl=8, thumb=0), 'R': dict(beta=-8, curl=12, thumb=4)}
def rest_hands(R, w=None): 
    for s in 'LR': R = hand(R, s, DORS[s], **REST[s])
    return R
import json; DON = json.load(open(P / 'work/donors.json'))      # clip -> donor rig and its clip; kept in git-ignored work/
n = 91; t = np.linspace(0, 3, n); br = np.sin(2 * math.pi * t / 3); R0, rt0, _ = don(DON['Standing'][0]).get(DON['Standing'][1]); R = np.repeat(R0[:1], n, 0); root = np.repeat(rt0[:1], n, 0); G = {}
for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Neck', 'B_Head', 'B_L_Clavicle', 'B_R_Clavicle'): R[:, ix[x]] = mix(R[:, ix[x]], BR[ix[x]], .75 if x != 'B_Head' else .9)
for x, k in (('B_Spine', .006), ('B_Spine1', .014), ('B_Neck', .004), ('B_Head', -.004)): R[:, ix[x]] = rx(k * br) @ R[:, ix[x]]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(-.030 * k * br) @ R[:, ix[f'B_{s}_Clavicle']]
sway = np.sin(2 * math.pi * t / 3 - .6); root = root + np.stack([.011 * sway, 0 * t, -.0025 * (1 + br)], 1); root[:, 2] -= .006; FOOT = {}
for s, k, pos, yaw in (('L', 1, (.118, -.045), 14), ('R', -1, (-.112, .050), -20)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); Fr = np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f]; To = np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]; FOOT[s] = [np.array([*pos, Bp[ix[f'B_{s}_Foot']][2]]), {'Foot': Fr, 'Toe0': To}]
R = plant(R, root); z0 = low(R, root)[0]
for s in 'LR': FOOT[s][0][2] -= z0 - .001
R = plant(R, root); R = stand_arms(R, root, .004 * sway, .006 * br); R = uptwist(rest_hands(R)); R = carry_ = R
for i, nn in enumerate(NM):
    if nn == 'Crescent' or nn.startswith('Rod_'): R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i]
CACHE = P / 'work/clip_Standing.npz'
if only and only != ['Standing'] and CACHE.exists(): z_ = np.load(CACHE); CL['Standing|R'], CL['Standing|p'], SIMX['Standing'] = z_['R'], z_['p'], z_['X']; R = CL['Standing|R']; root = CL['Standing|p'][:, ix['B_Pelvis']]
else: put('Standing', R, root, t, True); np.savez(CACHE, R=CL['Standing|R'], p=CL['Standing|p'], X=SIMX['Standing'])
if only == ['Standing']: raise SystemExit(print(INFO))
R0s, r0s = CL['Standing|R'][0].copy(), root[0].copy()
def rods(R):
    for i, nn in enumerate(NM):
        if nn == 'Crescent' or nn.startswith('Rod_'): R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i]
    return R
def ends(R, root, t, a=.16, b=.24, out=True):
    w = 1 - ss(0, a, t); w = np.maximum(w, ss(t[-1] - b, t[-1], t)) if out else w
    for j in range(len(NM)): R[:, j] = mix(R[:, j], R0s[j], w)
    return R, root * (1 - w[:, None]) + r0s * w[:, None], w
TRUNK = ('B_Pelvis', 'B_Spine', 'B_Spine1'); ARMS = {s: [f'B_{s}_{x}' for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')] for s in 'LR'}
def shift_hand(R, root, s, off, pole=None):
    p = r.fk(R, root); po = elbow_pole(R, root, s) if pole is None else pole; return limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', p[:, ix[f'B_{s}_Hand']] + off, po)
CHW = r.W[:, [i for i, x in enumerate(NM) if x.startswith(('Skirt', 'Banner', 'Sleeve'))]].sum(1); ARMW = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger', f'Sleeve{s}'))]].sum(1) for s in 'LR'}; HARD = (HARD | (PT == 'Tunic') & (CHW < .3)) & ~np.char.startswith(PT, 'Z') | np.char.startswith(PT, 'Banner') & (CHW < .62)
HV = {s: np.nonzero((PT == 'Hand.' + s) | np.char.startswith(PT, 'Nail') & np.char.endswith(PT, s))[0] for s in 'LR'}; FV = {s: np.nonzero((PT == 'Tunic') & (ARMW[s] > .9) & (CHW < .35) & (r.W[:, ix[f'B_{s}_Forearm']] + r.W[:, ix[f'B_{s}_ForearmTwist']] > .5))[0] for s in 'LR'}
F_ = r.g['f']; CORE = F_[(~np.isin(PT[F_[:, 0]], ('Collar', 'Hair')) | rt.outer(r.V, F_)) & np.isin(PT[F_[:, 0]], ('Tunic', 'Collar', 'Pendant', 'Belt', 'Skin', 'Hair', 'Band', 'Cap', 'Crescent', 'Moon', 'Stem', 'Pendant_ball')) & (np.maximum(ARMW['L'], ARMW['R'])[F_].max(1) < .3)]; HF = {s: F_[(PT[F_[:, 0]] == 'Hand.' + s) | np.char.startswith(PT[F_[:, 0]], 'Nail') & np.char.endswith(PT[F_[:, 0]], s)] for s in 'LR'}
def guard(R, root, solve, sides='LR', it=9, gap=.014, pair=True):
    """Hands and forearms stay outside the body and off each other, measured on the real mesh at every frame: moves hand targets and elbows, then the hands are solved again."""
    from scipy.spatial import cKDTree
    n = len(R); log = []; who = {}
    for q in range(it):
        p = r.fk(R, root); dh = {s: np.zeros((n, 3)) for s in 'LR'}; de = {s: np.zeros((n, 3)) for s in 'LR'}; worst = [0, 0, 0]
        for f in range(n):
            v = r.skin(R[f:f + 1], p[f:f + 1])[0]; N_ = lambda T: unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); T = v[CORE]; c, m = T.mean(1), N_(T); tr = cKDTree(c)
            for s in sides:
                for j, (idx, o) in enumerate(((HV[s], dh), (FV[s], de))):
                    d, i = tr.query(v[idx]); x = ((c[i] - v[idx]) * m[i]).sum(1) + gap; k = (x > 0) & (d < .13)
                    if k.any() and x[k].max() - gap > worst[j]: b_ = int(np.where(k, x, 0).argmax()); who[j] = (f, s, str(PT[CORE[i[b_], 0]]), str(PT[idx[b_]]), r.V[idx[b_]].round(2).tolist(), r.V[CORE[i[b_]]].mean(0).round(2).tolist())
                    if k.any(): a = np.where(k, x, 0); w = a ** 2; o[s][f] = unit((w[:, None] * m[i]).sum(0)) * a.max(); worst[j] = max(worst[j], a.max() - gap)
            if pair:
                T = v[HF['L']]; c, m = T.mean(1), N_(T); d, i = cKDTree(c).query(v[HV['R']]); x = ((c[i] - v[HV['R']]) * m[i]).sum(1) + .012; k = (x > 0) & (d < .06)
                if k.any(): u = p[f, ix['B_R_Hand']] - p[f, ix['B_L_Hand']]; u = unit(u) * min(x[k].max(), .03) * 1.3; dh['R'][f] += u * .5; dh['L'][f] -= u * .5; worst[2] = max(worst[2], x[k].max() - .012)
        log.append(tuple(round(1000 * x) for x in worst))
        for s in sides:
            a, b = (np.maximum(1.0, 1.0) * gaussian_filter1d(o[s], 1.6, axis=0, mode='nearest') * 1.5 for o in (dh, de)); po = elbow_pole(R, root, s); T = p[:, ix[f'B_{s}_Hand']] + a + .4 * b; T[0], T[-1] = p[0, ix[f'B_{s}_Hand']], p[-1, ix[f'B_{s}_Hand']]; R = limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', T, po + 1.6 * b + 1e-6)
        R = solve(R)
        if max(worst) < .001: break
    print('guard (mm: hand in body, forearm in body, hand in hand):', log, 'last (frame, side, part of the body, part of the arm, rest places):', who, flush=True); return R
def act(name, donor, clip, warp, calm, head=.8, sink=1.0, hands=None, arm=None, a=.16, b=.24, back=None):
    """One-shot action: calm = share of the standing trunk in the donor's (number or keys), hands = {side: dict of keys}, arm = extra steering."""
    R, root, t = don(donor).get(clip, warp); c = keys(t, calm) if isinstance(calm, list) else calm; R = torso(R, TRUNK, R0s, c); R = torso(R, ('B_Neck', 'B_Head'), R0s, head); d = root - root[0]; d[:, 2] *= sink; d[:, :2] *= .8; root = r0s + d
    if back is not None:
        for s in 'LR': R = not_behind(R, root, s, back)
    if arm: R = arm(R, root, t)
    R, root, w = ends(R, root, t, a, b); R = plant(R, root)
    def solve(R):
      for s in 'LR':
        h = {k: (keys(t, v) if isinstance(v, list) else v) for k, v in (hands or {}).get(s, {}).items()}; dr = h.pop('dors', DORS[s]); dr = np.broadcast_to(dr, (len(t), 3)); q = unit(dr * (1 - w[:, None]) + DORS[s] * w[:, None]); kw = {k: np.broadcast_to(h.get(k, REST[s].get(k, 0)), len(t)) * (1 - w) + REST[s].get(k, 0) * w for k in ('beta', 'curl', 'thumb', 'side', 'spread')}; R = hand(R, s, q, **kw)
      return rods(uptwist(R))
    R = guard(solve(R), root, solve); R, root, _ = ends(R, root, t, .11, .14); R = plant(R, root); put(name, R, root, t); return t
exec((P / 'scripts/clips_set.py').read_text())
np.savez_compressed(P / f"work/clip_{'_'.join(only) or 'all'}.npz", **{k: v for k, v in CL.items() if not only or k.split('|')[0] in only + ['Dead'] * ('Death' in only)})
for k, v in INFO.items(): print(k, v)
