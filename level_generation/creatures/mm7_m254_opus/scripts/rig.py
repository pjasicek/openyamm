"""Step 2a: one game mesh from all parts (hidden faces off, thinned to the budget), the skeleton (3ds Biped axes: x back along the bone, y the hinge or towards the thumb) and the weights -> work/rig.npz.
He is a cast figure: every segment rides stiffly on one joint. Elbow and Knee are the balls in the joints and turn half way. Soft are only the waist, the collar over the shoulders, the head cloth and the aprons."""
import time
from nb import *
from bones import *
import limbs
t0 = time.time(); X, Y, Z = np.eye(3); ED = json.loads((W / 'ends.json').read_text()); EW = np.load(W / 'ends_w.npz'); JT = []; MX = np.array([-1., 1, 1])
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def add(n, p, pos, R): JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, np.cross(-Z, X)]; tips = {}
add('B_Pelvis', None, J['pelvis'], up); add('B_Spine', 'B_Pelvis', J['spine'], up); add('B_Spine1', 'B_Spine', J['spine1'], up); add('B_Spine2', 'B_Spine1', J['spine2'], up); add('B_Neck', 'B_Spine2', J['neck'], bone(J['head'] - J['neck'], -Y)); add('B_Head', 'B_Neck', J['head'], up)
add('B_Cloth_B', 'B_Head', [0, .090, 1.520], up)
add('B_Beard', 'B_Head', [0, -.168, 1.415], up); add('B_Beard1', 'B_Beard', [0, -.186, 1.355], up)
GR = {}; k_un = lambda v, k: np.asarray(v, float) * [k, 1, 1]
for s, k in (('L', 1), ('R', -1)):
    q = f'B_{s}_'; P_ = lambda n: k_un(S[n], k); add(f'B_Cloth_{s}', 'B_Head', [.115 * k, -.040, 1.520], up); add(q + 'Flap', 'B_Spine2', [.135 * k, .004, 1.392], up)
    if s == 'L': add('B_Collar_B', 'B_Spine2', [0, .105, 1.335], up)
    hin = k_un(HINGE_E, k) * k; hin = hin if hin @ X > 0 else -hin       # both elbows hinge about an axis towards his left, as in the donors
    add(q + 'Clavicle', 'B_Spine2', P_('clav'), bone(P_('shoulder') - P_('clav'), Y)); ua = limb(P_('elbow') - P_('shoulder'), hin); fa = limb(P_('wrist') - P_('elbow'), hin); add(q + 'UpperArm', q + 'Clavicle', P_('shoulder'), ua); add(q + 'Elbow', q + 'UpperArm', P_('elbow'), ua); add(q + 'Forearm', q + 'UpperArm', P_('elbow'), fa); add(q + 'ForearmTwist', q + 'Forearm', P_('elbow') + (P_('wrist') - P_('elbow')) * .55, fa)
    F = [[k_un(x, k) for x in ED[f'F{i}']] for i in range(5)]; w = P_('wrist'); FD = un((F[1][0] + F[2][0] + F[3][0] + F[4][0]) / 4 - w); A = F[1][0] - F[4][0]; A = un(A - FD * (A @ FD)); N = np.cross(FD, A) * k; GR[s] = (w, FD, A, N); hx = -FD; add(q + 'Hand', q + 'Forearm', w, np.c_[hx, A, np.cross(hx, A)]); tips[s] = np.array([F[i][3] for i in range(5)])      # hand: y towards the thumb, N out of the palm or the back
    pal = N if (F[0][3] - w) @ N > 0 else -N; GR[s] = (w, FD, A, pal)
    for f in range(5):
        pr = q + 'Hand'
        for i in range(3): d = F[f][i + 1] - F[f][i]; h = np.cross(un(d), pal) if f else np.cross(un(d), un(pal * .55 - A * .6 + FD * .1)); n = f'{q}Finger{f}{i if i else ""}'; add(n, pr, F[f][i], limb(d, h)); pr = n      # + about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', P_('hip'), limb(P_('knee') - P_('hip'), -X)); add(q + 'Knee', q + 'Thigh', P_('knee'), limb(P_('knee') - P_('hip'), -X)); add(q + 'Calf', q + 'Thigh', P_('knee'), limb(P_('ankle') - P_('knee'), -X)); add(q + 'Hem', 'B_Pelvis', P_('hip'), up)
    fw = un((P_('toe') - P_('ankle')) * [1, 1, 0]); add(q + 'Foot', q + 'Calf', P_('ankle'), np.c_[Z, np.cross(fw, Z), fw]); toe = k_un(np.mean(ED['toe'][:4], 0) * [1, 1, 0] + [0, 0, .026], k); add(q + 'Toe0', q + 'Foot', toe, np.c_[-fw, np.cross(fw, Z), Z])
