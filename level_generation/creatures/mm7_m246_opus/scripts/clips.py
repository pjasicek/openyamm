"""Step 2d: the goblin soldier's clips from LoMM ORC (one extra from LoMM GOBLIN): the donor's world rotations on our joints, feet set by
leg IK where they stand, the sword hand solved from the forearm and a chosen blade direction, roll on the twist joints, plume, hair and
scabbard simulated. Reads work/rig.npz and donor_*.npz, writes work/clips.npz (30 fps, world matrices). Run with claude_shared/gltf_venv."""
import math, sys
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import P, NM, ix, PV, V, W, BR, Bp, g, skin
D = {k: np.load(P / f'work/donor_{k}.npz') for k in ('ORC', 'GOBLIN')}; par = g['parent']; DN = [str(x) for x in g['donor']]; NJ = len(NM); un = lambda x: x / np.linalg.norm(x, axis=-1, keepdims=True)
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bump(t, a, b, c, d): return ss(a, b, t) * (1 - ss(c, d, t))
def keys(t, *k):                                           # smooth curve through (time, value) keys, value a number or a vector
    return PchipInterpolator([x[0] for x in k], np.array([x[1] for x in k], float), axis=0)(np.clip(t, k[0][0], k[-1][0]))
RV = lambda v: Ro.from_rotvec(v).as_matrix()
def rot(ax, a): return RV(np.outer(np.atleast_1d(a), ax))
def twist(q): r = Ro.from_matrix(q).as_quat(); r = np.where(r[..., 3:] < 0, -r, r); return 2 * np.arctan2(r[..., 0], r[..., 3])
class Donor:
    def __init__(s, who):
        s.d = D[who]; s.n = [str(x) for x in s.d['names']]; i = lambda x: s.n.index('Bip01 ' + x); s.root = i('Pelvis') if 'Bip01 Pelvis' in s.n else i('Spine'); s.j = [-1 if not x else i('Spine') if x == 'Pelvis' else i(x) for x in DN]
        b = s.d['bind_p']; seg = lambda a, c: np.linalg.norm(b[i(a)] - b[i(c)]); leg = np.linalg.norm(Bp[ix['B_L_Thigh']] - Bp[ix['B_L_Calf']]) + np.linalg.norm(Bp[ix['B_L_Calf']] - Bp[ix['B_L_Foot']]); s.K = leg / (seg('L Thigh', 'L Calf') + seg('L Calf', 'L Foot')); s.P0 = s.d['Stand|p'][0, s.root]; print(who, 'leg ratio', round(s.K, 3))
    def clip(s, name, warp=None, close=0, dur=None):
        R, p, t = s.d[name + '|R'], s.d[name + '|p'], s.d[name + '|t']
        if close: R = np.concatenate([R, R[:1]]); p = np.concatenate([p, p[:1]]); t = np.r_[t, t[-1] + close]
        T_ = dur or (warp[-1][0] if warp else t[-1]); n = round(T_ * 30) + 1; tn = np.linspace(0, T_, n); q = np.clip(keys(tn, *warp) if warp else tn * t[-1] / T_, 0, t[-1])
        return np.stack([Slerp(t, Ro.from_matrix(R[:, j]))(q).as_matrix() for j in range(R.shape[1])], 1), np.stack([[np.interp(q, t, p[:, j, c]) for c in range(3)] for j in range(p.shape[1])], 0).transpose(2, 0, 1), tn
RISE = .065
ST = dict(stand=.225, gait=.154, run=.152, tilt=.30, waist=.58, walk=.06, sway=.42, blow=.62, bob=.58, rbob=.9, head=.36, nod=.50, rnod=.8)      # half distance of the ankles standing, walking, running (m); share kept of the pelvis' forward tilt, of the lower back's; of the walk's sideways lean and travel; of the attack's lean; of the bounce in walk and runs; of the head's own tilt, and nod in walk and runs
ST.update(__import__('json').loads((P / 'work/stance.json').read_text()) if (P / 'work/stance.json').exists() else {})
ORC, GOB = Donor('ORC'), Donor('GOBLIN'); loc = np.array([BR[par[i]].T @ (Bp[i] - Bp[par[i]]) if par[i] >= 0 else Bp[i] for i in range(NJ)])
SOLE = np.isin(PV, ('Boot.L', 'Boot.R', 'Sole.L', 'Sole.R')); JN = lambda *a: [ix[x] for x in a]
KIDS = {i: [k for k in range(NJ) if par[k] == i] for i in range(NJ)}
def below(i): o = [i]; [o.extend(below(k)) for k in KIDS[i]]; return o
SUB = {n: below(ix[n]) for n in NM}
def fk(R, root):
    p = np.zeros((len(R), NJ, 3))
    for i in range(NJ): p[:, i] = root if par[i] < 0 else p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], loc[i])
    return p
