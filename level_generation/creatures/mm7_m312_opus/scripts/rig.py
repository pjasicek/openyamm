"""Step 2b: skeleton and weights of LOD0 -> work/rig.npz. Joint axes follow the donor's bind (Biped: x against the bone), so clips take his world rotations."""
from extras import *
import json
DON = np.load(P / 'work/donor/mm9.npz'); T0 = json.load(open(P / 'work/sources.json'))['Rest']; DN = [str(x) for x in DON[T0 + '|names']]; DR_ = DON[T0 + '|rest']
J = []                                                          # name, parent, position, end point, donor joint
def j(n, p, a, b, d=''): J.append((n, p, np.array(a, float), np.array(b, float), d))
hf = lambda k, e='head': to_hand((J_ if e == 'head' else T_)[k + '.L'])
j('B_Pelvis', '', (0, -.02, .735), (0, -.022, .86), 'Scene Root'); j('B_Spine', 'B_Pelvis', (0, -.022, .905), (0, -.025, 1.06), 'Bip01 Spine1'); j('B_Spine1', 'B_Spine', (0, -.025, 1.06), (0, .02, 1.31), 'Bip01 Spine2'); j('B_Neck', 'B_Spine1', (0, .020, 1.310), (0, -.005, 1.405), 'Bip01 Neck'); j('B_Head', 'B_Neck', (0, -.005, 1.405), (0, -.02, 1.62), 'Bip01 Head')
for s, S_ in ((1, 'L'), (-1, 'R')):
    m = np.array([s, 1, 1]); d = f'Bip01 {S_} '; b = f'B_{S_}_'; A = lambda p: np.asarray(p) * m
    j(b + 'Clavicle', 'B_Spine1', A((.055, -.02, 1.275)), A(SH), d + 'Clavicle'); j(b + 'UpperArm', b + 'Clavicle', A(SH), A(EL), d + 'UpperArm'); j(b + 'UpperArmTwist', b + 'UpperArm', A(SH + (EL - SH) * .1), A(EL)); j(b + 'Forearm', b + 'UpperArm', A(EL), A(WR_), d + 'Forearm'); j(b + 'ForearmTwist', b + 'Forearm', A(EL + (WR_ - EL) * .5), A(WR_)); j(b + 'Hand', b + 'Forearm', A(HP), A(hf('finger3-1')), d + 'Hand')
    for k, n in ((1, 'Thumb'), (2, 'Index'), (3, 'Middle'), (4, 'Ring'), (5, 'Little')): q = (hf(f'finger{k}-{2 if k == 1 else 1}'), hf(f'finger{k}-{3 if k == 1 else 2}'), hf(f'finger{k}-3', 'tail')); j(b + n + '1', b + 'Hand', A(q[0]), A(q[1])); j(b + n + '2', b + n + '1', A(q[1]), A(q[2]))
    j(b + 'Thigh', 'B_Pelvis', A((.105, -.012, .625)), A(KNEE), d + 'Thigh'); j(b + 'Calf', b + 'Thigh', A(KNEE), A(ANK), d + 'Calf'); j(b + 'Foot', b + 'Calf', A(ANK), A(ANK + [.012, -.12, -.07]), d + 'Foot'); j(b + 'Toe0', b + 'Foot', A(ANK + [.012, -.105, -.075]), A(ANK + [.03, -.21, -.075]), d + 'Toe0')
NC, ZS = 12, np.array([.905, .72, .52, .31, .08]); CH_ = np.arange(NC) / NC * 2 * math.pi
for c in range(NC):
    q = np.array([section(TS, np.array([CH_[c]]), np.array([z]))[0] for z in ZS])
    for k in range(4): j(f'Skirt{c:02d}_{k}', f'Skirt{c:02d}_{k - 1}' if k else 'B_Pelvis', q[k], q[k + 1])
