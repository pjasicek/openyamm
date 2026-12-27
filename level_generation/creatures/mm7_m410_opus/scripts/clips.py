"""Step 2d: the thief's clips. Walk, run and death take the donor's legs and trunk (work/donor.npz; which source clip is which stands in work/donor_clips.json, out of git), stand, attack, hit and
fidget are own keys on a small puppet: turns of pelvis, spine, chest, neck and head, wrists by two-bone IK, feet by plant.py. Then twist joints, fingers, shoulder caps, sack, sheath and dagger.
Reads work/rig.npz, writes work/clips.npz (30 fps, world matrices per joint; Attack also has the dagger's own channel at 120 per second) and prints the measurements. Run with claude_shared/gltf_venv.
clips.py [clip ...]: only these, the rest of clips.npz stays."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import plant, corpse, calm; g = np.load(P / 'work/rig.npz'); d = np.load(P / 'work/donor.npz'); SRC = json.loads((P / 'work/donor_clips.json').read_text()); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent']; Bp, BR = g['pos'], g['R']; NJ = len(NM)
dn = [str(x) for x in d['names']]; DJ = [dn.index(str(x)) if str(x) else -1 for x in g['donor']]; V, W, F_ = g['v'], g['w'], g['f']; PARTS = [str(x) for x in g['parts']]; part = np.array(PARTS)[g['part']]; HR, HP = g['hand_R'], g['hand_p']
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-9)
def about(ax, a): return Ro.from_rotvec(np.outer(np.atleast_1d(a), ax)).as_matrix()
rx, ry, rz = (lambda a, v=v: about(v, a) for v in np.eye(3))
loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def skin(R, p, sel=slice(None)):
    A = R @ BR.transpose(0, 2, 1)[None]; t = p - np.einsum('njab,jb->nja', A, Bp); w = W[sel]; return np.einsum('vj,njab,vb->nva', w, A, V[sel], optimize=True) + np.einsum('vj,nja->nva', w, t, optimize=True)
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
def interp(R, w0, w1): return R
# --- finishing: joints that follow from the others
ROLL = {}
def twists(R):
    for s in 'LR':
        c, u, f, h = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); Q = lambda i: R[:, i] @ BR[i].T
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, u], Q(u) @ Q(c).transpose(0, 2, 1), R[:, u]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_UpperArmTwist']] = R[:, u] @ rx(-.55 * a); b = a
        a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, f], Q(h) @ Q(f).transpose(0, 2, 1), R[:, f]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, ix[f'B_{s}_ForearmTwist']] = R[:, f] @ rx(.8 * a); ROLL[s] = tuple(int(round(math.degrees(x))) for x in (b.min(), b.max(), a.min(), a.max()))
    return R
FIST = {k: np.array(v) for k, v in json.loads((P / 'work/grip_close.json').read_text())['turn'].items()}
OPEN = {}                                                  # half open: straighter at the knuckles than modelled for the skin, a little more bent at the tips (degrees)
for s in 'LR':
    for f_, a_ in zip('1234', (-16, -11, -8, -4)):
        for k_, more in (('', 0), ('1', 10), ('2', 18)): i_ = ix[f'B_{s}_Finger{f_}{k_}']; x_ = np.cross(-BR[i_][:, 0], BR[ix[f'B_{s}_Hand']][:, 2]); OPEN[f'B_{s}_Finger{f_}{k_}'] = unit(x_) * math.radians(a_ + more)
def fingers(R, fist=0., spread=(0., 0.)):
    """fist: 0 to 1 per frame, the right hand closed round the grip. spread: 0 to 1, fingers stretched and fanned (left, right)."""
    n = len(R); fist = np.broadcast_to(fist, n)
    for i, n_ in enumerate(NM):
        if 'Finger' not in n_: continue
        s = n_[2]; h = ix[f'B_{s}_Hand']; q = np.repeat((OPEN[n_] if n_ in OPEN else np.zeros(3))[None], n, 0); f_ = int(n_[10]); sp = np.broadcast_to(spread['LR'.index(s)], n)[:, None]
        if f_: a = np.cross(-BR[i][:, 0], BR[h][:, 2]); q = q - unit(a) * math.radians((12, 26, 38)[len(n_) - 11]) * sp + BR[h][:, 2] * (1 if s == 'L' else -1) * math.radians((-9, -2, 5, 12)[f_ - 1]) * -sp * 1.
        rot = Ro.from_rotvec(q)
        if s == 'R' and fist.max() > 0: rot = Ro.from_rotvec((Ro.from_rotvec(np.repeat(FIST[n_][None], n, 0)) * rot.inv()).as_rotvec() * fist[:, None]) * rot
        R[:, i] = R[:, h] @ BR[h].T @ rot.as_matrix() @ BR[i]
    return R
def caps(R):
    """The shoulder cap goes with 74 % of the arm's swing (never its roll) and keeps 1.5 times as much of the way down as up: it must not stand in the collar."""
    for s, k in (('L', 1), ('R', -1)):
        c, u = ix[f'B_{s}_Clavicle'], ix[f'B_{s}_UpperArm']; Q = R[:, c] @ BR[c].T; a = np.einsum('nij,j->ni', Q, -BR[u][:, 0]); b = -R[:, u][:, :, 0]; x = np.cross(a, b); l = np.linalg.norm(x, axis=1); an = np.arctan2(l, (a * b).sum(1)); an = np.where(an > 1.0, 1.0 + .5 * np.tanh((an - 1.0) / .5), an); R[:, ix[f'Cap_{s}']] = Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * (an * .74)[:, None]).as_matrix() @ Q
    return R