# aprons: two chains of four in front and behind
AP = dict(F=dict(x=.045, z=[.930, .835, .740, .645], y=[-.150, -.158, -.162, -.166]), B=dict(x=.075, z=[.930, .850, .765, .680], y=[.150, .172, .178, .182]))
for a, d in AP.items():
    for s, k in (('L', 1), ('R', -1)):
        pr = 'B_Pelvis'
        for i in range(4): n = f'B_Apron{a}{s}{i}'; add(n, pr, [d['x'] * k, d['y'][i], d['z'][i]], up); pr = n
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); assert all(np.linalg.det(x[3]) > .999 for x in JT); POS = np.array([x[2] for x in JT]); print('joints', NJ)
# ---- game meshes: budget per part (triangles)
BUD = dict(Trunk=1060, ShoulderCap=220, Arm=580, Leg=800, Hand=740, Foot=375, Pelvis=230, LegHem=128, Belt=140, ApronFront=248, ApronBack=248, Bracer=177, Anklet=177, HeadCloth=860, Crown=520, Horn=84, Socket=66, Beard=128, Collar=640, Studs=286, Head=940)
PT = {f.stem: load(f.stem) for f in sorted((W / 'parts').glob('*.npz'))}; pn = [n for n in PT if PT[n].lv is not None]
dirs = unit(np.random.default_rng(3).normal(size=(64, 3)))
def hidden(n, against, far, pick=None):                    # faces from which every way out is blocked within `far` (rest pose; only parts that move together are asked)
    v, T = PT[n].lv, tris(PT[n].lf)[0]; ob = [(PT[a].lv, tris(PT[a].lf)[0]) for a in against]; V = np.vstack([a for a, _ in ob]); o = np.cumsum([0] + [len(a) for a, _ in ob]); t = Tree(V, np.vstack([f + o[i] for i, (_, f) in enumerate(ob)])); g = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); g = unit(g); hid = np.ones(len(T), bool); c = v[T].mean(1)
    for p in (c, *(v[T[:, i]] * .86 + c * .14 for i in range(3))):
        for d in dirs:
            up_ = g @ d > .06; i = np.flatnonzero(up_ & hid)
            if len(i): hid[i[t.rays(p[i] + g[i] * 2e-4, d, far)[1] < 0]] = False
    return hid if pick is None else hid & pick(c, g)
CH_ = dict(Arm=limbs.ARM_, Leg=limbs.LEG_)
def fist_pose(n, v):
    """the hand's points with the fist of scripts/fist.json closed (as motion.fingers does it): the mesh is thinned for the open and the closed hand at once"""
    from scipy.spatial.transform import Rotation as Ro
    s = n[-1]; q = f'B_{s}_'; F = json.loads((P / 'scripts/fist.json').read_text()); H, B_ = np.array(F['hinge'], float), np.array(F['base'], float) * ([1, 1, 1] if s == 'L' else [1, -1, -1]); par = [ix[x[1]] if x[1] else -1 for x in JT]; R0 = np.array([x[3] for x in JT]); R = R0.copy(); p = POS.copy()
    for f in range(5):
        for i in range(3): k = ix[f'{q}Finger{f}{i if i else ""}']; a = par[k]; R[k] = R[a] @ R0[a].T @ (Ro.from_rotvec(B_[f]).as_matrix() if i == 0 else np.eye(3)) @ R0[k] @ Ro.from_rotvec([0, math.radians(H[f, i]), 0]).as_matrix(); p[k] = p[a] + R[a] @ R0[a].T @ (POS[k] - POS[a])
    w = weights(n, v, np.arange(len(v))); A = R @ R0.transpose(0, 2, 1); return np.einsum('vj,jab,vb->va', w, A, v) + w @ (p - np.einsum('jab,jb->ja', A, POS))