def follow(R, i): R[:, i] = R[:, par[i]] @ (BR[par[i]].T @ BR[i])                       # keeps its bind pose on the parent
def turn(R, n, q): i = SUB[n]; R[:, i] = np.einsum('nij,nkjl->nkil', q, R[:, i]); return R      # world rotation of a whole limb about its joint
def fingers(R, L=0.0, Rh=0.0):
    """Closes the fingers from the modelled pose, radians per joint (sword hand: modelled closed)."""
    for s, a in (('L', L), ('R', Rh)):
        for f in range(1, 6):
            for i in (1, 2, 3): j = ix[f'B_{s}_F{f}{i}']; follow(R, j); R[:, j] = R[:, j] @ RV(np.outer(np.broadcast_to(a, len(R)) * ((.35, .5, .4)[i - 1] if f == 1 else (.8, 1.0, .7)[i - 1]), (0, 1, 0)))
ROLL = {}
def rolls(R, s):
    u, f, h, ut, ft = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand', 'UpperArmTwist', 'ForearmTwist')); Q = lambda i: R[:, i] @ BR[i].T
    for a_, b_, o, k in ((u, ix[f'B_{s}_Clavicle'], ut, -.55), (f, None, ft, .8)):
        rel = Q(u) @ Q(b_).transpose(0, 2, 1) if b_ is not None else Q(h) @ Q(f).transpose(0, 2, 1); a = np.unwrap(twist(np.einsum('nji,njk,nkl->nil', R[:, a_], rel, R[:, a_]))); a -= 2 * math.pi * round(a.mean() / 2 / math.pi); R[:, o] = R[:, a_] @ rot((1, 0, 0), k * a)
    ROLL[s] = (round(math.degrees(a.min())), round(math.degrees(a.max())))