TL = [np.array([[.002, .160, .912], [.045, .215, .72], [.100, .250, .515]]), np.array([[-.002, .160, .912], [-.035, .205, .77], [-.072, .235, .612]])]
for q, S_ in zip(TL, 'LR'): j(f'BowTail{S_}_0', 'B_Pelvis', q[0], q[1]); j(f'BowTail{S_}_1', f'BowTail{S_}_0', q[1], q[2])
for i_, n in enumerate('FB'):
    for s, S_ in ((1, 'L'), (-1, 'R')): p = rls(i_, s)[0]; j(f'Ringlet{n}{S_}', 'B_Head', p[0], p[-1])
Q, o = sheath(); j('Scissors', 'B_Pelvis', o, o - Q[:, 2] * .13)
names = [x[0] for x in J]; ix = {n: i for i, n in enumerate(names)}; parent = np.array([ix[x[1]] if x[1] else -1 for x in J]); pos = np.array([x[2] for x in J]); end = np.array([x[3] for x in J]); donor = np.array([x[4] for x in J]); R_ = np.zeros((len(J), 3, 3))
def turn(a, b):
    a, b = un(a), un(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
DH = {'Bip01 Spine1': 'Bip01 Spine2', 'Bip01 Spine2': 'Bip01 Neck', 'Bip01 Neck': 'Bip01 Head'} | {f'Bip01 {s} {a}': f'Bip01 {s} {b}' for s in 'LR' for a, b in (('Clavicle', 'UpperArm'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'), ('Thigh', 'Calf'), ('Calf', 'Foot'))}
def handframe(p, k, s):
    """hand axes from the joints: along the knuckles, thumb side, palm"""
    return None
for i, x in enumerate(J):
    d = x[4]; v = un(end[i] - pos[i])
    if d in DH and any(q in d for q in ('Arm', 'arm', 'Thigh', 'Calf')): a = DR_[DN.index(d)]; b = DR_[DN.index(DH[d])]; R_[i] = turn(b[:3, 3] - a[:3, 3], v) @ un(a[:3, :3].T).T
    elif d and 'Hand' not in d: R_[i] = un(DR_[DN.index(d)][:3, :3].T).T          # trunk, neck, head, feet: the donor's own bind, so only his change of pose is taken
    else:                                                  # own bones: x along, z sideways
        s = np.array([1., 0, 0]) if abs(v[0]) < .8 else np.array([0, 1., 0]); y = un(np.cross(np.cross(v, s), v)); R_[i] = np.c_[v, y, np.cross(v, y)]
R_[ix['Scissors']] = Q
for S_ in 'LR': s = 1 if S_ == 'L' else -1; f1 = F1 * np.array([[s], [1], [1]]); R_[ix[f'B_{S_}_Hand']] = np.c_[f1[:, 0], f1[:, 1], np.cross(f1[:, 0], f1[:, 1])]
for i, n in enumerate(names):
    if 'Twist' in n: R_[i] = R_[parent[i]]
# ---------- weights
M = Mesh.load(P / 'work/lo.npz'); N = sum(len(x[0]) for x in M.p.values()); W = np.zeros((N, len(J))); parts = list(M.p); part = np.concatenate([np.full(len(x[0]), i) for i, x in enumerate(M.p.values())]); V = np.vstack([x[0] for x in M.p.values()]); fs, o_ = [], 0
for x in M.p.values(): fs.append(tri(x[1]) + o_); o_ += len(x[0])
F_ = np.vstack(fs)
def put(w, **k):
    for n, x in k.items(): w[:, ix[n]] += x
def trunk(v, skin=False):
    w = np.zeros((len(v), len(J))); x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; a = ss(.93, 1.10, z); b = ss(1.05, 1.20, z); put(w, B_Pelvis=1 - a, B_Spine=a * (1 - b)); c = b * .55 * ss(.115, .185, x) * ss(1.17, 1.28, z); put(w, B_Spine1=b - c)
    for S_, k in (('L', v[:, 0] > 0), ('R', v[:, 0] <= 0)): w[:, ix[f'B_{S_}_Clavicle']] += c * k
    t = z - .45 * y; a = ss(1.275, 1.36, t) * ss(.130, .075, np.hypot(x, y - .01))
    if skin:                                                 # the chest stays with the trunk up to the crease under the double chin, and beside the frill
        d_ = cKDTree(V[np.isin(part, [parts.index('Frill'), parts.index('Bodice')])]).query(v)[0]; a = ss(1.285, 1.368, z - .25 * y) * np.maximum(np.maximum(ss(.010, .050, d_), ss(-.09, -.03, y)), ss(1.335, 1.365, z))
    h = ss(1.375, 1.44, t); w *= (1 - a)[:, None]; put(w, B_Neck=a * (1 - h), B_Head=a * h); return w
def skirtw(v):
    """bilinear over the chains and their pieces; the waist stays on the pelvis"""
    w = np.zeros((len(v), len(J))); th = np.arctan2(v[:, 0], -(v[:, 1] - YC)); q = TS(v[:, 2]); s = np.sign(np.sin(th)) * np.abs(np.sin(th)); c = np.cos(th)
    # undo the superellipse: the parameter angle, not the seen one
    tx = np.sign(v[:, 0]) * np.arcsin(np.clip((np.abs(v[:, 0]) / np.maximum(np.hypot(v[:, 0], v[:, 1] - YC), 1e-6) ), 0, 1)); g = np.linspace(-math.pi, math.pi, 721); wt = []
    a = np.empty(len(v))
    for i in range(len(v)): p = section(TS, g, np.full(721, v[i, 2])); a[i] = g[np.argmin((np.arctan2(p[:, 0], -(p[:, 1] - YC)) - th[i] + math.pi) % (2 * math.pi) - math.pi + 0 if False else np.abs((np.arctan2(p[:, 0], -(p[:, 1] - YC)) - th[i] + math.pi) % (2 * math.pi) - math.pi))]
    u = (a % (2 * math.pi)) / (2 * math.pi) * NC; c0 = np.floor(u).astype(int) % NC; t = u - np.floor(u); t = t * t * (3 - 2 * t) * .5 + t * .5; mid = (ZS[:-1] + ZS[1:]) / 2; kk = np.interp(-v[:, 2], -mid, np.arange(4)); k0 = np.minimum(np.floor(kk).astype(int), 2); tk = kk - k0; top = ss(.86, .925, v[:, 2]); w[:, ix['B_Pelvis']] += top
    for c_, wc in ((c0, 1 - t), ((c0 + 1) % NC, t)):
        for k_, wk in ((k0, 1 - tk), (k0 + 1, tk)): np.add.at(w, (np.arange(len(v)), [ix[f'Skirt{a_:02d}_{b_}'] for a_, b_ in zip(c_, k_)]), wc * wk * (1 - top))
    return w
L1 = np.linalg.norm(EL - SH); L2 = np.linalg.norm(WR_ - EL)
def armw(v, s):
    q = v * [s, 1, 1]; d1, d2 = un(EL - SH), un(WR_ - EL); a = (q - SH) @ d1; b = (q - EL) @ d2; e = ss(-.052, .052, (a - L1) * .5 + b * .5); w = np.zeros((len(v), len(J))); S_ = 'L' if s > 0 else 'R'; tw = ss(.13, .02, a); w[:, ix[f'B_{S_}_UpperArmTwist']] = (1 - e) * tw; w[:, ix[f'B_{S_}_UpperArm']] = (1 - e) * (1 - tw); f = ss(.02, .13, b); w[:, ix[f'B_{S_}_Forearm']] = e * (1 - f); w[:, ix[f'B_{S_}_ForearmTwist']] = e * f; return w, a
tk = trunk(V); BOD = [k for k in ('Bodice',)]; bv = V[np.isin(part, [parts.index('Bodice')])]; bw = trunk(bv); bt = cKDTree(bv)
for i, n in enumerate(parts):
    k = np.where(part == i)[0]; v = V[k]; t = v[:, 2] - .45 * v[:, 1]; s = 1 if n.endswith('.L') else -1; S_ = 'L' if s > 0 else 'R'
    if n == 'Skin': h = ss(1.375, 1.44, t); w = trunk(v, True)
    elif n in ('Hair', 'Bun', 'Pearls', 'Gold', 'Eyes', 'Mouth'): w = np.zeros((len(v), len(J))); put(w, B_Head=1)
    elif n == 'Ringlets':
        w = np.zeros((len(v), len(J)))
        for r_ in range(len(v)):
            q = v[r_]; 
            if abs(q[0]) < .05: w[r_, ix['B_Head']] = 1; continue
            b = f"Ringlet{'F' if q[1] < .03 else 'B'}{'L' if q[0] > 0 else 'R'}"; e = ss(0, .05, pos[ix[b], 2] - q[2]); w[r_, ix[b]] = e; w[r_, ix['B_Head']] = 1 - e
    elif n in ('Bodice', 'Gusset.L', 'Gusset.R', 'Band') or n.startswith('Lace'):
        w = trunk(v)
        if n in ('Bodice', 'Gusset.L', 'Gusset.R'):
            for s_, Q_ in ((1, 'L'), (-1, 'R')): d_ = cKDTree(ring_at(s_, np.linspace(0, 2 * math.pi, 200), .0072)).query(v)[0]; e = ss(.125, .010, d_) * ss(1.04, 1.16, v[:, 2]); w *= (1 - e)[:, None]; w[:, ix[f'B_{Q_}_Clavicle']] += e
    elif n == 'Frill':                                        # its foot moves with the piece of bodice edge it is sewn to (collar bones), its free edge and the chest side with the trunk, as the skin there; plain trunk weights let tabs through the edge in the attack
        w = trunk(v); BM = Tree(bv, F_[np.isin(part[F_[:, 0]], [parts.index('Bodice')])] - np.where(part == parts.index('Bodice'))[0][0]); d_, i_, q_, b_, _ = BM.near(v); full = W[part == parts.index('Bodice')]; assert full.sum() > 1; e = (ss(.090, .050, d_) * ss(-.085, -.015, v[:, 1]))[:, None]; w = w * (1 - e) + (full[BM.f[i_]] * b_[..., None]).sum(1) * e
    elif n in ('Skirt', 'Apron', 'Pocket'):
        w = skirtw(v)
        if n != 'Pocket':                                     # what the bodice's point covers moves with the bodice, else apron and skirt come through it in the run
            BM = Tree(bv, F_[np.isin(part[F_[:, 0]], [parts.index('Bodice')])] - np.where(part == parts.index('Bodice'))[0][0]); d_, i_, q_, b_, _ = BM.near(v); e = ss(.045, .018, d_)[:, None]; w = w * (1 - e) + (bw[BM.f[i_]] * b_[..., None]).sum(1) * e
    elif n == 'Bow':
        w = np.zeros((len(v), len(J))); z = .935 - v[:, 2]; tail = (np.abs(v[:, 0]) < .012 + .36 * np.maximum(z, 0)) & (v[:, 1] > TS(v[:, 2])[:, 2] + .012) & (v[:, 2] < .905); lp = ~((v[:, 2] < .80) | (tail & (np.abs(v[:, 0]) < .05 + .30 * np.maximum(z, 0)) & (v[:, 2] < .88)))
        for r_ in range(len(v)):
            if lp[r_]: w[r_, ix['B_Pelvis']] = 1; continue
            b = 'L' if v[r_, 0] > 0 else 'R'; p0, p1 = pos[ix[f'BowTail{b}_0']], pos[ix[f'BowTail{b}_1']]; e = ss(p1[2] + .06, p1[2] - .06, v[r_, 2]); a = ss(.915, .875, v[r_, 2]); w[r_, ix['B_Pelvis']] = 1 - a; w[r_, ix[f'BowTail{b}_0']] = a * (1 - e); w[r_, ix[f'BowTail{b}_1']] = a * e
    elif n.startswith('Sleeve'):
        w, a = armw(v, s)
    elif n.startswith('Cuff'): w, a = armw(v, s); w[:] = 0; w[:, ix[f'B_{S_}_ForearmTwist']] = 1
    elif n.startswith('Hand'):
        hv = to_hand(HV); q = cKDTree(hv).query(v * [s, 1, 1], k=3); src = (HW[q[1]] * (1 / (q[0] + 1e-5))[..., None]).sum(1); src /= src.sum(1)[:, None]; w = np.zeros((len(v), len(J)))
        for b_, nm in enumerate(BNM):
            if src[:, b_].max() < 1e-4 or not nm.endswith('.L'): continue
            if 'finger' in nm:
                a, c = nm[6], int(nm[8]); fn = dict(zip('12345', ('Thumb', 'Index', 'Middle', 'Ring', 'Little')))[a]; t_ = f'B_{S_}_Hand' if a == '1' and c == 1 else f"B_{S_}_{fn}{(max(c - 1, 1) if a == '1' else min(c, 2))}"
            else: t_ = f'B_{S_}_Hand'
            w[:, ix[t_]] += src[:, b_]
        e = ss(-.028, .012, (v * [s, 1, 1] - HP) @ un(WR_ - EL)); w *= e[:, None]; w[:, ix[f'B_{S_}_ForearmTwist']] += 1 - e
    elif n == 'Scissors': w = np.zeros((len(v), len(J))); put(w, Scissors=1)
    elif n.startswith('Leg'): w = np.zeros((len(v), len(J))); e = ss(KNEE[2] + .05, KNEE[2] - .05, v[:, 2]); g = ss(.13, .08, v[:, 2]); w[:, ix[f'B_{S_}_Thigh']] = 1 - e; w[:, ix[f'B_{S_}_Calf']] = e * (1 - g); w[:, ix[f'B_{S_}_Foot']] = e * g
    elif n.startswith('Shoe'): w = np.zeros((len(v), len(J))); e = ss(ANK[1] - .085, ANK[1] - .135, v[:, 1]); g = ss(.075, .11, v[:, 2]) * (1 - e) * .5; w[:, ix[f'B_{S_}_Toe0']] = e; w[:, ix[f'B_{S_}_Calf']] = g; w[:, ix[f'B_{S_}_Foot']] = 1 - e - g
    W[k] = w
sk = np.where((part == parts.index('Skirt')))[0]; cap = sk[(np.abs(V[sk, 2] - .42) < .012) & (np.hypot(V[sk, 0], V[sk, 1] - YC) < .30)]; c0 = cap[np.hypot(V[cap, 0], V[cap, 1]) < .1]
if len(c0): W[c0] = W[np.setdiff1d(cap, c0)].mean(0)
o4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o4, 1); w4 /= w4.sum(1)[:, None]; W[:] = 0; np.put_along_axis(W, o4, w4, 1); assert np.isfinite(W).all() and abs(W.sum(1) - 1).max() < 1e-6
NRM = vnorm(V, F_); k_ = np.where(part == parts.index('Skin'))[0]; sd_, _, _, _, sn_ = ST.near(V[k_], .02); g_ok = (sn_ * NRM[k_]).sum(1) > .35; NRM[k_[g_ok]] = un(sn_[g_ok])
np.savez_compressed(P / 'work/rig.npz', n=NRM, names=np.array(names), parent=parent, pos=pos, end=end, R=R_, donor=donor, v=V, f=F_, part=part, parts=np.array(parts), w=W, col=np.vstack([np.tile(x[2], (len(tri(x[1])), 1)) for x in M.p.values()])); print('joints', len(J), 'verts', N, 'tris', len(F_), 'over 4 dropped max', 'ok', 'det', np.linalg.det(R_).round(3).min(), np.linalg.det(R_).round(3).max())