def label(part, WW, pn):
    """arm and leg are one skin each; for the gates and measures their points carry the name of the segment they ride on"""
    pn = list(pn); part = np.array(part); own = np.array(names)[WW.argmax(1)]
    for b, js in (('Arm', dict(UpperArm='UpperArm', Elbow='Elbow', Forearm='Forearm')), ('Leg', dict(Thigh='Thigh', Knee='Knee', Calf='Shin'))):
        for s in 'LR':
            i = pn.index(f'{b}.{s}'); m = part == i
            for j, nm in js.items(): pn.append(f'{nm}.{s}'); part[m & (own == f'B_{s}_{j}')] = len(pn) - 1
    return part, pn
GONE = {}
def calm_(v, T, k):
    e = np.unique(np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, [2, 0]]]), 1), axis=0); d = np.bincount(e.ravel(), minlength=len(v))[:, None].clip(1); x = v.copy()
    for i in range(k):
        for l in (.5, -.52): m = np.zeros_like(x); np.add.at(m, e[:, 0], x[e[:, 1]]); np.add.at(m, e[:, 1], x[e[:, 0]]); x = x + l * (m / d - x)
    b_ = np.bincount(np.unique(np.sort(np.vstack([T[:, :2], T[:, 1:], T[:, [2, 0]]]), 1), axis=0, return_counts=True)[1]); return x
