"""Tools for the clips: leg and arm IK, the hand solved from the forearm, planted feet, and a guard that keeps hands and sleeves out of the body, measured on the real mesh at every frame."""
import math, json
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
import rt, attach
from rt import ss, unit, twist, rx, ry, rz, P
from geo import Tree
r = rt.Rig('work/rig.npz'); ix, NM, BR, Bp, loc = r.ix, r.NM, r.BR, r.Bp, r.loc; D = {}
PT = np.array([str(x) for x in r.g['parts']])[r.g['part']]; BASE = np.array([x.split('.')[0] for x in PT]); F = r.g['f']; ARM = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}
SHOE = ('Sole', 'Heel', 'Shoe', 'Strap', 'ShoeBuckle'); SOLE = np.isin(BASE, SHOE); BASE = np.where(np.char.startswith(PT, 'Quiver'), 'Quiver', BASE); BODY = int(r.g['body'])
fing = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}; HV = {'L': np.nonzero(PT == 'Glove')[0], 'R': np.nonzero((PT == 'Arm.R') & (fing['R'] > .5))[0]}
FORE = {'L': np.nonzero(np.isin(PT, ('GloveCuff', 'GloveStrap')) | ((PT == 'Arm.L') & (r.W[:, ix['B_L_Forearm']] + r.W[:, ix['B_L_ForearmTwist']] > .45)))[0], 'R': np.nonzero((PT == 'Arm.R') & (fing['R'] <= .5) & (r.W[:, ix['B_R_Forearm']] + r.W[:, ix['B_R_ForearmTwist']] > .45))[0]}
fp = PT[F[:, 0]]; fb = BASE[F[:, 0]]; ARMF = np.isin(fp, ('Arm.L', 'Arm.R', 'Glove', 'GloveCuff', 'GloveStrap')); XF = np.char.startswith(fp, 'X.'); LIN = np.char.endswith(fp, '.lining')
CORE = F[~ARMF & ~XF & ~LIN & ~np.isin(fb, SHOE + ('Eye',))]; FA = {'L': F[np.isin(fp, ('Glove', 'GloveCuff', 'GloveStrap', 'Arm.L'))], 'R': F[fp == 'Arm.R']}
XV = np.nonzero(np.char.startswith(PT, 'X.Crossbow'))[0]; LEGF = F[np.isin(fb, ('Trousers', 'Cuff', 'Shoe', 'Strap', 'Midriff', 'Sash', 'Belt')) & ~LIN]
def don(n): D[n] = D.get(n) or rt.Donor(r, n); return D[n]
def keys(t, ks, sm=.8):
    """[(time, value), ...] eased by a small filter"""
    kt = [k[0] for k in ks]; v = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in ks]); o = np.stack([np.interp(t, kt, v[:, c]) for c in range(v.shape[1])], 1); o = gaussian_filter1d(o, sm, axis=0, mode='nearest') if sm else o; return o if v.shape[1] > 1 else o[:, 0]
def mix(A, B, w): a, b = Ro.from_matrix(A), Ro.from_matrix(np.broadcast_to(B, A.shape)); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * np.broadcast_to(w, len(A))[:, None])).as_matrix()
def smoothR(A, s, loop=False):
    """rotations low-passed over time"""
    q = Ro.from_matrix(A).as_quat(); q = q * np.where(np.cumprod(np.r_[1, np.sign((q[1:] * q[:-1]).sum(1) + 1e-12)]) < 0, -1, 1)[:, None]; q = gaussian_filter1d(q, s, axis=0, mode='nearest'); return Ro.from_quat(q).as_matrix()