def pose(dn, R, p, lean=0.0, spread=0.0, up=.33, chest=-.13, side=1.0, sway=1.0, loop=False, head=None):
    """Donor pose on our joints. lean: extra bend forward growing up the spine (radians); up: head raised; spread: wider legs (degrees)."""
    n = len(R); o = np.zeros((n, NJ, 3, 3)); 
    for i, k in enumerate(dn.j): o[:, i] = R[:, k] if k >= 0 else 0
    for x, k in (('B_Head', 1), ('B_Neck', .45)): o[:, ix[x]] = o[:, ix[x]] @ RV([0, -up * k, 0])
    lean = np.broadcast_to(lean, n) + chest
    for s, k in (('L', 1), ('R', -1)):
        for x in ('Thigh', 'Calf'): i = ix[f'B_{s}_{x}']; o[:, i] = RV([0, -k * math.radians(spread), 0]) @ o[:, i]
    for i, x in enumerate(NM):
        f = .5 if x == 'B_Spine' else .55 if x == 'B_Head' else 1 if x in ('B_Spine1', 'B_Neck') or any(y in x for y in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else 0
        if f and dn.j[i] >= 0: o[:, i] = rot((1, 0, 0), lean * f) @ o[:, i]
    for s in 'LR': o[:, ix[f'B_{s}_ForearmTwist']] = o[:, ix[f'B_{s}_Forearm']]; o[:, ix[f'B_{s}_UpperArmTwist']] = o[:, ix[f'B_{s}_UpperArm']]
    return trunk(o, (p[:, dn.root] - dn.P0) * dn.K + [Bp[0, 0], Bp[0, 1], dn.K * dn.P0[2]], side, sway, loop, head)
def trunk(R, root, side=1.0, sway=1.0, loop=False, head=None):
    """The donor tips his pelvis forward by 20 degrees standing and 30 in the blow, which folds the thigh into the belly: the pelvis keeps a share of that tilt, the lower
    back more, the chest all. side and sway: share kept of the sideways lean and travel, about the mean of a loop or the first frame of a one-shot."""
    R, root = R.copy(), root.copy(); m = slice(None, -1) if loop else slice(0, 1); Q = lambda i: R[:, i] @ BR[i].T; ref = root[m, 0].mean(); root[:, 0] = ref + sway * (root[:, 0] - ref)
    for x, k in (('B_Pelvis', ST['tilt']), ('B_Spine', ST['waist'])): q = Q(ix[x]); u = q[:, :, 2]; a = np.arctan2(-u[:, 1], u[:, 2]); a = .5 * (a + np.sqrt(a * a + .03 ** 2)); R[:, ix[x]] = RV(q[:, :, 0] * (-(1 - k) * a * ss(.3, .8, u[:, 2]))[:, None]) @ R[:, ix[x]]
    if head:                                               # the head keeps a share (tilt, nod) of its own swing, the neck half of that saving: the face stays nearly level
        for x, c in (('B_Neck', .5), ('B_Head', 1.0)): u = Q(ix[x])[:, :, 2]; a = np.arctan2(u[:, 0], u[:, 2]); b = np.arctan2(-u[:, 1], u[:, 2]); h = 1 - c * (1 - head[0]); R[:, ix[x]] = rot((0, 1, 0), (h - 1) * (a - a[m].mean())) @ rot((1, 0, 0), c * (head[1] - 1) * (b - b[m].mean())) @ R[:, ix[x]]
    if side != 1:
        L = {}
        for x in ('B_Pelvis', 'B_Spine', 'B_Spine1', *(() if head else ('B_Neck', 'B_Head'))): u = Q(ix[x])[:, :, 2]; a = np.arctan2(u[:, 0], u[:, 2]); L[x] = rot((0, 1, 0), (side - 1) * (a - a[m].mean()))
        for i, x in enumerate(NM):
            q = L.get(x, L['B_Spine1'] if any(y in x for y in ('Clavicle', 'Arm', 'Forearm', 'Hand')) else None)
            if q is not None and 'Thigh' not in x: R[:, i] = q @ R[:, i]
    return R, root
def toes(R, p):
    """No toe joint in the donor: the toes stay level while the heel is up near the floor."""
    for s in 'LR':
        f, t = ix[f'B_{s}_Foot'], ix[f'B_{s}_Toe0']; follow(R, t); fw = R[:, f][:, :, 2]; a = np.arcsin(np.clip(-fw[:, 2], -1, 1)); k = ss(.34, .22, p[:, f, 2]); ax = un(np.cross(fw, [0, 0, 1.])); a = gf(np.clip(a, 0, .9) * k * .85, .6, mode='nearest'); R[:, t] = RV(ax * a[:, None]) @ R[:, t]
def legs(R, root, tgt, FR, w=1.0, pole=None):
    """Two-bone IK: ankle targets {s: (n,3)}, foot rotations {s: (n,3,3)}, weight; the knee points along pole[s], or keeps its own direction."""
    p = fk(R, root)
    for s in tgt:
        t, c, f = JN(f'B_{s}_Thigh', f'B_{s}_Calf', f'B_{s}_Foot'); w_ = np.broadcast_to(w, len(R))[:, None]; T_ = p[:, f] * (1 - w_) + tgt[s] * w_; H = p[:, t]; l1, l2 = np.linalg.norm(loc[c]), np.linalg.norm(loc[f]); d = T_ - H; L = np.linalg.norm(d, axis=1); Lc = np.minimum(L, (l1 + l2) * .9985); e = d / L[:, None]; kn = p[:, c] - H if pole is None else np.broadcast_to(pole[s], H.shape); kn = un(kn - (kn * e).sum(1)[:, None] * e); a = (l1 ** 2 - l2 ** 2 + Lc ** 2) / (2 * Lc); hh = np.sqrt(np.maximum(l1 ** 2 - a ** 2, 1e-8)); K_ = H + e * a[:, None] + kn * hh[:, None]
        for i, (A, B) in ((t, (H, K_)), (c, (K_, H + e * Lc[:, None]))):
            x = -un(B - A); y = R[:, i][:, :, 1]; h_ = np.cross(e, kn); y = y if pole is None else h_ * np.sign((h_ * y).sum(1).mean()); y = un(y - (y * x).sum(1)[:, None] * x); R[:, i] = np.stack([x, y, np.cross(x, y)], -1)
        if FR is not None: q = Ro.from_matrix(R[:, f]); R[:, f] = (q * Ro.from_rotvec((q.inv() * Ro.from_matrix(FR[s])).as_rotvec() * w_)).as_matrix()
    return R
CARRY = un(np.array([-.56, -.58, .59])); REST = math.radians(-28)      # at rest forearm and blade are turned outward together, so the front view shows the blade beside the arm
def soft(x, lo, hi, k=.12): return np.where(x > hi - k, hi - k + k * np.tanh((x - hi + k) / k), np.where(x < lo + k, lo + k + k * np.tanh((x - lo - k) / k), x))
def wield(R, b, lo=-.60, hi=.30, sm=.8):
    """The sword hand from the forearm and the wanted blade direction b: the hand stays in line with the forearm, the forearm rolls, the wrist only
    tips the blade towards the fingers (lo, sine) or back (hi). Then the roll joint and the sword."""
    f, h = JN('B_R_Forearm', 'B_R_Hand'); e = R[:, f][:, :, 0]; b = un(np.broadcast_to(b, e.shape)); s = (b * e).sum(1); pr = un(b - s[:, None] * e)
    if sm:                                                 # the roll about the forearm is smoothed in a frame carried along with it, so the hand never snaps round
        u = [un(np.cross(e[0], [.3, .2, .9]))]
        for i in range(1, len(e)): a = np.cross(e[i - 1], e[i]); l = np.linalg.norm(a); q = RV(a / (l + 1e-12) * math.atan2(l, e[i - 1] @ e[i])) @ u[-1]; u.append(un(q - (q @ e[i]) * e[i]))
        u = np.array(u); w = np.cross(e, u); r = np.unwrap(np.arctan2((pr * w).sum(1), (pr * u).sum(1))); q = gf(r, sm, mode='nearest'); k = np.minimum(1, np.minimum(np.arange(len(r)), np.arange(len(r))[::-1]) / 4); r = r * (1 - k) + q * k; pr = u * np.cos(r)[:, None] + w * np.sin(r)[:, None]; s = gf(s, sm * .5, mode='nearest') * k + s * (1 - k)
    d = np.arcsin(soft(s, lo, hi))[:, None]; y = np.cos(d) * pr + np.sin(d) * e; x = np.cos(d) * e - np.sin(d) * pr; R[:, h] = np.stack([x, y, np.cross(x, y)], -1); follow(R, ix['Sword']); return R
def spring(R, p, first, parent, loop, k=120., c=9., grav=.0, stiff=1.0, hit=None):
    """Hanging or springy strip: every joint end is drawn to its place in the parent's frame, lags behind and swings out; lengths are kept."""
    ids = [i for i, n in enumerate(NM) if n.startswith(first)]; pi = ix[parent]; n = len(R); m = len(ids); S = 8; dt = 1 / 30 / S; pts = [Bp[i] for i in ids] + [Bp[ids[-1]] - BR[ids[-1]][:, 0] * END[first]]; L = [np.linalg.norm(pts[q + 1] - pts[q]) for q in range(m)]; Q = R[:, pi] @ BR[pi].T; T_ = np.stack([np.einsum('nij,j->ni', Q, x - Bp[pi]) + p[:, pi] for x in pts], 1)
    order = list(range(n - 1)) * 3 + [n - 1] if loop else list(range(n)); x = T_[order[0]].copy(); v = np.zeros_like(x); out = np.zeros((n, m + 1, 3)); X_ = lambda f0, f1, u: T_[f0] * (1 - u) + T_[f1] * u
    kk = np.array([0] + [k / (1 + .55 * q) for q in range(m)])[:, None]
    def step(f0, f1, u, x, v):
        t = X_(f0, f1, u); a = kk * (t - x) + [0, 0, -grav]; v = (v + a * dt) * math.exp(-c * dt); xn = x + v * dt; xn[0] = t[0]
        for q in range(m): e = xn[q + 1] - xn[q]; xn[q + 1] = xn[q] + e / np.linalg.norm(e) * L[q]
        if hit is not None: xn = hit(xn, p[f0] * (1 - u) + p[f1] * u, R[f1], L, t)
        return xn, (xn - x) / dt
    for _ in range(60 * S): x, v = step(order[0], order[0], 0, x, v)
    for q, f in enumerate(order):
        if q:
            f0 = order[q - 1]
            for s in range(S): x, v = step(f0, f if f or not loop else n - 1, (s + 1) / S, x, v)
        out[f] = x - x[0]
    sm = 1.5 if first == 'Hair' else .8; out = gf(out[:-1], sm, axis=0, mode='wrap')[np.r_[0:n - 1, 0]] if loop else gf(out, sm, axis=0, mode='nearest'); prev = R[:, pi] @ BR[pi].T
    for q, i in enumerate(ids):
        bx = prev @ BR[i]; a = -bx[:, :, 0]; b = un(out[:, q + 1] - out[:, q]); ax = np.cross(a, b); s = np.linalg.norm(ax, axis=1); an = np.arctan2(s, (a * b).sum(1)); R[:, i] = RV(ax / (s[:, None] + 1e-9) * an[:, None]) @ bx; prev = R[:, i] @ BR[i].T
    if loop: R[-1, ids] = R[0, ids]
    return R
END = {'Plume': .16, 'Hair': .07, 'Scabbard': .60}
def crest(x, p, R, L, t):
    """The plume whips up, back and sideways but not forward through the helmet, and stays off the back."""
    f = R[ix['B_Head']] @ BR[ix['B_Head']].T @ np.array([0, -1., .25]); f /= np.linalg.norm(f)
    for q in range(2, len(x)): d = (x[q] - t[q]) @ f; x[q] -= f * max(0, d - .004)
    return out_of([('B_Spine1', 'B_Neck', .185)])(x, p, R, L, t)
def out_of(caps):
    def f(x, p, R, L, t=None):
        for A, B, r in caps:
            a, b = p[ix[A]], p[ix[B]]; ab = b - a
            for q in range(1, len(x)):
                for w in ((1.0, .55) if len(x) == 2 else (1.0,)):
                    y = x[q - 1] * (1 - w) + x[q] * w; s = np.clip((y - a) @ ab / (ab @ ab), 0, 1); e = y - a - ab * s; l = np.linalg.norm(e)
                    if l < r: x[q] += e / l * (r - l) / w
        z = .02; x[1:, 2] = np.maximum(x[1:, 2], z); return x
    return f
def nape(x, p, R, L, t):
    """The hair leaves neck and back only backwards. Pushed out radially it sprang from side to side about the neck's axis, up to 170 degrees a frame."""
    a, b = p[ix['B_Spine1']], p[ix['B_Neck']]; b = b + (b - a) / np.linalg.norm(b - a) * .10; ab = b - a; ab2 = ab @ ab; bk = R[ix['B_Neck']] @ BR[ix['B_Neck']].T @ np.array([0, 1., 0]); bk = bk - ab * (bk @ ab / ab2); bk /= np.linalg.norm(bk)
    for q in range(1, len(x)):
        z = np.clip((x[q] - a) @ ab / ab2, 0, 1); e = x[q] - a - ab * z; e = e - ab * (e @ ab / ab2); s = e @ bk; r = .125; o = np.sqrt(max(r * r - max(e @ e - s * s, 0), 0))
        if s < o: x[q] += bk * (o - s)
        d = x[q] - x[q - 1]; x[q] = x[q - 1] + d / np.linalg.norm(d) * L[q - 1]
    return out_of([('B_L_Clavicle', 'B_L_UpperArm', .075), ('B_R_Clavicle', 'B_R_UpperArm', .075)])(x, p, R, L, t)
CL, INFO = {}, {}
def put(name, R, root, loop=False, hand=.45, lh=None):
    p = fk(R, root); fingers(R, hand if lh is None else lh); toes(R, p); rolls(R, 'L'); rolls(R, 'R'); c, u, q = JN('B_L_Clavicle', 'B_L_UpperArm', 'Pauldron'); Q = lambda i: R[:, i] @ BR[i].T; Qc, Qu = Q(c), Q(u)
    a0 = -BR[u][:, 0]; a = np.einsum('nji,njk,k->ni', Qc, Qu, a0); ax = np.cross(a0, a); s = np.linalg.norm(ax, axis=1); an = np.arctan2(s, a @ a0); R[:, q] = Qc @ RV(ax / (s[:, None] + 1e-9) * (an * .24)[:, None]) @ BR[q]      # the shoulder plate takes part of the arm's swing, none of its roll
    R = spring(R, p, 'Plume', 'B_Head', loop, k=420, c=11, grav=0, hit=crest); R = spring(R, p, 'Hair', 'B_Head', loop, k=130, c=14, grav=6, hit=nape); R = spring(R, p, 'Scabbard', 'B_Pelvis', loop, k=60, c=6, grav=5, hit=out_of([('B_L_Thigh', 'B_L_Calf', .135), ('B_L_Calf', 'B_L_Foot', .12)])); p = fk(R, root); CL[name + '|R'], CL[name + '|p'] = R, p
    b, s = skin(R, p); z = b[..., 2]; J_ = np.linalg.norm(np.diff(p[:, JN('B_Pelvis', 'B_Head', 'B_R_Hand', 'B_L_Hand')], axis=0), axis=2) * 1000; hd = R[:, ix['B_Head']][:, :, 2]; INFO[name] = {'gaze deg up': (round(math.degrees(math.asin(hd[:, 2].min()))), round(math.degrees(math.asin(hd[:, 2].max())))), 's': round((len(R) - 1) / 30, 3), 'body low mm': (round(z.min() * 1000), round(z.min(1).max() * 1000)), 'sword low mm': round(s[..., 2].min() * 1000), 'step mm pelvis/head/RH/LH': J_.max(0).round().astype(int).tolist(), 'roll': dict(ROLL)}
def sole_low(R, root): return skin_part(R, fk(R, root), SOLE)[..., 2].min(1)
def skin_part(R, p, sel): A = R @ BR.transpose(0, 2, 1); t = p - np.einsum('njab,jb->nja', A, Bp); return np.einsum('vj,njab,vb->nva', W[sel], A, V[sel], optimize=True) + np.einsum('vj,nja->nva', W[sel], t, optimize=True)
def mix(R, root, R0, r0, w):
    for j in range(NJ): a = Ro.from_matrix(R[:, j]); b = Ro.from_matrix(np.repeat(R0[j][None], len(R), 0)); R[:, j] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None])).as_matrix()
    return R, root * (1 - w[:, None]) + r0 * w[:, None]