TROU = {s: (part == 'Trousers') & (V[:, 0] * k > .03) & (V[:, 2] < 1.02) for s, k in (('L', 1), ('R', -1))}; FN = np.zeros_like(V); _f = np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]]); [np.add.at(FN, F_[:, i], _f) for i in range(3)]; FN = unit(FN)
def surface(R, p, sel): X = skin(R, p, sel); N = np.einsum('nvij,vj->nvi', np.einsum('vj,njab->nvab', W[sel], R @ BR.transpose(0, 2, 1)), FN[sel]); return X, N
SHP = V[(part == 'Sheath') & (V[:, 2] < Bp[ix['Sheath']][2] - .03)]; SHP = np.concatenate([SHP] + [SHP * (1 - q) + np.roll(SHP, 8, 0) * q for q in (.33, .67)]); SAP = V[(part == 'Sack') & (V[:, 2] < 1.05)]
def smooth(x, loop, s=1.3): return gaussian_filter1d(x[:-1], s, axis=0, mode='wrap')[np.r_[0:len(x) - 1, 0]] if loop else gaussian_filter1d(x, s, axis=0, mode='nearest')
TRW = lambda R, p, j: (.45 * (p[:, ix['B_Pelvis']] + np.einsum('nij,j->ni', R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T, Bp[j] - Bp[ix['B_Pelvis']])) + .55 * (p[:, ix['B_Spine']] + np.einsum('nij,j->ni', R[:, ix['B_Spine']] @ BR[ix['B_Spine']].T, Bp[j] - Bp[ix['B_Spine']])))      # a point of the belt
def push(X, N, H, base, at, lat, ax, floor=False):
    """The least swing (degrees about ax) and shift (mm along lat) that clears the points H (relative to the joint, rest pose) from the surface."""
    G = sorted([(g_, m_) for g_ in np.arange(0, 45, 2.) for m_ in np.arange(0, 41, 5.)], key=lambda q: q[0] / 10 + q[1] / 9); T = cKDTree(X); best = (-9, 0, 0)
    for g_, m_ in G:
        z = H @ (Ro.from_rotvec(math.radians(g_) * ax).as_matrix() @ base).T + at + lat * m_ / 1000; h, j = T.query(z, k=3); dd = ((z[:, None] - X[j]) * N[j]).sum(2).max(1).min()
        if dd > best[0]: best = (dd, g_, m_)
        if dd > .003: break
    return best
INFO = {'out': []}
def sheath(R, p, loop, aim=None):
    """The sheath hangs from the belt at the left hip, goes with a good part of the thigh's swing and is pushed out by it. aim (n,3 with a weight in the last column): while the blade is half in it, it points along the blade."""
    i, t, a = ix['Sheath'], ix['B_L_Thigh'], ix['B_Pelvis']; A, B_ = Ro.from_matrix(R[:, a] @ BR[a].T), Ro.from_matrix(R[:, t] @ BR[t].T); base = (A * Ro.from_rotvec((A.inv() * B_).as_rotvec() * [.70, .5, .6])).as_matrix(); at = TRW(R, p, i); n = len(R)
    if aim is not None:
        d0 = np.einsum('nij,j->ni', base, BR[i][:, 1]); x = np.cross(d0, aim[:, :3]); l = np.linalg.norm(x, axis=1); base = Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * (np.arctan2(l, (d0 * aim[:, :3]).sum(1)) * aim[:, 3])[:, None]).as_matrix() @ base
    X, N = surface(R, p, TROU['L']); lat = (R[:, a] @ BR[a].T)[:, :, 0]; dw = np.einsum('nij,j->ni', base, BR[i][:, 1]); ax = unit(np.cross(dw, lat)); o = np.array([push(X[f], N[f], SHP - Bp[i], base[f], at[f], lat[f], ax[f]) for f in range(n)]); INFO['out'].append(('sheath deg, mm', o[:, 1:].max(0).tolist(), 'still in mm', round(max(0, -1000 * o[:, 0].min()), 1)))
    q = maximum_filter1d(o[:, 1:], 3, axis=0, mode='wrap' if loop else 'nearest'); q = smooth(q, loop); R[:, i] = Ro.from_rotvec(ax * np.radians(q[:, :1])).as_matrix() @ base @ BR[i]; p[:, i] = at + lat * q[:, 1:] / 1000; return R, p