def low(n):
    p = PT[n]; b, s = n.split('.')[0], n[-2:] if n[-2:] in ('.L', '.R') else ''; v = p.lv.copy(); T, src = tris(p.lf)
    if b in ('Trunk', 'Arm', 'Leg'): v = calm_(v, T, 14 if b == 'Trunk' else 5)      # narrow grooves are for the normal map: thinned, they fold into black cracks
    M = p.lm[src]; keep = np.ones(len(T), bool); c = v[T].mean(1)
    if b in ('Belt',): keep &= ~hidden(n, ['Belt', 'Trunk', 'Pelvis', 'ApronFront', 'ApronBack'], .030)
    if b == 'Bracer': keep &= ~hidden(n, [n, 'Arm' + s], .030)
    if b == 'Anklet': keep &= ~hidden(n, [n, 'Leg' + s], .030)
    if b in ('Arm', 'Leg'): u_ = CH_[b].where(c * [-1 if s == '.R' else 1, 1, 1])[0]
    if b == 'Arm': keep &= ~(hidden(n, [n, 'Bracer' + s], .060) & (u_ > .10)) & ~(hidden(n, [n, 'ShoulderCap' + s], .040) & (u_ < -.10))
    if b == 'Leg': keep &= ~(hidden(n, [n, 'Anklet' + s], .060) & (u_ > .16))
    if b == 'ShoulderCap': keep &= ~hidden(n, [n, 'Arm' + s], .030)
    if b == 'Trunk': keep &= ~(hidden(n, ['Trunk', 'Collar', 'Head'], .070) & (c[:, 2] > 1.27)) & (c[:, 2] > .930)
    if b == 'Pelvis': keep &= c[:, 2] < .944
    if b in ('Crown', 'Socket', 'Horn', 'Beard'): keep &= ~hidden(n, ['Crown', 'Socket.L', 'Socket.R', 'Horn.L', 'Horn.R', 'HeadCloth', 'Head', 'Beard'], .10)
    if b == 'Head': keep &= ~(hidden(n, ['Head', 'HeadCloth', 'Crown'], .25) & (c[:, 2] > 1.44)) & ~((c[:, 1] > -.050) & (c[:, 2] > 1.455))
    if b == 'HeadCloth': keep &= ~(hidden(n, ['Head', 'HeadCloth', 'Crown'], .30) & (c[:, 2] > 1.50))
    T, M = T[keep], M[keep]; g = np.full(len(M), 'x'); dens = None
    if b == 'Head': dens = lambda q: ss(-.10, -.14, q[:, 1]) * ss(1.40, 1.43, q[:, 2]) * ss(1.60, 1.56, q[:, 2])
    if b == 'Collar': dens = lambda q: .10 + .55 * ss(.085, .115, np.abs(q[:, 0])) * ss(.255, .215, np.abs(q[:, 0]))      # where the flaps bend the rows stay
    if b == 'Hand': J_ = np.array([k_un(ED[f'F{i}'][m], -1 if s == '.R' else 1) for i in range(5) for m in ((0, 1, 2) if i else (1, 2))]); dens = lambda q: .12 + .75 * ss(.020, .008, np.linalg.norm(q[:, None] - J_[None], axis=2).min(1))      # the knuckles keep their rows: a fist folds there
    if b in ('Arm', 'Leg'): dens = lambda q: .10 + .32 * np.exp(-(CH_[b].where(q * [-1 if s == '.R' else 1, 1, 1])[0] / .050) ** 4)      # the rows over the joint stay: there the skin gives
    more = [fist_pose(n, v)] if b == 'Hand' else ()
    if b in ('Belt', 'Crown', 'Beard', 'ApronFront', 'ApronBack', 'LegHem'): M = np.where(np.char.startswith(M.astype(str), 'cloth'), 'clothA', M)      # stripes are paint, not geometry
    if len(T) > BUD[b]: u, t, sr = thin(v, T, BUD[b], dens, M=M if b in ('Crown', 'HeadCloth') else None, more=more); M = M[sr]
    else: u, i = np.unique(T, return_inverse=True); t = i.reshape(-1, 3)
    if b in ('Leg', 'Arm', 'Trunk', 'Head'):          # crumbs of one to three faces that the hidden-face pass left in the dark
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; e = np.vstack([t[:, :2], t[:, 1:]]); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u),) * 2), directed=False); big = np.bincount(l[t[:, 0]], minlength=l.max() + 1) > 3; ok = big[l[t[:, 0]]]; us, i = np.unique(t[ok], return_inverse=True); t, M, u = i.reshape(-1, 3), M[ok], u[us]
    if b == 'HeadCloth':                                   # every pleat shades for itself: the points in the valleys are doubled
        B = M == 'clothB'; both = np.zeros(len(u), int); both[np.unique(t[B])] += 1; both[np.unique(t[~B])] += 1; d = np.flatnonzero(both == 2); new = np.arange(len(u)); new[d] = len(u) + np.arange(len(d)); t = t.copy(); t[B] = new[t[B]]; u = np.r_[u, u[d]]
    x = v[u]
    if b == 'ShoulderCap':                                 # what the collar covers lies a little lower: the raised or forward arm then has room under it (nobody sees it)
        nn = normals(x, t); co = PT['Collar']; tc = Tree(co.v, tris(co.f)[0]); d = tc.rays(x, nn, .060)[0]; c_ = (d < .059).astype(float); e = np.vstack([t[:, :2], t[:, 1:], t[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]])
        for _ in range(3): m_ = np.zeros(len(x)); k_ = np.zeros(len(x)); np.add.at(m_, e[:, 0], c_[e[:, 1]]); np.add.at(k_, e[:, 0], 1); c_ = np.minimum(c_, .5 * c_ + .5 * m_ / np.maximum(k_, 1))
        x = x - nn * (SHAVE * c_)[:, None]; print(n, 'covered', round(float((c_ > .5).mean()), 2))
    return x, t, M, u