# ---- standing: the donor's low stand, stretched breath, feet nailed down
R, p, t = ORC.clip('Stand', dur=2.6); R, root = pose(ORC, R, p, loop=True); [follow(R, i) for i in range(NJ) if DN[i] == '']; p = fk(R, root); toes(R, p); F0, FQ = {}, {}
for s in 'LR':
    f = ix[f'B_{s}_Foot']; fw = R[0, f][:, 2] * [1, 1, 0]; fw /= np.linalg.norm(fw); FQ[s] = np.c_[[0, 0, 1.], np.cross(fw, [0, 0, 1.]), fw]; F0[s] = np.r_[(1 if s == 'L' else -1) * ST['stand'] + root[0, 0], p[0, f, 1], Bp[f, 2]]; POLE = {**globals().get('POLE', {}), s: fw}
print('stand: feet', {k: v.round(3).tolist() for k, v in F0.items()}, 'pelvis z', root[0].round(3)); lowp = np.mean([R[0, ix[f'B_{s}_Foot']][2, 2] for s in 'LR']); root[:, 2] -= p[0, JN('B_L_Foot', 'B_R_Foot'), 2].mean() - Bp[ix['B_L_Foot'], 2] - RISE
def plant(R, root, off=None, tilt=None, w=1.0):
    """Feet at their standing places plus an offset (n,3) and a heel lift (radians, about the ball of the foot)."""
    n = len(R); off = off or {}; tilt = tilt or {}; tg, fr = {}, {}
    for s in 'LR':
        a = np.broadcast_to(tilt.get(s, 0.0), n); ball = np.array([0, 0, -Bp[ix[f'B_{s}_Foot'], 2] + .02]) + FQ[s][:, 2] * .155; ax = np.cross(FQ[s][:, 2], [0, 0, 1.]); q = rot(-ax, a); tg[s] = F0[s] + off.get(s, np.zeros((n, 3))) + ball - np.einsum('nij,j->ni', q, ball); fr[s] = q @ FQ[s]
    return legs(R, root, tg, fr, w, POLE)