SK = {}
def sack(R, p, loop):
    """A full little sack on a cord: a damped pendulum from its tied neck, kept off trousers and floor."""
    i, a = ix['Sack'], ix['B_Pelvis']; n = len(R); c0 = SAP.mean(0) - Bp[i]; L = np.linalg.norm(c0); at = TRW(R, p, i); S = 4; dt = 1 / 30 / S; order = list(range(n - 1)) * 5 + [n - 1] if loop else list(range(n)); X, N = surface(R, p, TROU['R']); T = [cKDTree(x) for x in X]; Q = R[:, a] @ BR[a].T; low = (V[part == 'Sack'] - Bp[i])
    x = at[order[0]] + (c0 if loop or 'x' not in SK else SK['x']); xo = x.copy(); D = np.zeros((n, 3))
    def keep(x, f, an):
        for _ in range(3):
            h, j = T[f].query(x, k=4); dd = ((x - X[f][j]) * N[f][j]).sum(1).max(); need = .0715
            if dd < need and h[0] < .16: x = x + unit(N[f][j].mean(0)) * (need - dd)
            x[2] = max(x[2], .100); x = an + unit(x - an) * L
        return x
    for _ in range(200): x = keep(x + (x - xo) * .9 + np.array([0, 0, -9.8]) * dt * dt, order[0], at[order[0]]); xo = x.copy()
    for c, f in enumerate(order):
        if c:
            f0 = order[c - 1] % (n - 1) if loop else order[c - 1]
            for s in range(S): an = at[f0] + (at[f] - at[f0]) * (s + 1) / S; v = (x - xo) * .955; xn = keep(x + v + np.array([0, 0, -9.8]) * dt * dt, f, an); xo, x = x, xn
        D[f] = x - at[f]
    v_ = Q @ c0 + 0; v_ = unit(.35 * unit(v_) + .65 * np.array([0, 0, -1.])); D = unit(D); x_ = np.cross(v_, D); l = np.linalg.norm(x_, axis=1); an_ = np.arctan2(l, (v_ * D).sum(1)); D = L * np.einsum('nij,nj->ni', Ro.from_rotvec(x_ / np.maximum(l, 1e-9)[:, None] * (.30 * np.tanh(an_ / .30))[:, None]).as_matrix(), v_)      # full and heavy: at most 17 degrees from where it hangs
    for f in range(n): D[f] = keep(at[f] + D[f], f, at[f]) - at[f]
    D = smooth(D, loop, 1.2)
    if loop: D[-1] = D[0]
    if loop and 'x' not in SK: SK['x'] = D[0].copy()
    if not loop: w = np.exp(-(np.arange(n) / 3.) ** 2)[:, None]; D = D * (1 - w) + SK['x'] * w
    for f in range(n): b = Q[f] @ c0; x_ = np.cross(b, D[f]); l = np.linalg.norm(x_); R[f, i] = Ro.from_rotvec(x_ / max(l, 1e-9) * math.atan2(l, b @ D[f])).as_matrix() @ Q[f] @ BR[i]
    p[:, i] = at; return R, p