LEN = lambda a: np.linalg.norm(loc[ix[a]])
def limb(R, root, up, lo, end, T, pole, stretch=.994):
    """two-bone IK"""
    p = r.fk(R, root); S = p[:, ix[up]]; a, b = LEN(lo), LEN(end); d = T - S; l = np.linalg.norm(d, axis=1); m = (a + b) * stretch; l2 = np.minimum(l, m) if stretch >= .998 else np.where(l > m * .96, m * .96 + m * .04 * np.tanh((l - m * .96) / (m * .04)), l); d = d / l[:, None]; pl = unit(pole - d * (pole * d).sum(1)[:, None]); c = np.clip((a * a + l2 * l2 - b * b) / (2 * a * l2), -1, 1); U = d * c[:, None] + pl * np.sqrt(1 - c * c)[:, None]; Fo = unit(d * l2[:, None] - U * a); h = unit(np.cross(d, pl))
    for n, q in ((up, U), (lo, Fo)): y = unit(h - q * (h * q).sum(1)[:, None]); R[:, ix[n]] = np.stack([-q, y, np.cross(-q, y)], -1)
    return R
def arm(R, root, s, T, pole): return limb(R, root, f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', np.broadcast_to(T, (len(R), 3)), np.broadcast_to(np.asarray(pole, float), (len(R), 3)))
def pole_of(R, root, s, k='arm'): p = r.fk(R, root); a, b, c = (p[:, ix[f'B_{s}_{x}']] for x in (('UpperArm', 'Forearm', 'Hand') if k == 'arm' else ('Thigh', 'Calf', 'Foot'))); d = unit(c - a); q = b - a; return q - d * (q * d).sum(1)[:, None]
def kin(b):
    """a bone and everything below it"""
    o = [ix[b]]; [o.append(j) for j in range(len(NM)) if r.par[j] in o and j not in o]; return o
def lie(R, root, w):
    """the last pose laid down: the torso turned until it lies flat on its back, then head, arms and legs brought to the floor one after the other; w: share per frame"""
    from scipy.optimize import minimize
    E, e0 = R[-1:].copy(), root[-1:]; h = lambda Q: r.skin(Q, r.fk(Q, e0))[0][:, 2]; turn = lambda a, k=1.: rx(a[0] * k) @ ry(a[1] * k); W_ = r.g['w']; core = W_[:, [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Spine1')]].sum(1) > .7
    def cost(a): z = h(turn(a) @ E)[core]; return float((z - z.min()).mean()) * 1000
    a = minimize(cost, [0., 0.], method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-3, initial_simplex=[[0, 0], [.15, 0], [0, .1]])).x; R = np.stack([turn(a, k) @ R[f] for f, k in enumerate(w)]); E = turn(a) @ E; z0 = h(E)[core].min(); print('   lying: torso turned', np.degrees(a).round(1), 'deg')
    for b, far in (('B_Neck', 30), ('B_L_Thigh', 45), ('B_R_Thigh', 45), ('B_L_Calf', 14), ('B_R_Calf', 14), ('B_L_UpperArm', 70), ('B_R_UpperArm', 70), ('B_L_Forearm', 80), ('B_R_Forearm', 80)):
        own = (W_[:, kin(b)].sum(1) > .6) & (W_[:, [i for i, x in enumerate(NM) if 'Hair' in x or 'Scarf' in x]].sum(1) < .4); tch = W_[:, kin(b[:4] + 'Hand')].sum(1) > .6 if 'Forearm' in b else own; p = r.fk(E, e0)[0];      # the hand must reach the floor, not only the elbow
        fa = 'Forearm' in b; k = kin(b[:4] + 'UpperArm') if fa else kin(b)      # the forearm sinks by rolling the whole arm: the elbow keeps its bend
        tip = p[ix['B_Head' if 'Neck' in b else b[:4] + ('Hand' if 'arm' in b.lower() else 'Foot')]] + ([0, 0, .1] if 0 else 0); d = tip - p[ix[b]]; d[2] = 0; ax = unit(p[ix[b]] - p[ix[b[:4] + 'UpperArm']]) if fa else np.cross(d / np.linalg.norm(d), [0, 0, 1.]); best = (9e9, 0, 0)
        for q in np.arange(-far, far + 1, 1.): Q = E.copy(); Q[:, k] = Ro.from_rotvec(ax * math.radians(q)).as_matrix() @ Q[:, k]; hz = h(Q); lo = hz[tch].min() - z0; best = min(best, (abs(lo - .001) + 10 * max(z0 - hz[own].min(), 0) + 4e-5 * abs(q), q, lo))
        q = math.radians(best[1]); E[:, k] = Ro.from_rotvec(ax * q).as_matrix() @ E[:, k]; R[:, k] = np.stack([Ro.from_rotvec(ax * q * x).as_matrix() for x in w])[:, None] @ R[:, k]; print('     ', b, best[1], 'deg, lowest', round(best[2] * 1000), 'mm over the back')
    return R, root
def legs_up(R, root, u):
    """after the impact no leg may hold the hips off the floor: every frame the thighs rise until the boots are level with the back; u: share per frame"""
    W_ = r.g['w']; core = np.nonzero(W_[:, [ix[x] for x in ('B_Pelvis', 'B_Spine', 'B_Spine1')]].sum(1) > .7)[0]; G_ = np.arange(0, 61, 3.)
    for s in 'LR':
        k = kin(f'B_{s}_Thigh'); own = np.nonzero(W_[:, k].sum(1) > .6)[0]; p = r.fk(R, root); d = p[:, ix[f'B_{s}_Foot']] - p[:, ix[f'B_{s}_Thigh']]; d[:, 2] = 0; ax = unit(np.cross(d, [0, 0, 1.])); t0 = r.skin(R, p, core)[..., 2].min(1); lo = []
        def turned(q): Q = R.copy(); Q[:, k] = Ro.from_rotvec(ax * np.radians(q)[:, None]).as_matrix()[:, None] @ Q[:, k]; return Q
        for q in G_: Q = turned(np.full(len(R), q)); lo.append(r.skin(Q, r.fk(Q, root), own)[..., 2].min(1) - t0 - .002)
        lo = np.array(lo); a = np.array([0. if lo[0, f] >= 0 else float(np.interp(0, np.maximum.accumulate(lo[:, f]), G_)) for f in range(len(R))]); a = gaussian_filter1d(a * u, 1., mode='nearest'); print('   leg', s, 'raised by', a.round()[::3]); R = turned(a)
    return R
def set_hand(R, s, e, m):
    """hand from its finger direction e and the direction m out of the palm"""
    e = unit(np.broadcast_to(e, (len(R), 3))); m = np.broadcast_to(m, (len(R), 3)); m = unit(m - e * (m * e).sum(1)[:, None]); R[:, ix[f'B_{s}_Hand']] = np.stack([-e, np.cross(m, -e), m], -1); return R
def bend_of(R, s):
    """(back-bend, sideways, roll) of the hand against the forearm, degrees"""
    f, h = ix[f'B_{s}_Forearm'], ix[f'B_{s}_Hand']; e = -R[:, f][:, :, 0]; eh, m = -R[:, h][:, :, 0], R[:, h][:, :, 2]; y = np.cross(m, eh); mf = unit(m - e * (m * e).sum(1)[:, None]); yf = np.cross(mf, e); g0 = BR[f].T @ BR[h][:, 2]; g0[0] = 0; G = R[:, f] @ (g0 / np.linalg.norm(g0)); roll = np.degrees(np.arctan2((np.cross(G, mf) * e).sum(1), (G * mf).sum(1))); return np.degrees(np.arctan2(-(eh * mf).sum(1), (eh * e).sum(1))), np.degrees(np.arcsin(np.clip((eh * yf).sum(1), -1, 1))), roll
def hand(R, s, dors, back=0., side=0.):
    """hand solved from the forearm: the back of the hand looks as near to dors as it can; back = degrees bent back, side = degrees sideways"""
    n = len(R); f = ix[f'B_{s}_Forearm']; e = -R[:, f][:, :, 0]; dors = np.broadcast_to(dors, e.shape); g = unit(dors - e * (dors * e).sum(1)[:, None]); g0 = -(BR[f].T @ BR[ix[f'B_{s}_Hand']][:, 2]); g0[0] = 0; G = R[:, f] @ (g0 / np.linalg.norm(g0)); Q = np.cross(e, G); a = np.arctan2((g * Q).sum(1), (g * G).sum(1)); a = np.unwrap(a); a -= 2 * math.pi * round(float(np.median(a)) / 2 / math.pi); a = np.radians(95) * np.tanh(a / np.radians(95)) if np.abs(a).max() > 1.2 else a; a = gaussian_filter1d(a, 1.2, mode='nearest'); g = G * np.cos(a)[:, None] + Q * np.sin(a)[:, None]
    b = np.radians(np.broadcast_to(back, n))[:, None]; eh = np.cos(b) * e + np.sin(b) * g; m = -(np.cos(b) * g - np.sin(b) * e); c = np.radians(np.broadcast_to(side, n))[:, None]; eh = np.cos(c) * eh + np.sin(c) * np.cross(m, eh); return set_hand(R, s, eh, m)
DIP = .65
def fingers(R, s, curl, thumb=(0, 0, 0)):
    """curl: degrees for the first and second joint of fingers 1..5 (the last joint follows the second); (n,5,2), (5,2) or a number; thumb: turn of the thumb's base (3) or (n,3)"""
    c = np.radians(np.broadcast_to(np.asarray(curl, float).reshape(-1, 1, 1) if np.ndim(curl) < 2 else curl, (len(R), 5, 2))); th = np.radians(np.broadcast_to(np.asarray(thumb, float), (len(R), 3)))
    for k in range(5):
        for j in range(2 if k == 0 else 3):
            i = ix[f'B_{s}_Finger{k + 1}{j + 1}']; g = 1 if k == 0 else np.sign(BR[i][:, 1] @ BR[ix[f'B_{s}_Finger31']][:, 1]); q = ry_(g * (c[:, k, j] if j < 2 else DIP * np.maximum(c[:, k, 1], 0)))
            if k == 0 and j == 0: q = Ro.from_rotvec(th).as_matrix() @ q
            R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i] @ q
    return R
def ry_(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (0, 1, 0))).as_matrix()
def twists(R):
    """the twist joints share the roll of the hand and of the upper arm"""
    for s in 'LR':
        f, h, c, u = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand', 'Clavicle', 'UpperArm')); _, _, a = bend_of(R, s); a = np.radians(a); a = np.unwrap(a); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(-.75 * a)
        Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); a = 1.5 * np.tanh(a / 1.5); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * a)
    return R