R = plant(R, root); R = turn(R, 'B_R_Forearm', rot((0, 0, 1), np.full(len(R), REST))); R = wield(R, CARRY); put('Standing', R, root, True); S0, s0 = CL['Standing|R'][0].copy(), root[0].copy()
def ends(b, t, a=.15, z=.25): w = (ss(0, a, t) * (1 - ss(t[-1] - z, t[-1], t)))[:, None]; return un(CARRY * (1 - w) + b * w)
def arm(R, s, fwd=0, out=0):
    n = len(R); k = 1 if s == 'L' else -1; return turn(R, f'B_{s}_UpperArm', RV(np.c_[-np.broadcast_to(fwd, n), -k * np.broadcast_to(out, n), np.zeros(n)]))
def once(dn, src, warp=None, dur=None, ein=.12, eout=.25, out=True, **kw):
    R, p, t = dn.clip(src, warp, dur=dur); kw = {k: np.interp(t, *zip(*v)) if isinstance(v, list) else v for k, v in kw.items()}; R, root = pose(dn, R, p, **kw); [follow(R, i) for i in range(NJ) if DN[i] == '']; root[:, 2] += s0[2] - (root[0, 2] if dn is ORC else root[0, 2]); w = 1 - ss(0, ein, t); w = np.maximum(w, ss(t[-1] - eout, t[-1], t)) if out else w; R, root = mix(R, root, S0, s0, w); return R, root, t