DG = BR[ix['Sheath']].T @ (Bp[ix['Dagger_Sheathed']] - Bp[ix['Sheath']])      # the dagger in the sheath: same axes, 64 mm above its mouth
def finish(name, R, root, loop=False, fist=0., spread=(0., 0.), aim=None, dagger=None, floor=False):
    R = caps(fingers(twists(R), fist, spread)); p = fk(R, root); R, p = sheath(R, p, loop, aim); R, p = sack(R, p, loop); D, E, S, h = (ix[x] for x in ('Dagger', 'Dagger_Sheathed', 'Sheath', 'B_R_Hand')); R[:, E] = R[:, S]; p[:, E] = p[:, S] + np.einsum('nij,j->ni', R[:, S], DG)
    if floor:
        for s_ in 'LR':                                    # a cap that would go into the floor is pushed up along with its hinge
            i_ = ix[f'Cap_{s_}']; m_ = part == f'Cap.{s_}'; zz = skin(R, p, np.char.startswith(part, f'Cap.{s_}'))[..., 2].min(1); p[:, i_, 2] += smooth(np.maximum(0, .002 - zz), False, .8); up_ = np.maximum(0, .001 - skin(R, p, np.char.startswith(part, f'Cap.{s_}'))[..., 2].min(1)); p[:, i_, 2] += up_
    R[:, D] = R[:, h] @ HR; p[:, D] = p[:, h] + np.einsum('nij,j->ni', R[:, h], HP); m = np.zeros(len(R), bool) if dagger is None else dagger; R[~m, D] = 0; R[m, E] = 0; CL[name + '|hold'] = m      # two daggers, one of them at size 0: in R as here, as a step of scale in the game
    if loop: R[-1], p[-1] = R[0], p[0]
    CL[name + '|R'], CL[name + '|p'] = R, p; s = skin(R, p); z = s[..., 2]; J = np.linalg.norm(np.diff(p[:, [ix[x] for x in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_R_Hand', 'B_L_Hand')]], axis=0), axis=2) * 1000
    INFO[name] = {'frames': len(R), 's': round((len(R) - 1) / 30, 3), 'low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'height0': round(float(z[0].max() - z[0].min()), 3), 'max step mm pelvis/chest/head/RH/LH': J.max(0).round().astype(int).tolist(), 'roll UA lo hi, FA lo hi': dict(ROLL)}; return R, p
# --- the puppet
TRUNK = ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Neck', 'B_Head')
def turn(a): a = np.radians(np.atleast_2d(a)); return rz(a[:, 0]) @ rx(a[:, 1]) @ ry(a[:, 2])      # degrees: + to his left, + forward, + to his left side
def track(keys, t, sm=0.):
    """keys: [(time, values...)]; monotone cubic, no overshoot; sm: extra smoothing in frames."""
    k = np.array([np.ravel(np.hstack(x)) for x in keys], float); k = np.concatenate([k[:1], k, k[-1:]]); k[0, 0] -= .08; k[-1, 0] += .08; y = PchipInterpolator(k[:, 0], k[:, 1:], axis=0)(np.clip(t, k[1, 0], k[-2, 0])); return gaussian_filter1d(y, sm, axis=0, mode='nearest') if sm else y
def rtrack(keys, t, sm=0.):                                # rotations: along the shortest way, eased by the same monotone curve
    T = np.array([k[0] for k in keys]); M = Ro.from_matrix(np.array([k[1] for k in keys])); q = M.as_quat()
    for i in range(1, len(q)): q[i] *= np.sign(q[i] @ q[i - 1]) or 1
    y = PchipInterpolator(T, q, axis=0)(np.clip(t, T[0], T[-1])); y = gaussian_filter1d(y, sm, axis=0, mode='nearest') if sm else y; return Ro.from_quat(unit(y)).as_matrix()
def hand_(s, F, T):                                        # fingers along F, thumb side towards T
    F = unit(np.asarray(F, float)); T = np.asarray(T, float); T = unit(T - F * (T @ F)); return np.stack([-F, T, np.cross(T, F)], -1) if s == 'R' else np.stack([-F, -T, np.cross(F, T)], -1)
def arm(R, p, s, wrist, pole, hand):
    """Two-bone IK: wrist (n,3), pole = where the elbow points, hand = world rotation of the hand joint."""
    u, f, h = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); a, b = np.linalg.norm(Bp[f] - Bp[u]), np.linalg.norm(Bp[h] - Bp[f]); H = p[:, u]; D = wrist - H; l = np.linalg.norm(D, axis=1); lim = .992 * (a + b); lk = lim - .012 * np.logaddexp(0, (lim - l) / .012); D = unit(D); e = unit(pole - (pole * D).sum(1)[:, None] * D); c = np.clip((a * a + lk * lk - b * b) / (2 * a * lk), -1, 1); E = H + D * (a * c)[:, None] + e * (a * np.sqrt(1 - c * c))[:, None]; w = H + D * lk[:, None]; y = np.cross(D, e)
    for i, v in ((u, unit(E - H)), (f, unit(w - E))): x = -v; yy = unit(y - x * (x * y).sum(1)[:, None]); R[:, i] = np.stack([x, yy, np.cross(x, yy)], -1)
    R[:, h] = hand; INFO.setdefault('reach', {}); INFO['reach'][s] = max(INFO['reach'].get(s, 0), round(1000 * float((l - lk).max()))); return R
def hang(s, out, back, bend, fore_out, thumb=(0, -1, 0), wr=0.):
    """A hanging arm as directions in the chest's frame: upper arm (degrees out, back), elbow bend (degrees forward), forearm out."""
    k = 1 if s == 'L' else -1; o, b_ = math.radians(out), math.radians(back); u = unit(np.array([k * math.sin(o), math.sin(b_), -math.cos(o)])); f = unit(np.array([k * math.sin(math.radians(fore_out)), -math.sin(math.radians(bend - back)), -math.cos(math.radians(bend - back))])); return u, f, thumb, wr
def hung(R, p, s, u, f, thumb, wr=0., frame=None):
    """Applies hang(): u, f (n,3) directions in the chest frame; wr: how far the hand tips forward against the forearm, radians."""
    n = len(R); ch = ix['B_Spine1']; Q = R[:, ch] @ BR[ch].T if frame is None else frame; u, f, th = (np.einsum('nij,nj->ni', Q, np.broadcast_to(x, (n, 3))) for x in (u, f, thumb)); y = unit(np.cross(f, u)); iu, iff, ih = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand'))
    for i, v in ((iu, unit(u)), (iff, unit(f))): x = -v; yy = unit(y - x * (x * y).sum(1)[:, None]); R[:, i] = np.stack([x, yy, np.cross(x, yy)], -1)
    F = unit(unit(f) + np.broadcast_to(wr, n)[:, None] * unit(th - (th * unit(f)).sum(1)[:, None] * unit(f))); R[:, ih] = np.stack([hand_(s, F[i], th[i]) for i in range(n)]); return R
def body(t, move, pelvis, spine, chest, neck, head, clav=None):
    """All (n,3) in degrees (turn()); move: metres from the rest pelvis. Legs start as in the stand."""
    n = len(t); R = np.repeat(BR[None], n, 0)
    for j, a in zip(TRUNK, (pelvis, spine, chest, neck, head)): R[:, ix[j]] = turn(np.broadcast_to(a, (n, 3))) @ BR[ix[j]]
    Q = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; c = np.zeros((n, 4)) if clav is None else np.broadcast_to(clav, (n, 4))      # left up, left forward, right up, right forward
    for s, k, q in (('L', 1, 0), ('R', -1, 2)): i = ix[f'B_{s}_Clavicle']; R[:, i] = Q @ ry(-k * np.radians(c[:, q])) @ rz(-k * np.radians(c[:, q + 1])) @ BR[i]
    Y = rz(np.radians(np.broadcast_to(pelvis, (n, 3))[:, 0]))
    for s in 'LR':
        for x in ('Thigh', 'Calf'): R[:, ix[f'B_{s}_{x}']] = Y @ BR[ix[f'B_{s}_{x}']]
    return R, Bp[0] + np.broadcast_to(move, (n, 3))
CL = dict(np.load(P / 'work/clips.npz').items()) if len([x for x in sys.argv[1:] if x[0] != '-']) and (P / 'work/clips.npz').exists() else {}
ONLY = [x for x in sys.argv[1:] if x[0] != '-']; wanted = lambda n: not ONLY or n in ONLY or n == 'Standing'
FEET = plant.Planter(g, fk); FOOT = {'L': (.260, -.150, math.radians(13)), 'R': (-.255, -.105, math.radians(-15))}      # the stand: feet .5 m apart, outside the hips, the left one a little ahead
def feet(R, roll, yaw=None):                                # the donor side of plant.py for own keys: foot roll (heel up, degrees) and direction per frame
    n = len(R)
    for s in 'LR':
        r = np.radians(np.broadcast_to(roll[s], n)); y = np.broadcast_to(FOOT[s][2] if yaw is None else yaw[s], n); Q = rz(y); R[:, ix[f'B_{s}_Foot']] = Q @ rx(r) @ BR[ix[f'B_{s}_Foot']]; R[:, ix[f'B_{s}_Toe0']] = Q @ rx(np.minimum(r, 0)) @ BR[ix[f'B_{s}_Toe0']]
    return R
exec((P / 'scripts/moves.py').read_text())
np.savez_compressed(P / 'work/clips.npz', **CL); print('pushed out:', INFO.pop('out')); print('reach past the arm, mm', INFO.pop('reach', None)); [print(k, v) for k, v in INFO.items()]; print('feet', {k: v for k, v in FEET.log.items() if isinstance(k[-1], str) or k[0] in ('Attack', 'Fidget')})