def low(R, root, sel=slice(None)): return r.skin(R, r.fk(R, root), sel)[..., 2].min(1)
FOOT = {}
def plant(R, root, w=1.):
    """both feet where Standing has them"""
    for s, q in (('L', 1), ('R', -1)):
        T = np.repeat(FOOT[s][0][None], len(R), 0); R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, np.broadcast_to([q * FOOT[s][2], -1., 0], T.shape), .999)
        for n in ('Foot', 'Toe0'): R[:, ix[f'B_{s}_{n}']] = FOOT[s][1][n]
    return R
def depth(R, root, s, idx, other, gap):
    """worst depth (gap - distance) of the vertices idx against the faces `other`, and the push direction, per frame"""
    X = r.skin(R, r.fk(R, root)); d_, n_ = np.zeros(len(R)), np.zeros((len(R), 3))
    for f in range(len(R)):
        d, i_, q, _, n = Tree(X[f], other).near(X[f][idx], .036); so = ((X[f][idx] - q) * n).sum(1); so = np.where(i_ < 0, 1, np.where(so < 0, -d, d)); a = np.maximum(gap - so, 0)
        if a.max() > 0: w = a ** 2; d_[f] = a.max(); n_[f] = unit((w[:, None] * n).sum(0) + 1e-12)
    return d_, n_