def reach(R, root, off=None):
    """Lowers the pelvis where a straight leg would not reach the foot's place."""
    L = np.linalg.norm(loc[ix['B_L_Calf']]) + np.linalg.norm(loc[ix['B_L_Foot']]); p = fk(R, root); dz = np.zeros(len(R))
    for s in 'LR': h = p[:, ix[f'B_{s}_Thigh']]; T_ = F0[s] + ((off or {}).get(s, 0)); r = np.linalg.norm((h - T_)[:, :2], axis=1); dz = np.maximum(dz, h[:, 2] - np.broadcast_to(T_, h.shape)[:, 2] - np.sqrt(np.maximum((L * .992) ** 2 - r ** 2, .01)))
    root = root.copy(); root[:, 2] -= gf(np.maximum(dz, 0), 1.0, mode='nearest'); return root
def gait(name, src, close, dur, base, share, spread=2.0, fl='loop', armout=.05, lean=0.0, up=.22, stride=1.0, fly=1.0, half=.154, side=1.0, sway=1.0, bob=1.0, nod=1.0):
    R, p, t = ORC.clip(src, close=close, dur=dur); R, root = pose(ORC, R, p, spread=spread, up=up, lean=lean, side=side, sway=sway, loop=True, head=(ST['head'], nod)); [follow(R, i) for i in range(NJ) if DN[i] == '']; b = R[:, ix['B_R_Hand']][:, :, 1]; b = gf(b[:-1], 1.5, axis=0, mode='wrap')[np.r_[0:len(b) - 1, 0]]; R = arm(R, 'R', out=armout); R = wield(R, un(base + share * (b - b.mean(0)))); root[:, :2] -= root[:-1].mean(0)[:2] - s0[:2]
    if stride != 1: z = sole_low(R, root); z -= z.min(); root[:, 2] -= gf((1 - fly) * z[:-1], 1.0, mode='wrap')[np.r_[0:len(z) - 1, 0]]      # shorter steps from the donor's bounding run, less time in the air
    q = fk(R, root); tg, FR, PO = {}, {}, {}                # the ankles go to a set distance from each other, the knees point where the feet point
    for x, k in (('L', 1), ('R', -1)):
        i = ix[f'B_{x}_Foot']; tg[x] = q[:, i].copy(); m = q[:-1, i].mean(0); tg[x][:, 1] = m[1] + (tg[x][:, 1] - m[1]) * stride; tg[x][:, 0] = s0[0] + k * half + .3 * (tg[x][:, 0] - m[0]); FR[x] = R[:, i].copy(); h = (FR[x][:, :, 2] * [1, 1, 0])[np.abs(FR[x][:, 2, 2]) < .5].mean(0); PO[x] = h / np.linalg.norm(h)
    R = legs(R, root, tg, FR, pole=PO)
    toes(R, fk(R, root)); z = sole_low(R, root)
    if fl == 'loop': root[:, 2] -= gf(z[:-1], 1.0, mode='wrap')[np.r_[0:len(z) - 1, 0]]
    else: root[:, 2] -= np.percentile(z, 6)
    if bob != 1:                                           # calmer bounce: the pelvis goes up and down less about its mean, the ankles stay where they are
        q = fk(R, root); tg = {x: q[:, ix[f'B_{x}_Foot']].copy() for x in 'LR'}; FR = {x: R[:, ix[f'B_{x}_Foot']].copy() for x in 'LR'}; m = root[:-1, 2].mean(); root[:, 2] = m + bob * (root[:, 2] - m); R = legs(R, root, tg, FR, pole=PO); toes(R, fk(R, root))
    z = sole_low(R, root); root[:, 2] += np.maximum(0, gf(np.maximum(-z[:-1], 0), 1.0, mode='wrap')[np.r_[0:len(z) - 1, 0]] - .002); root[:, 2] += max(0, -sole_low(R, root).min() - .004); R[-1], root[-1] = R[0], root[0]; put(name, R, root, True)
