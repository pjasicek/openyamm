"""Tools for the clips: leg and arm IK, the hand solved from the forearm, planted feet, and a guard that keeps hands and arms out of the body, measured on the real mesh at every frame."""
import math, json
import numpy as np
from pathlib import Path
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
import rt
from rt import ss, unit, twist, rx, ry, rz, P
from geo import Tree
r = rt.Rig('work/rig.npz'); ix, NM, BR, Bp, loc = r.ix, r.NM, r.BR, r.Bp, r.loc; D = {}
PT = np.array([str(x) for x in r.g['parts']])[r.g['part']]; BASE = np.array([x.split('.')[0] for x in PT]); F = r.g['f']; ARM = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}
AW = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_Forearm', f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}
HB = {s: r.W[:, [i for i, x in enumerate(NM) if x.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) for s in 'LR'}
_j = lambda *k: r.W[:, [i for i, x in enumerate(NM) if x.startswith(k)]].sum(1)
SKIN = BASE == 'Skin'; SOLES = {s: SKIN & (_j(f'B_{s}_Foot', f'B_{s}_Toe0') > .5) & (r.V[:, 2] < .09) for s in 'LR'}; SOLE = SOLES['L'] | SOLES['R']; HV = {s: np.nonzero(SKIN & (HB[s] > .5))[0] for s in 'LR'}; FORE = {s: np.nonzero(SKIN & (HB[s] <= .5) & (AW[s] > .45))[0] for s in 'LR'}; _arm = np.maximum(ARM['L'], ARM['R'])
CORE = F[np.isin(BASE[F[:, 0]], ('Skin', 'Trousers', 'Belt')) & (_arm[F].max(1) < .3)]; TORSO = F[(BASE[F[:, 0]] == 'Skin') & (_arm[F].max(1) < .3) & (r.V[F].min(1)[:, 2] > .90)]
FA = {s: F[(BASE[F[:, 0]] == 'Skin') & (ARM[s][F].min(1) > .6)] for s in 'LR'}
DK = json.loads((P / 'work/donor_clips.json').read_text()) if (P / 'work/donor_clips.json').exists() else {}      # key -> donor and its clip; not in git
SOLID = np.nonzero(np.isin(BASE, ('Skin', 'Trousers')))[0]
TRUNK = SKIN & (_arm < .3) & (r.V[:, 2] > .90) & (r.V[:, 2] < 1.52)          # what he lies on
def don(k):
    """the donor of a key of work/donor_clips.json: get(warp, ...) samples its clip"""
    rig, clip = DK[k]; D[rig] = D.get(rig) or rt.Donor(r, rig); return D[rig], clip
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
def easy_pole(R, root, s, T, pole, loop=False, lam=.035, over=.0, step=3., span=99., turn=None):
    """elbow directions near `pole` that do not spin the upper arm about its own axis: the best path through all swivel angles (sum of spin squared + lam * swivel away from the wish squared; an elbow more than `over` m above its shoulder costs). First and last frame keep the wish."""
    n0 = len(R); p = r.fk(R, root); S = p[:, ix[f'B_{s}_UpperArm']]; T = np.broadcast_to(T, S.shape); pole = np.broadcast_to(np.asarray(pole, float), S.shape); sel = np.r_[np.arange(n0 - 1), np.arange(n0 - 1), np.arange(n0)] if loop else np.arange(n0); S, T, pole = S[sel], T[sel], pole[sel]; n = len(S); a, b = LEN(f'B_{s}_Forearm'), LEN(f'B_{s}_Hand')
    d = T - S; l = np.minimum(np.linalg.norm(d, axis=1), (a + b) * .994); d = unit(d); e = unit(pole - d * (pole * d).sum(1)[:, None]); g = np.cross(d, e); c = np.clip((a * a + l * l - b * b) / (2 * a * l), -1, 1)[:, None, None]; A = np.radians(np.arange(-span, span + 1e-6, step)); K = len(A); pl = e[:, None] * np.cos(A)[None, :, None] + g[:, None] * np.sin(A)[None, :, None]; U = d[:, None] * c + pl * np.sqrt(1 - c * c); h = np.cross(d[:, None], pl); h = unit(h)
    own = lam * np.degrees(A)[None] ** 2 + 4e4 * np.maximum(U[..., 2] * a - over, 0) ** 2 * 100; z0 = np.argmin(np.abs(A)); J = own[0].copy(); B_ = np.zeros((n, K), int)
    if not loop: J[:] = 1e12; J[z0] = 0
    for f in range(1, n):
        u, v_ = U[f - 1][:, None], U[f][None]; x = np.cross(u, v_); cs = (u * v_).sum(-1); hh = h[f - 1][:, None]; m = hh * cs[..., None] + np.cross(x, hh) + x * ((x * hh).sum(-1) / np.maximum(1 + cs, 1e-3))[..., None]; w = h[f][None]; tw = np.degrees(np.arctan2((np.cross(m, w) * v_).sum(-1), (m * w).sum(-1))); C = J[:, None] + tw ** 2; B_[f] = C.argmin(0); J = C.min(0) + own[f]
    k = z0 if not loop else int(J.argmin()); P_ = [k]
    for f in range(n - 1, 0, -1): k = B_[f, k]; P_.append(k)
    q = A[np.array(P_[::-1])]; q = q[n0 - 1:2 * n0 - 1] if loop else q; q = gaussian_filter1d(q, 1., mode='wrap' if loop else 'nearest'); q[-1] = q[0] if loop else 0; o = slice(n0 - 1, 2 * n0 - 1) if loop else slice(None); print('   elbow', s, 'swivel from the wish, degrees', np.degrees(q).round().astype(int).tolist()[::3]); return e[o] * np.cos(q)[:, None] + g[o] * np.sin(q)[:, None]
def kin(b):
    """a bone and everything below it"""
    o = [ix[b]]; [o.append(j) for j in range(len(NM)) if r.par[j] in o and j not in o]; return o
def lie(R, root, w):
    """the last pose laid down: the torso turned until it lies flat on its back, then head, arms and legs brought to the floor one after the other; w: share per frame"""
    from scipy.optimize import minimize
    E, e0 = R[-1:].copy(), root[-1:]; h = lambda Q: r.skin(Q, r.fk(Q, e0))[0][:, 2]; turn = lambda a, k=1.: rx(a[0] * k) @ ry(a[1] * k); W_ = r.g['w']; core = TRUNK; under = TRUNK; hip = TRUNK & (r.V[:, 2] < 1.03); top = under & (r.V[:, 2] > 1.18)
    def cost(a): z = h(turn(a) @ E); lr = [z[m_ & (r.V[:, 0] * q > .03)].min() for m_ in (hip, top) for q in (1, -1)]; return 1000 * float(abs(z[hip].min() - z[top].min()) + .5 * abs(lr[0] - lr[1]) + .5 * abs(lr[2] - lr[3]))      # hips and shoulders on the floor together, neither side higher
    a = minimize(cost, [0., 0.], method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-3, initial_simplex=[[0, 0], [.15, 0], [0, .1]])).x; R = np.stack([turn(a, k) @ R[f] for f, k in enumerate(w)]); E = turn(a) @ E; z0 = h(E)[under].min(); print('   lying: torso turned', np.degrees(a).round(1), 'deg')
    for b, far in (('B_Neck', 30), ('B_L_Thigh', 45), ('B_R_Thigh', 45), ('B_L_Calf', 14), ('B_R_Calf', 14), ('B_L_UpperArm', 70), ('B_R_UpperArm', 70), ('B_L_Forearm', 80), ('B_R_Forearm', 80)):
        own = W_[:, kin(b)].sum(1) > .6; tch = W_[:, kin(b[:4] + 'Hand')].sum(1) > .6 if 'Forearm' in b else own; p = r.fk(E, e0)[0];      # the hand must reach the floor, not only the elbow
        fa = 'Forearm' in b; k = kin(b[:4] + 'UpperArm') if fa else kin(b)      # the forearm sinks by rolling the whole arm: the elbow keeps its bend
        tip = p[ix['B_Head' if 'Neck' in b else b[:4] + ('Hand' if 'arm' in b.lower() else 'Foot')]] + ([0, 0, .1] if 0 else 0); d = tip - p[ix[b]]; d[2] = 0; ax = unit(p[ix[b]] - p[ix[b[:4] + 'UpperArm']]) if fa else np.cross(d / np.linalg.norm(d), [0, 0, 1.]); best = (9e9, 0, 0)
        for q in np.arange(-far, far + 1, 1.): Q = E.copy(); Q[:, k] = Ro.from_rotvec(ax * math.radians(q)).as_matrix() @ Q[:, k]; hz = h(Q); lo = hz[tch].min() - z0; best = min(best, (abs(lo - .001) + 10 * max(z0 - hz[own].min(), 0) + 4e-5 * abs(q), q, lo))
        q = math.radians(best[1]); E[:, k] = Ro.from_rotvec(ax * q).as_matrix() @ E[:, k]; R[:, k] = np.stack([Ro.from_rotvec(ax * q * x).as_matrix() for x in w])[:, None] @ R[:, k]; print('     ', b, best[1], 'deg, lowest', round(best[2] * 1000), 'mm over the back')
    return R, root
