"""Step 2: the body of the clips -> work/clips_body.npz (30 fps); sim.py hangs cape, loin cloth and cords. clips.py [names]: only these (the others are read back). Donors by key, work/donor_clips.json.
The spear stays in the right hand in every clip: the arm is solved from the spear (place of the grip, direction of the point)."""
import sys, os
from anim import *
import grip as GR
only = [x for x in sys.argv[1:] if x != "Standing"] or (["Standing"] if len(sys.argv) > 1 else []); CL = {}; OUT = P / 'work/clips_body.npz'; T0 = ('B_Pelvis', 'B_Spine', 'B_Spine1'); W_ = lambda n_: not only or n_ in only
FN = [f'Finger{x}{y}' for x in range(1, 6) for y in (1, 2)]; ih = ix['B_R_Hand']; ONE = lambda n: np.ones(n)
TAS = [ix[f'B_Tassel{c}{k}'] for c in 'AB' for k in (1, 2, 3)]; CAP = [i for i, x in enumerate(NM) if x.startswith(('B_Cape', 'B_Loin', 'B_Cord'))]
def put(name, R, root, t):
    """spear in the fist, cords straight down until sim.py hangs them"""
    R = R.copy(); R[:, ix['Spear']] = R[:, ih] @ GR.GM
    for j in TAS: R[:, j] = BR[j]
    for j in CAP: R[:, j] = R[:, r.par[j]] @ BR[r.par[j]].T @ BR[j]
    R[:, ix['Buckler']] = R[:, r.par[ix['Buckler']]] @ BR[r.par[ix['Buckler']]].T @ BR[ix['Buckler']]; p = r.fk(R, root); CL[name + '|R'], CL[name + '|p'], CL[name + '|KR'], CL[name + '|Kp'], CL[name + '|s'] = R, p, R[:, ix['Spear']], p[:, ix['Spear']], np.asarray(t, float); return p