gait('Walking', 'Walk', 1 / 30, 1.0, un(np.array([-.32, -.70, .62])), .25, stride=1.057, half=ST['gait'], side=ST['walk'], sway=ST['sway'], bob=ST['bob'], nod=ST['nod']); gait('Jog', 'Run', 1 / 30, .80, un(np.array([-.12, -.70, .70])), .35, fl='low', lean=-.10, stride=.660, fly=.45, half=ST['run'], bob=ST['rbob'], nod=ST['rnod']); gait('Sprint', 'Run', 1 / 30, .667, un(np.array([-.12, -.70, .70])), .35, fl='low', stride=1.047, half=ST['run'], bob=ST['rbob'], nod=ST['rnod'])
# ---- attack: knee up while the sword goes back over the head, a step into the blow, the chop down across to his left, step back
BLOW = .80                                                  # the game fits 0..blow into the native 0.625 s: 1.28 times faster (ASTRA_TIPS 8)
def attack(name='Attack'):
    R, root, t = once(ORC, DC['attack'], [(0, 0), (.20, .10), (.36, .20), (.52, .25), (.64, .287), (BLOW, .410), (BLOW + .10, .478), (BLOW + .26, .56), (1.42, .72), (1.9, .90)], ein=.10, eout=.35, side=ST['blow'], sway=ST['blow'], lean=[(0, 0), (.32, -.05), (.60, -.05), (.80, .16), (1.05, .20), (1.5, .03), (1.9, 0)])
    z = np.zeros_like(t); step = bump(t, .40, .76, 1.22, 1.66); lift = np.maximum(.18 * bump(t, .04, .38, .42, .78), .055 * bump(t, 1.22, 1.42, 1.46, 1.68)); off = {'L': np.c_[z, -.27 * step, lift]}; tilt = {'R': .55 * bump(t, .54, .80, 1.16, 1.52), 'L': .5 * bump(t, .04, .28, .40, .74)}
    root[:, 1] += .035 * bump(t, .04, .36, .42, .66) - .19 * bump(t, .50, .82, 1.16, 1.64); root[:, 2] -= .05 * bump(t, .64, .83, 1.10, 1.55)
    R = arm(R, 'R', fwd=keys(t, (0, 0), (.28, .05), (.55, .10), (.70, .10), (.80, .16), (.94, -.16), (1.1, -.14), (1.35, .06), (1.6, .05), (1.9, 0)), out=keys(t, (0, 0), (.28, -.12), (.56, -.34), (.72, -.20), (.80, 0), (1.0, .0), (1.9, 0)))
    b = keys(t, (0, CARRY), (.14, (-.16, -.50, .85)), (.28, (.0, .20, .97)), (.42, (.18, .68, .70)), (.55, (.22, .82, .52)), (.655, (.06, .56, .83)), (.725, (-.04, -.06, 1.0)), (.775, (-.05, -.74, .67)), (.83, (.04, -.99, -.05)), (.89, (.22, -.85, -.47)), (.98, (.50, -.64, -.58)), (1.12, (.58, -.66, -.46)), (1.42, (.32, -.90, .25)), (1.72, CARRY), (1.9, CARRY)); R = arm(R, 'L', out=.14 * bump(t, .75, .92, 1.3, 1.6)); root = reach(R, root, off); R = plant(R, root, off, tilt); R = wield(R, gf(un(b), .7, axis=0, mode='nearest'), lo=-.74, hi=.34, sm=1.5); put(name, R, root, lh=keys(t, (0, .45), (.4, .85), (1.1, .85), (1.9, .45))); return t