def legs_up(R, root, u):
    """after the impact no leg may hold the hips off the floor: every frame the thighs rise until the boots are level with the back; u: share per frame"""
    W_ = r.g['w']; core = np.nonzero(TRUNK)[0]; G_ = np.arange(0, 61, 3.)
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
def fingers(R, s, curl, spread=None):
    """curl: degrees for the first and second joint of fingers 1..5, closing from the modelled loose hand; (n,5,2) or (5,2) or a number"""
    c = np.radians(np.broadcast_to(np.asarray(curl, float).reshape(-1, 1, 1) if np.ndim(curl) < 2 else curl, (len(R), 5, 2)))
    for k in range(5):
        for j in range(2): i = ix[f'B_{s}_Finger{k + 1}{j + 1}']; g = 1 if k == 0 else np.sign(BR[i][:, 1] @ BR[ix[f'B_{s}_Finger31']][:, 1]); R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i] @ ry_(g * c[:, k, j])      # the roll of the little finger's last bone is turned over
        if k: i = ix[f'B_{s}_Finger{k + 1}3']; g = np.sign(BR[i][:, 1] @ BR[ix[f'B_{s}_Finger31']][:, 1]); R[:, i] = R[:, r.par[i]] @ BR[r.par[i]].T @ BR[i] @ ry_(g * .60 * c[:, k, 1])      # the last joint follows the middle one
    for k, q in (spread or {}).items(): i = ix[f'B_{s}_Finger{k}1']; o_ = R[:, i].copy(); ax_ = R[:, ix[f'B_{s}_Hand']][:, :, 2]; T_ = Ro.from_rotvec(ax_ * math.radians(q)).as_matrix(); ch = [ix[f'B_{s}_Finger{k}{j}'] for j in (1, 2, 3)]; R[:, ch] = np.einsum('nab,njbc->njac', T_, R[:, ch])      # sideways, about the line out of the palm
    return R