SHAVE = .014
from concurrent.futures import ProcessPoolExecutor
def one(n): w = np.zeros((n, NJ)); return w
def ride(n, b): w = np.zeros((n, NJ)); w[:, ix[b]] = 1; return w
def move(w, a, b, k): x = w[:, ix[a]] * k; w[:, ix[a]] -= x; w[:, ix[b]] += x
wn = EW['names'].tolist()
def weights(n, v, u):
    b, s = n.split('.')[0], n[-1] if n[-2:] in ('.L', '.R') else ''; k = -1 if s == 'R' else 1; q = f'B_{s}_'; x, y, z = v.T; ax = np.abs(x); side = {t: ss(-.004, .004, x * o) for t, o in (('L', 1), ('R', -1))}
    if b == 'Trunk':
        w = np.zeros((len(v), NJ)); a, c, d = ss(.940, 1.015, z), ss(1.010, 1.090, z), ss(1.075, 1.165, z); w[:, ix['B_Pelvis']] = 1 - a; w[:, ix['B_Spine']] = a * (1 - c); w[:, ix['B_Spine1']] = a * c * (1 - d); w[:, ix['B_Spine2']] = a * c * d
        for t, o in (('L', 1), ('R', -1)): move(w, 'B_Spine2', f'B_{t}_Clavicle', .45 * ss(1.22, 1.35, z) * ss(.085, .180, x * o))
        return w
    if b == 'ShoulderCap': return ride(len(v), q + 'UpperArm')
    if b in ('Arm', 'Leg'):                                # stiff above and below; over the joint the skin gives, half of the bend on the joint's own bone, more room on the outside of the bend than in its fold
        c = CH_[b]; u_, th = c.where(v * [k, 1, 1]); out = (.5 - .5 * np.cos(th)) if b == 'Arm' else (.5 + .5 * np.cos(th)); a, i, j = (.030 + .026 * out, .004 + .012 * out, (q + 'UpperArm', q + 'Elbow', q + 'Forearm')) if b == 'Arm' else (.040 + .042 * out, .001 + .010 * out, (q + 'Thigh', q + 'Knee', q + 'Calf')); f = .5 * ss(-a, -i, u_) + .5 * ss(i, a, u_); w = np.zeros((len(v), NJ)); w[:, ix[j[0]]] = np.maximum(1 - 2 * f, 0); w[:, ix[j[1]]] = 1 - np.abs(2 * f - 1); w[:, ix[j[2]]] = np.maximum(2 * f - 1, 0); return w
    if b == 'Bracer': return ride(len(v), q + 'ForearmTwist')
    if b == 'Hand':
        W0 = EW['hand'][u]; w = np.zeros((len(v), NJ))
        for i, m in enumerate(wn):
            if m.startswith('finger') and m[-1] == 'L': f, j_ = int(m[6]), int(m[8]); w[:, ix[f'{q}Finger{f - 1}{j_ - 1 if j_ > 1 else ""}']] += W0[:, i]
            elif m.startswith(('wrist', 'metacarpal', 'lowerarm')) and m[-1] == 'L': w[:, ix[q + 'Hand']] += W0[:, i]
        w[w.sum(1) < 1e-6, ix[q + 'Hand']] = 1; w = w ** 1.0; w /= w.sum(1)[:, None]      # stiffer fingers: the bend sits in the joint
        g = GR[s]; h = (v - g[0]) @ un(k_un(S['wrist'] - S['elbow'], k)); move(w, q + 'Hand', q + 'ForearmTwist', ss(.014, -.012, h)); return w
    if b == 'Anklet': return ride(len(v), q + 'Calf')
    if b == 'Foot':
        an = POS[ix[q + 'Foot']]; to = POS[ix[q + 'Toe0']]; fw = un((to - an) * [1, 1, 0]); r = (v - an) @ fw; r0 = (to - an) @ fw; w = ride(len(v), q + 'Foot'); move(w, q + 'Foot', q + 'Toe0', ss(r0 - .012, r0 + .016, r)); move(w, q + 'Foot', q + 'Calf', ss(.006, .034, (v - an) @ un(POS[ix[q + 'Calf']] - an))); return w
    if b == 'Pelvis':                                      # the brief's edge goes with its striped hem, or it looks out beside it in every crouch
        from scipy.spatial import cKDTree
        w = ride(len(v), 'B_Pelvis')
        for s_, k_ in (('L', 1), ('R', -1)): hv = np.load(P / f'work/parts/LegHem.{s_}.npz')['v']; d_, _ = cKDTree(hv).query(v); move(w, 'B_Pelvis', f'B_{s_}_Hem', ss(.085, -.045, y) * ss(.055, .018, d_) * ss(-.002, .050, x * k_))
        return w
    if b == 'Belt': return ride(len(v), 'B_Pelvis')
    if b == 'LegHem': w = ride(len(v), 'B_Pelvis'); move(w, 'B_Pelvis', q + 'Hem', ss(.085, -.045, y)); return w
    if b in ('ApronFront', 'ApronBack'):
        a = b[5]; d = AP[a]; w = np.zeros((len(v), NJ)); zz = np.array(d['z']); e = .022; l = ss(-d['x'], d['x'], x); m = [1 - ss(zz[0] - e, zz[0] + e, z)]; m = np.zeros((5, len(v))); r = np.ones(len(v))
        for i in range(4): c = ss(zz[i] + e, zz[i] - e, z); m[i] = r * (1 - c); r = r * c
        m[4] = r; w[:, ix['B_Pelvis']] = m[0]
        for i in range(4): w[:, ix[f'B_Apron{a}L{i}']] = m[i + 1] * l; w[:, ix[f'B_Apron{a}R{i}']] = m[i + 1] * (1 - l)
        return w
    if b in ('Collar', 'Studs'):
        w = ride(len(v), 'B_Spine2')
        for t, o in (('L', 1), ('R', -1)): move(w, 'B_Spine2', f'B_{t}_Flap', ss(.095, .200, x * o) * ss(1.20, 1.33, z))
        # behind it lies on the back like leather: it takes the weights of the trunk under it, so it bends with him and never stands off
        from scipy.spatial import cKDTree
        T = PT['Trunk']; k_ = T.v[:, 1] > 0; bw = weights('Trunk', T.v[k_], None); d_, j_ = cKDTree(T.v[k_] * [1, .3, 1]).query(v * [1, .3, 1], k=12); q_ = 1 / (d_ + .004) ** 2; bw = (bw[j_] * (q_ / q_.sum(1)[:, None])[..., None]).sum(1); bw[:, [i for i, n_ in enumerate(names) if 'Clavicle' in n_]] = 0; bw /= bw.sum(1)[:, None]
        k_ = ss(.050, .105, y) * ss(1.365, 1.315, z) * w[:, ix['B_Spine2']]; w[:, ix['B_Spine2']] -= k_; w += bw * k_[:, None]; return w
    if b == 'HeadCloth':
        w = ride(len(v), 'B_Head'); d = ss(1.545, 1.410, z); a = np.degrees(np.arctan2(ax, y + .02)); bk = ss(75, 40, a)
        for t, o in (('L', 1), ('R', -1)): w[:, ix[f'B_Cloth_{t}']] = d * (1 - bk) * (x * o > 0)
        w[:, ix['B_Cloth_B']] = d * bk; w[:, ix['B_Head']] = 1 - d; return w
    if b == 'Beard': w = ride(len(v), 'B_Head'); move(w, 'B_Head', 'B_Beard', ss(1.424, 1.400, z)); move(w, 'B_Beard', 'B_Beard1', ss(1.375, 1.335, z)); return w
    if b in ('Crown', 'Socket', 'Horn'): return ride(len(v), 'B_Head')
    if b == 'Head':
        w = ride(len(v), 'B_Head'); jaw = ss(-.085, -.110, y) * ss(1.395, 1.405, z); a = (1 - ss(1.385, 1.440, z)) * (1 - jaw); move(w, 'B_Head', 'B_Neck', a); move(w, 'B_Neck', 'B_Spine2', ss(1.400, 1.365, z)); return w
    raise SystemExit('no weights for ' + n)