attack()
# ---- hit, fidgets, look
def still(name, dn, src, base=None, share=.3, dur=None, warp=None, armo=0, left=0, lh=.45, **kw):
    R, root, t = once(dn, src, warp, dur=dur, **kw); b = R[:, ix['B_R_Hand']][:, :, 1]; b = gf(b, 1.5, axis=0, mode='nearest'); b = ends(un((CARRY if base is None else un(np.array(base))) + share * (b - b[0])), t); b = gf(b, 1.0, axis=0, mode='nearest'); b[0] = b[-1] = CARRY; R = arm(R, 'R', out=armo * bump(t, 0, .15, t[-1] - .35, t[-1] - .05)); R = arm(R, 'L', fwd=left * bump(t, .1, .5, t[-1] - .6, t[-1] - .1)); root = reach(R, root); R = plant(R, root); R = wield(R, b); put(name, R, root, lh=.45 + .45 * bump(t, .1, .4, t[-1] - .5, t[-1] - .1) if lh == 'fist' else lh); return t
still('Hit', ORC, DC['hit'], dur=.9); still('Hit2', ORC, DC['hit_b'], dur=1.1); still('Look', ORC, DC['look'], dur=2.4, left=-.12); still('Fidget', ORC, DC['fidget'], dur=1.6, share=.35, lh='fist'); still('Aware', ORC, 'Aware', dur=1.6)
# ---- death: thrown on his back
R, root, t = once(ORC, DC['death'], dur=1.4, out=False);
q = R[:, ix['B_Pelvis']] @ BR[ix['B_Pelvis']].T              # falling he draws his knees up to 90 degrees against the pelvis, into the belly: held at about 62
for s in 'LR': d = np.einsum('nji,nj->ni', q, -R[:, ix[f'B_{s}_Thigh']][:, :, 0]); a = np.arctan2(-d[:, 1], -d[:, 2]) - math.radians(62); R = turn(R, f'B_{s}_Thigh', RV(q[:, :, 0] * gf(np.maximum(a, 0), 1.2, mode='nearest')[:, None]))
b = R[:, ix['B_R_Hand']][:, :, 1].copy(); CL['_die|R'], CL['_die|p'] = R.copy(), fk(R, root)
b = un(b * (1 - ss(.80, 1.12, t))[:, None] + un(b[-1] * [1, 1, 0]) * ss(.80, 1.12, t)[:, None]); R = wield(R, un(CARRY * (1 - ss(0, .3, t))[:, None] + b * ss(0, .3, t)[:, None]), lo=-.8, hi=.5); p = fk(R, root); bd, sw = skin(R, p); nosw = ~np.isin(PV, ('Pauldron_spikes', 'Plume', 'Scabbard', 'Scabbard_mouth', 'Lame_spikes', 'Vambrace_spikes')); z = bd[:, nosw, 2].min(1); root[:, 2] -= np.where(z < 0, z, z * ss(.8, 1.2, t)); put('Death', R, root); CL.pop('_die|R'); CL.pop('_die|p')
n = 31; CL['Dead|R'] = np.repeat(CL['Death|R'][-1:], n, 0); CL['Dead|p'] = np.repeat(CL['Death|p'][-1:], n, 0)
for c in ('Walking', 'Jog', 'Sprint'):                     # stride: speed of the planted sole
    s = skin_part(CL[c + '|R'], CL[c + '|p'], SOLE); o = []; lim = .012 if c == 'Walking' else .035
    for sd in (1, -1):
        i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); k = (lo[:-1] < lim) & (lo[1:] < lim); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((float(k.mean().round(2)), float(np.median(vy[k]).round(3)) if k.any() else None))
    INFO[c]['contact share, speed m/s'] = o; INFO[c]['stride m'] = round(float(np.mean([x[1] for x in o if x[1]])) * (len(s) - 1) / 30, 3)
for c in ('Standing', 'Attack', 'Hit', 'Hit2', 'Fidget', 'Look', 'Aware'):              # does a planted foot slide?
    s = skin_part(CL[c + '|R'], CL[c + '|p'], SOLE); o = {}
    for sd, n_ in ((1, 'L'), (-1, 'R')): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; q = s[:, i]; low = q[..., 2].min(1) < .008; m = np.array([q[f, q[f, :, 2].argsort()[:8]].mean(0)[:2] for f in range(len(q))]); k = q[0, :, 2].argsort()[:1]; j_ = [int(q[f, :, 2].argmin()) for f in range(len(q))]; o[n_] = (round(float(low.mean()), 2), int(sum(np.linalg.norm(q[f + 1, j_[f], :2] - q[f, j_[f], :2]) for f in range(len(q) - 1) if low[f] and low[f + 1]) * 1000))
    INFO[c]['foot down share, slide mm'] = o
np.savez_compressed(P / 'work/clips.npz', **CL); [print(k, v) for k, v in INFO.items()]