BL = np.array([[8, 10], [14, 20], [18, 24], [22, 28], [26, 32.]]); OPEN = np.array([[-8, 2], [-6, 4], [-4, 5], [-4, 6], [-6, 8.]])      # his left hand below the shield: loose, half open as on the sprite; open
def dirs(z, x): z = unit(np.asarray(z, float)); x = np.asarray(x, float); x = unit(x - z * (x * z).sum(-1, keepdims=True)); return np.stack([x, np.cross(z, x), z], -1)
def arm_for(R, root, kp, kz, edge, we, loop=False, NR=30, NS=36, ylim=.10, side=22., grade=1., wide=0., wz=None):
    """right arm for the spear: the turn of the hand about the grip and the place of the elbow are chosen together, frame by frame, by a shortest path: small wrist angles, the edge where it should look, the elbow outside the body"""
    n = len(R); p = r.fk(R, root); S = p[:, ix['B_R_UpperArm']]; La, Lb = LEN('B_R_Forearm'), LEN('B_R_Hand'); C1 = R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T; f_ = ix['B_R_Forearm']; g0 = BR[f_].T @ BR[ih][:, 2]; g0[0] = 0; g0 /= np.linalg.norm(g0); C, HOs, PLs = np.zeros((n, NR, NS)), np.zeros((n, NR, 3, 3)), np.zeros((n, NR, NS, 3)); X0 = dirs(kz, edge)
    for i in range(NR):
        a = 2 * math.pi * i / NR; K = X0 @ rz([a])[0]; HO = K @ GR.GM.T; HT = kp - np.einsum('nab,b->na', HO, GR.Gp); d = HT - S; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; far = np.maximum(l - (La + Lb) * .985, 0); l2 = np.minimum(l, (La + Lb) * .985); c = np.clip((La * La + l2 * l2 - Lb * Lb) / (2 * La * l2), -1, 1); u = unit(np.cross(d, [0, 0, 1.])); v = np.cross(d, u); HOs[:, i] = HO; eh, m = -HO[:, :, 0], HO[:, :, 2]
        for k in range(NS):
            q = 2 * math.pi * k / NS; pl = u * math.cos(q) + v * math.sin(q); U = d * c[:, None] + pl * np.sqrt(1 - c * c)[:, None]; e = unit(d * l2[:, None] - U * La); h = unit(np.cross(d, pl)); y = unit(h - e * (h * e).sum(1)[:, None]); Rf = np.stack([-e, y, np.cross(-e, y)], -1); mf = unit(m - e * (m * e).sum(1)[:, None]); yf = np.cross(mf, e); G = Rf @ g0
            bk = np.degrees(np.arctan2(-(eh * mf).sum(1), (eh * e).sum(1))); sd = np.degrees(np.arcsin(np.clip((eh * yf).sum(1), -1, 1))); ro = np.degrees(np.arctan2((np.cross(G, mf) * e).sum(1), (G * mf).sum(1))); X_ = np.einsum('nba,nb->na', C1, U * La); PLs[:, i, k] = pl
            C[:, i, k] = (bk / 34) ** 4 + 1.6 * (sd / side) ** 4 + .25 * (bk / 34) ** 2 + .35 * (sd / side) ** 2 + 1.3 * (np.maximum(np.abs(ro) - 35, 0) / 28) ** 2 + np.maximum(X_[:, 0] + .03, 0) * 60 + np.maximum(X_[:, 2] - ylim, 0) * 30 + np.maximum(-X_[:, 1] - .20, 0) * 20 + we * 2.2 * (1 - math.cos(a)) + (0 if wz is None else np.maximum(U[:, 2] * La - wz, 0) * 60) + far * 200 + wide * np.maximum(-X_[:, 0] - .07, 0)
    A = np.abs((np.arange(NR)[:, None] - np.arange(NR)[None] + NR // 2) % NR - NR // 2) * 360 / NR; B = np.abs((np.arange(NS)[:, None] - np.arange(NS)[None] + NS // 2) % NS - NS // 2) * 360 / NS; J = C[0].copy(); bt = []
    if loop: s0 = np.unravel_index(C.mean(0).argmin(), C[0].shape); J = J + 1e3; J[s0] = C[0][s0]
    TA, TB = grade * (A / 30) ** 2, grade * (B / 26) ** 2
    for f in range(1, n):                                      # roll first, elbow second: two cheap steps instead of one over all pairs
        G1 = J[:, None, :] + TA[:, :, None]; k1 = G1.argmin(0); J1 = np.take_along_axis(G1, k1[None], 0)[0]; G2 = J1[:, :, None] + TB[None]; k2 = G2.argmin(1); J2 = np.take_along_axis(G2, k2[:, None], 1)[:, 0]; bt.append((k1, k2)); J = J2 + C[f]
    e_ = s0 if loop else np.unravel_index(J.argmin(), J.shape); path = [tuple(int(x) for x in e_)]
    for k1, k2 in bt[::-1]: i, k = path[-1]; k0 = int(k2[i, k]); path.append((int(k1[i, k0]), k0))
    path = np.array(path[::-1]); I = np.arange(n); return HOs[I, path[:, 0]], PLs[I, path[:, 0], path[:, 1]]
def tile3(x, g):
    """a filter over a loop"""
    n = len(x); return g(np.concatenate([x[:-1], x[:-1], x]))[n - 1:2 * n - 1]
def spear(R, root, kp, kz, edge, we=.3, loop=False, sm=1., keep=None, rounds=10, gap=(.008, .005), side=22., ylim=.10, quiet=False, wide=0., wz=None):
    """the right arm and the closed fist from the spear's path; hand and forearm keep off the body, the path gives way. keep (n): share of the standing pose at the ends"""
    n = len(R); kp, kz, edge = (np.broadcast_to(np.asarray(x, float), (n, 3)).copy() for x in (kp, kz, edge)); we = np.broadcast_to(we, n); G = (lambda x, s: tile3(x, lambda q: gaussian_filter1d(q, s, axis=0))) if loop else (lambda x, s: gaussian_filter1d(x, s, axis=0, mode='nearest')); GR_ = (lambda x, s: tile3(x, lambda q: smoothR(q, s))) if loop else smoothR; dh = df = np.zeros(n)
    for it in range(rounds):
        HO, pl = arm_for(R, root, kp, kz, edge, we, loop, side=side, ylim=ylim, wide=wide, wz=wz); HO = GR_(HO, sm); pl = unit(G(pl, 1.4)); HT = kp - np.einsum('nab,b->na', HO, GR.Gp); Q = arm(R.copy(), root, 'R', HT, pl); Q[:, ih] = HO; GR.fist(fingers(Q, 'R', 0), np.ones(n))
        if keep is not None:
            for j_ in kin('B_R_UpperArm'): Q[:, j_] = mix(Q[:, j_], R0s[j_], keep)
        Q = twists(Q)
        if it == rounds - 1: break
        dh, nh = depth(Q, root, 'R', HV['R'], CORE, gap[0]); df, nf = depth(Q, root, 'R', FORE['R'], CORE, gap[1]); w = 1 if keep is None else (keep < .5)
        if os.environ.get('ARG') == 'v': print('      push mm', it, (1e3 * dh).round().astype(int).tolist(), (1e3 * df).round().astype(int).tolist())
        if max((dh * w).max(), (df * w).max()) < .001: break
        kp = kp + G((nh * dh[:, None] + nf * df[:, None]) * np.reshape(w * ONE(n), (n, 1)), 1.5) * 1.5
    if not quiet: b = bend_of(Q, 'R'); print('   spear arm: short of clear mm hand', round(1e3 * float(dh.max()), 1), 'forearm', round(1e3 * float(df.max()), 1), 'after', it + 1, 'rounds; wrist back', b[0].min().round(), b[0].max().round(), 'side', b[1].min().round(), b[1].max().round(), 'roll', b[2].min().round(), b[2].max().round())
    return Q
# ---- the gear against the body, on the game mesh
from geo import Mesh, tri
def gearmesh(n):
    V_, F_, o = [], [], 0
    for k_, (x, f, _) in Mesh.load(P / f'work/{n}.npz').p.items():
        if k_.startswith('Strap'): continue      # the straps lie round the arm
        V_.append(x); F_.append(tri(f) + o); o += len(x)
    V_, F_ = np.vstack(V_), np.vstack(F_); B_ = np.vstack([np.eye(3), [[.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]]); return V_, F_, np.einsum('bk,fkc->bfc', B_, V_[F_]).reshape(-1, 3)
SPV, SPF, SPS = gearmesh('spear'); BUV, BUF, BUS = gearmesh('buckler'); SPS = SPS[np.abs(SPS[:, 2]) > .06]
SKF = F[np.isin(BASE[F[:, 0]], ('Skin', 'HipFur', 'Legging', 'Necklace')) & (ARM['L'][F].max(1) < .5)]; SKR = F[np.isin(BASE[F[:, 0]], ('Skin', 'HipFur', 'Legging', 'Necklace')) & (np.maximum(ARM['R'], 0)[F].max(1) < .3)]
FAL = F[ARM['L'][F].min(1) > .6]
def inside(X, faces, Y, lim=.09):
    """how deep each point Y is under the surface, m, and the way out"""
    d, i, q, _, n = Tree(X, faces).near(Y, lim); so = ((Y - q) * n).sum(1); return np.where((i < 0) | (so > 0) | (-so < .5 * d), 0, d), np.where((i < 0)[:, None], 0, n)
def gear(R, root, every=1):
    """buckler in the body, spear in body and shield arm, spear in the buckler: worst depth mm per frame"""
    p = r.fk(R, root); X = r.skin(R, p); o = []; jb, js = ix['Buckler'], ix['Spear']
    for f in range(0, len(R), every):
        B = BUS @ R[f, jb].T + p[f, jb]; S = SPS @ R[f, js].T + p[f, js]; Bv = BUV @ R[f, jb].T + p[f, jb]; hs = X[f][HV['L']]; o.append((inside(X[f], SKF, B)[0].max(), inside(X[f], SKR, S)[0].max(), inside(Bv, BUF, S, .03)[0].max(), max(inside(Bv, BUF, hs, .05)[0].max(), inside(Bv, BUF, X[f][FAL].mean(1), .05)[0].max())))
    return 1e3 * np.array(o)
def tell(name, R, root):
    g = gear(R, root); print('   ', name, 'buckler in body mm', g[:, 0].max().round(1), '@', g[:, 0].argmax(), '; spear in body', g[:, 1].max().round(1), '@', g[:, 1].argmax(), '; spear in buckler', g[:, 2].max().round(1), '@', g[:, 2].argmax(), '; left arm in buckler', g[:, 3].max().round(1), '@', g[:, 3].argmax(), 'frames over 2 mm', (g > 2).sum(0).tolist())
# ---- Standing: as on the sprite: legs apart, left foot a little in front, chest to the victim, spear level at the hip with the point ahead and to his right, shield arm out at the side with the strapped side to the body
n = 91; T_ = 3.; t = np.linspace(0, T_, n); br = np.sin(2 * math.pi * t / T_); sway = np.sin(2 * math.pi * t / T_ - .9); R = np.repeat(BR[None], n, 0)
YAW = {'B_Pelvis': 3, 'B_Spine': 3, 'B_Spine1': 4, 'B_L_Clavicle': 4, 'B_R_Clavicle': 4, 'B_Neck': 2, 'B_Head': 0}
for x, a in YAW.items(): R[:, ix[x]] = rz([math.radians(a)])[0] @ R[:, ix[x]]
R[:, ix['B_Pelvis']] = ry(.014) @ R[:, ix['B_Pelvis']]; R[:, ix['B_Spine']] = rx(.005 * br) @ ry(-.006) @ R[:, ix['B_Spine']]; R[:, ix['B_Spine1']] = rx(.012 * br - .015) @ ry(-.012) @ R[:, ix['B_Spine1']]; R[:, ix['B_Neck']] = rx(.005 * br) @ R[:, ix['B_Neck']]; R[:, ix['B_Head']] = rx(-.004 * br) @ R[:, ix['B_Head']]
for s, k in (('L', 1), ('R', -1)): R[:, ix[f'B_{s}_Clavicle']] = ry(k * (.03 - .018 * br)) @ R[:, ix[f'B_{s}_Clavicle']]
root = Bp[0] + np.stack([.006 + .004 * sway, .004 + .003 * sway, -.036 - .0013 * (1 + br)], 1)
for s, k, dx, dy, yaw in (('L', 1, .235, -.070, 17), ('R', -1, -.235, .055, -21)):
    a = math.radians(yaw); f = np.array([math.sin(a), -math.cos(a), 0]); b_ = Bp[ix[f'B_{s}_Foot']]; FOOT[s] = [np.array([dx, b_[1] + dy, b_[2]]), {'Foot': np.c_[(0, 0, 1), np.cross(f, (0, 0, 1)), f], 'Toe0': np.c_[-f, np.cross(f, (0, 0, 1)), (0, 0, 1)]}, math.tan(math.radians(abs(yaw) + 2))]
R = plant(R, root); X = r.skin(R[:1], r.fk(R, root)[:1])[0]
for s in 'LR': FOOT[s][0][2] -= X[SOLES[s]][:, 2].min() - .0008
R = plant(R, root)
KS = dict(p=np.array([-.375, -.075, .800]), z=unit(np.array([-.50, -.86, -.12])), x=np.array([0, 0, 1.])); LS = np.array([.428, -.095, .905]); PLs_ = [.10, .99, 0]; DS = {'L': [.75, .62, .22], 'R': [-1., 0, 0]}; BK = {'L': -8, 'R': 0}; CU = {'L': BL, 'R': BL}
off = np.outer(br, [0, -.001, .004]) + np.outer(sway, [.003, .002, 0]); R = arm(R, root, 'L', LS + off, PLs_)
def restL(R): R = hand(R, 'L', DS['L'], BK['L'], 0); return twists(fingers(R, 'L', CU['L']))
kz = unit(KS['z'] + np.outer(br, [0, 0, .012]) + np.outer(sway, [.010, 0, 0])); R = spear(restL(R), root, KS['p'] + off, kz, KS['x'], 0., loop=True, wide=0.); R = guard(R, root, restL, np.zeros(n), loop=True, sides='L'); put('Standing', R, root, t); R = CL['Standing|R']; tell('Standing', R, root); R0s, r0s = R[0].copy(), root[0].copy(); R = None
exec((P / 'scripts/clipkit.py').read_text())
report('Standing', CL['Standing|R'], np.array(CL['Standing|p'])[:, 0], t); K0 = (CL['Standing|KR'][0], CL['Standing|Kp'][0]); print('   spear tip', (K0[1] + K0[0] @ [0, 0, .935]).round(3), 'feet', [FOOT[s][0].round(3).tolist() for s in 'LR'], 'crown', round(float(r.skin(CL['Standing|R'][:1], CL['Standing|p'][:1])[0][:, 2].max()), 3))
for c_ in ('gaits', 'attack', 'small', 'cast', 'death'):
    if (P / f'scripts/clip_{c_}.py').exists(): exec((P / f'scripts/clip_{c_}.py').read_text())
if 'CLIP_OUT' in os.environ: np.savez(P / f"work/{os.environ['CLIP_OUT']}.npz", **{k: v for k, v in CL.items() if not k.startswith('Standing')})
else: old = np.load(OUT) if OUT.exists() else None; CL = {**({k: old[k] for k in old.files if k not in CL} if old else {}), **CL}; np.savez(OUT, **CL)
print('CLIPS', sorted({k.split('|')[0] for k in CL}))