def sheet(v, t, w):
    """The inner sheet of the collar moves exactly as the outer one over it, or it comes through where the flap bends."""
    from scipy.spatial import cKDTree
    g = unit(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); c = v[t].mean(1) - [0, .0, 1.20]; o = np.zeros(len(v), bool); o[t[(g * unit(c)).sum(1) >= 0]] = True; d, j = cKDTree(v[o]).query(v[~o], k=4); q = 1 / (d + .002) ** 2; w = w.copy(); w[~o] = (w[o][j] * (q / q.sum(1)[:, None])[..., None]).sum(1); return w
def deeper(v, t, by=.0095):
    """The collar's inner sheet lies deeper, or it looks through the thinned outer one where the flap bends (nobody sees it: it faces chest and shoulders)."""
    g = unit(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); c = v[t].mean(1) - [0, .0, 1.20]; inn = (g * unit(c)).sum(1) < 0; out = np.zeros(len(v), bool); out[t[~inn]] = True; q = ~out & (np.abs(v[:, 0]) > .05); n_ = np.zeros_like(v); [np.add.at(n_, t[:, i], g * inn[:, None]) for i in range(3)]; v = v.copy(); v[q] += unit(n_[q]) * (by * ss(.150, .105, np.abs(v[q, 0])))[:, None]; print('collar inner sheet deeper:', q.sum(), 'of', len(v)); return v