def guard(R, root, solve, w, it=8, gap=(.007, .004), sides='LR', loop=False, core=None):
    """moves hand targets and elbows until hands and sleeves keep clear; w (n) = share of the standing pose, there nothing moves"""
    log = []; core = CORE if core is None else core
    for q in range(it):
        worst = []; free = 1 - ss(.6, 1., w)
        for s in sides:
            p = r.fk(R, root); dh, nh = depth(R, root, s, HV[s], core, gap[0]); df, nf = depth(R, root, s, FORE[s], core, gap[1]); o = FA['R' if s == 'L' else 'L']; dx, nx = depth(R, root, s, HV[s], o, .008); worst.append(tuple(round(1000 * float((x * (free > .5)).max())) for x in (dh, df, dx)))
            a = nh * dh[:, None] + nx * dx[:, None] * .6; b = nf * df[:, None]
            if a.any() or b.any():
                md = 'wrap' if loop else 'nearest'; f_ = lambda x: gaussian_filter1d(x, 1.5, axis=0, mode=md) * 1.35 * free[:, None]; a, b = f_(a), f_(b); po = pole_of(R, root, s); Q = arm(R.copy(), root, s, p[:, ix[f'B_{s}_Hand']] + a + .35 * b, po + 1.8 * b + 1e-6); R = np.where((free > .001)[:, None, None, None], Q, R)
        R = solve(R); log.append(worst)
        if max(max(x) for x in worst) < 1: break
    print('   guard (mm short of the gap: hand, sleeve, other arm; L then R):', log, flush=True); return R