def ry_(a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), (0, 1, 0))).as_matrix()
def twists(R):
    """the twist joints share the roll of the hand and of the upper arm"""
    for s in 'LR':
        f, h, c, u = (ix[f'B_{s}_{x}'] for x in ('Forearm', 'Hand', 'Clavicle', 'UpperArm')); _, _, a = bend_of(R, s); a = np.radians(a); a = np.unwrap(a); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(-.75 * a)
        Q = lambda i: R[:, i] @ BR[i].T; a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); a = 1.5 * np.tanh(a / 1.5); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * a)
    return R
def low(R, root, sel=SOLID): return r.skin(R, r.fk(R, root), sel)[..., 2].min(1)
FOOT = {}
def foot_dir(R, s):
    """where the foot points seen from above, radians, + = her left; taken from the foot's side axis, so it also holds with the heel up"""
    i = ix[f'B_{s}_Foot']; v = np.einsum('nab,b->na', R[:, i] @ BR[i].T, [1., 0, 0]); g = Bp[ix[f'B_{s}_Toe0']] - Bp[i]; return np.arctan2(v[:, 1], v[:, 0]) + math.atan2(g[0], -g[1])
def knee_dir(p, s, R=None):
    """seen from above, degrees, + = her left of straight ahead: where the knee stands off the line from hip to ankle, and where the foot points"""
    h, c, f, o = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')); D = unit(f - h); e = c - h; e = e - D * (e * D).sum(1)[:, None]; g = o - f; return np.degrees(np.arctan2(e[:, 0], -e[:, 1])), np.degrees(np.arctan2(g[:, 0], -g[:, 1]) if R is None else foot_dir(R, s)), np.linalg.norm(e, axis=1)
def plant(R, root, lift=None):
    """both feet where Standing has them"""
    for s, q in (('L', 1), ('R', -1)):
        T = np.repeat(FOOT[s][0][None], len(R), 0) + (lift[s][0] if lift and s in lift else 0); up = lift[s][2] if lift and s in lift and len(lift[s]) > 2 else None
        if up is not None: g_ = FOOT[s][1]['Foot'] @ loc[ix[f'B_{s}_Toe0']]; T = T + g_ - np.einsum('nab,b->na', rx(up), g_)      # up: the heel leaves the floor, the toes stay
        D = unit(T - r.fk(R, root)[:, ix[f'B_{s}_Thigh']]); h = np.repeat(unit(np.array([q * FOOT[s][2], -1., 0]))[None], len(R), 0); h[:, 2] = -(h * D).sum(1) / D[:, 2]      # the knee keeps its angle to the foot, seen from above, whatever the hips do (rule and formula: knee= of mm8_m656_opus/scripts/plant.py)
        R = limb(R, root, f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot', T, unit(h), .999)
        for n in ('Foot', 'Toe0'): R[:, ix[f'B_{s}_{n}']] = rx(-lift[s][1] + (up if up is not None and n == 'Foot' else 0)) @ FOOT[s][1][n] if lift and s in lift else FOOT[s][1][n]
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