def under(v, t, by=.016):
    """Chest and back under the collar lie deeper, or they come through where the collar follows a shoulder (nobody sees them there)."""
    from scipy.spatial import cKDTree
    co = PT['Collar']; tc = Tree(co.v, tris(co.f)[0]); nn = normals(v, t); hid = tc.rays(v + nn * 1e-4, nn, .045)[0] < .044; d = cKDTree(v[~hid]).query(v)[0]; print('trunk under the collar:', int(hid.sum()), 'of', len(v)); return v - nn * (by * ss(.006, .030, d) * hid)[:, None]
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: res = dict(zip(pn, ex.map(low, pn)))
    for n in ('Hand', 'Foot'): a, b = PT[n + '.L'].lv, PT[n + '.R'].lv; assert np.abs(a * [-1, 1, 1] - b).max() < 1e-6; v, t, M, u = res[n + '.L']; res[n + '.R'] = (v * [-1, 1, 1], t[:, ::-1], M, u)
    V, FC, WW, NR, part, mat, o, cnt = [], [], [], [], [], [], 0, {}
    for i, n in enumerate(pn):
        v, t, M, u = res[n]; v = deeper(v, t) if n == 'Collar' else v; w = weights(n, v, u); v = under(v, t) if n == 'Trunk' else v; w = sheet(v, t, w) if n == 'Collar' else w; V.append(v); FC.append(t + o); WW.append(w); NR.append(normals(v, t, 1.5)); part += [i] * len(v); mat += M.tolist(); o += len(v); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(t)
    V, FC, WW, NR = map(np.vstack, (V, FC, WW, NR)); np.put_along_axis(WW, np.argsort(WW, 1)[:, :-4], 0, 1); WW[WW < .01] = 0; assert (WW.sum(1) > 0).all(); WW /= WW.sum(1)[:, None]
    skins = np.array(part); part, pn = label(part, WW, pn)
    np.savez_compressed(W / 'rig.npz', skin=skins, v=V, n=NR, f=FC, w=WW, part=np.array(part), parts=np.array(pn), mat=np.array(mat), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=POS, R=np.array([x[3] for x in JT]), tipsL=tips['L'], tipsR=tips['R'], palmL=GR['L'][3], palmR=GR['R'][3])
    print('RIG', len(V), 'verts', len(FC), 'triangles; influences', np.bincount((WW > 0).sum(1)).tolist(), round(time.time() - t0), 's'); print(cnt)