# ---- the crossbow: held by the right hand alone; its attitude is given, the hand and the arm follow (grip.json)
GRIP = json.loads((P / 'scripts/grip.json').read_text()); GR, GL = ({k: np.array(v) for k, v in GRIP[s].items()} for s in 'RL'); XB = np.c_[(-1., 0, 0), (0, 0, -1), (0, -1, 0)]
FIST = (GR['curl'], GR['thumb']); HOLD = (GL['curl'], GL['thumb'])
def bow(elev, yaw=0., roll=0.):
    """attitude of the crossbow, degrees: elevation of the muzzle, turn to her right, roll about the stock (string side to her right); arrays allowed"""
    e, y, q = (np.radians(np.atleast_1d(np.asarray(x, float))) for x in (elev, yaw, roll)); n = max(map(len, (e, y, q))); f = lambda a, v: Ro.from_rotvec(np.outer(np.broadcast_to(a, n), v)).as_matrix(); return f(-y, (0, 0, 1)) @ f(-e, (1, 0, 0)) @ XB @ f(q, (0, 0, 1))
def xpose(R, p):
    """crossbow axes and origin from the right hand"""
    H = ix['B_R_Hand']; return R[:, H] @ GR['R'], p[:, H] + np.einsum('nij,j->ni', R[:, H], GR['p'])
GR0 = {k: np.array(v) for k, v in GRIP['R0'].items()}; MID = attach.HC + attach.HA * .053; HM0, HM1 = GR0['p'] + GR0['R'] @ MID, GR['p'] + GR['R'] @ MID
import os
STAY = float(os.environ.get('STAY', '1'))                    # share of the shift that the hand goes to the crossbow: the butt keeps its distance to the upper arm
def carry(R, root, C, at, pole=(-.55, .55, -.6), tight=0.):
    """right arm for the crossbow with the axes C and the middle of its handle at `at`. The clips were made for the first, looser grip (R0): tight 0 keeps hand and arm where that grip had them, and the crossbow
    comes into the fist (17 mm, 5 degrees); tight 1 keeps the crossbow itself at its place (shot, ground), and the hand follows."""
    n = len(R); C = np.broadcast_to(C, (n, 3, 3)); k = np.broadcast_to(tight, n); Rh = mix(C @ GR0['R'].T, C @ GR['R'].T, k); W = np.broadcast_to(at, (n, 3)) - np.einsum('nij,nj->ni', Rh, HM0 + np.maximum(k, STAY)[:, None] * (HM1 - HM0)); R = arm(R, root, 'R', W, pole); R[:, ix['B_R_Hand']] = Rh; return fingers(R, 'R', *FIST)
def left_on(R, p):
    """the left hand's axes and wrist when it holds the fore-stock"""
    C, o = xpose(R, p); H = C @ GL['R'].T; return H, o - np.einsum('nij,j->ni', H, GL['p'])
def follow(R):
    """crossbow and quiver bones from their parents"""
    for b in ('Crossbow',): R[:, ix[b]] = R[:, ix['B_R_Hand']] @ BR[ix['B_R_Hand']].T @ BR[ix[b]]
    return R
