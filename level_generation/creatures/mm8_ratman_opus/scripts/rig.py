"""One game mesh from all parts, the skeleton (x back along the bone, y the hinge) and the weights -> work/rig.npz. Joint names as in the installed model, plus B_Jaw and the ear and cloth joints."""
import json, sys
from nb import *
from joints import J, L, TAIL
import body as B, head as H
import skin as SK
from sdf import cone as _c
from scipy.spatial import cKDTree
X, Y, Z = np.eye(3); un = unit; JT = []; w_ = lambda q, k=1: np.array([q[0] * k, -q[1], q[2]], float)
def limb(d, hinge): x = -un(d); y = un(hinge - x * (hinge @ x)); return np.c_[x, y, np.cross(x, y)]
def bone(d, back): x = -un(d); z = un(back - x * (back @ x)); return np.c_[x, np.cross(z, x), z]
def add(n, p, pos, R): R = np.asarray(R, float); assert np.linalg.det(R) > .999, n; JT.append((n, p, np.asarray(pos, float), R))
up = np.c_[-Z, X, np.cross(-Z, X)]; j = J
add('B_Pelvis', None, j['Pelvis'], up); add('B_Spine', 'B_Pelvis', j['Spine'], up); add('B_Spine1', 'B_Spine', j['Spine1'], up); add('B_Spine2', 'B_Spine1', j['Spine2'], up); add('B_Neck', 'B_Spine2', j['Neck'], up); add('B_Head', 'B_Neck', j['Head'], up); add('B_Jaw', 'B_Head', j['Jaw'], up)
for s, k in (('L', 1), ('R', -1)): add(f'B_{s}_Ear', 'B_Head', H.to(H.EAR) * [k, 1, 1], up)
GR = {}; ARMS = {}
for s, k in (('L', 1), ('R', -1)):
    q = f'B_{s}_'; m = np.array([k, 1, 1]); l = {a: b * m for a, b in L.items()}; add(q + 'Clavicle', 'B_Spine2', l['Clavicle'], bone(l['UpperArm'] - l['Clavicle'], Y)); he = un(np.cross(l['Forearm'] - l['UpperArm'], l['Hand'] - l['Forearm'])) * 1.0
    he = he * np.sign(he @ X) if abs(he @ X) > .1 else he; ua = limb(l['Forearm'] - l['UpperArm'], he); add(q + 'UpperArm', q + 'Clavicle', l['UpperArm'], ua); add(q + 'UpperArmTwist', q + 'UpperArm', l['UpperArm'], ua); fa = limb(l['Hand'] - l['Forearm'], he); add(q + 'Forearm', q + 'UpperArm', l['Forearm'], fa); add(q + 'ForearmTwist', q + 'Forearm', (l['Forearm'] + l['Hand']) / 2, fa); ARMS[s] = he
    F_, A, N = (w_(B.HAND[i], k) for i in (0, 1, 2)); N = -N      # along the fingers, towards the thumb, out of the palm
    F_ = un(F_); A = un(A - F_ * (A @ F_)); N = un(N - F_ * (N @ F_)); add(q + 'Hand', q + 'Forearm', l['Hand'], np.c_[-F_, A, np.cross(-F_, A)]); GR[s] = (l['Hand'], F_, A, N)
    for f in '0124':
        P3 = np.array([w_(B.hw(x), k) for x in B.FING[f]]); pr = q + 'Hand'
        for i in range(3): d = P3[i + 1] - P3[i]; h = np.cross(un(d), N) if f != '0' else np.cross(un(d), un(N * .55 - A * .6 + F_ * .1)); n = f'{q}Finger{f}{i if i else ""}'; add(n, pr, P3[i], limb(d, h)); pr = n      # + about y closes the finger
    add(q + 'Thigh', 'B_Pelvis', l['Thigh'], limb(l['Calf'] - l['Thigh'], -X)); add(q + 'Calf', q + 'Thigh', l['Calf'], limb(l['Foot'] - l['Calf'], -X)); fw = w_(B.FD, k); add(q + 'Foot', q + 'Calf', l['Foot'], np.c_[Z, np.cross(fw, Z), fw]); add(q + 'Toe0', q + 'Foot', w_(B.fw(.082, .0, .020), k), np.c_[-fw, np.cross(fw, Z), Z])
G = json.loads((P / 'scripts/grip.json').read_text()) if (P / 'scripts/grip.json').exists() else dict(origin=[.080, .004, .030], axes=[[.954, -.30, 0], [.30, .954, 0]]); w0, F_, A, N = GR['R']; FAN = np.c_[F_, A, N]; y_ = un(FAN @ np.array(G['axes'][1])); x_ = FAN @ np.array(G['axes'][0]); x_ = un(x_ - y_ * (x_ @ y_)); add('Sword', 'B_R_Hand', w0 + FAN @ np.array(G['origin']), np.c_[x_, y_, np.cross(x_, y_)])
pr = 'B_Pelvis'
for i, p in enumerate(TAIL): d = (TAIL[i + 1] if i < 7 else w_(B.TT[-1])) - p; add(f'Tail{i}', pr, p, limb(d, X)); pr = f'Tail{i}'
names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; NJ = len(names); print('joints', NJ); JP = {x[0]: x[2] for x in JT}
def one(n, b): w = np.zeros((n, NJ)); w[:, ix[b]] = 1; return w
def move(w, a, b, k=1.): x = w[:, ix[a]] * k; w[:, ix[a]] -= x; w[:, ix[b]] += x
def smooth(w, E, it, k=None):
    n = np.maximum(np.bincount(E.ravel(), minlength=len(w)), 1)[:, None]; k = 1. if k is None else k[:, None]
    from scipy.sparse import coo_matrix; A = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(len(w),) * 2).tocsr()
    for _ in range(it): w = w + .5 * k * (A @ w / n - w)
    return w
# ---- bare body: weights as functions of the place
AX = np.array([J[n] for n in ('Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')]) * [1, -1, 1]
def along(q):                                             # how far up the trunk: 0 pelvis .. 5 head, by planes square to the spine
    s = np.linspace(0, 1, 400); c = np.array([np.interp(s * 5, range(6), AX[:, k]) for k in (1, 2)]).T; from scipy.ndimage import gaussian_filter1d; c = gaussian_filter1d(c, 22, axis=0, mode='nearest'); t = un(np.gradient(c, axis=0)); d = q[:, None, 1:] - c[None]; o = np.abs((d * t[None]).sum(2)) + .25 * np.linalg.norm(d, axis=2); return s[o.argmin(1)] * 5
def trunkw(q):
    u = np.concatenate([along(q[i:i + 20000]) for i in range(0, len(q), 20000)]); w = np.zeros((len(q), NJ)); K = ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head']; cum = [np.ones(len(q))] + [ss(i - .40, i + .42, u) for i in range(1, 6)] + [np.zeros(len(q))]
    for i, n in enumerate(K): w[:, ix[n]] = cum[i] - cum[i + 1] if i < 5 else cum[5]
    return np.clip(w, 0, 1), u
hq = lambda q: (q - B.H_) @ B.HAND.T
def seg(p, a, b): d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1), ((p - a) @ d) / (d @ d)
def bodyw(v, jaw=True):
    sg = np.where(v[:, 0] >= 0, 1, -1); q = np.c_[np.abs(v[:, 0]), -v[:, 1], v[:, 2]]; w, u = trunkw(q); hd = ss(.268, .345, q[:, 1] - .55 * (q[:, 2] - 1.38)); hd = np.where(q[:, 1] > .2, hd, 0); w *= (1 - hd)[:, None]; w[:, ix['B_Head']] += hd
    if jaw:                                              # below the slit of the mouth
        y, z = q[:, 1], q[:, 2]; y, z = y + H.SH[1], z + H.SH[2]; mid = np.interp(y, [.34, .418, .46, .50, .56, .70], [1.322, 1.298, 1.2925, 1.281, 1.2635, 1.236]); a = ss(.005, -.005, z - mid) * ss(.400, .425, y) + ss(.022, -.030, z - mid) * (1 - ss(.400, .425, y)) * ss(.318, .385, y); a = a * (q[:, 0] < .09); w *= (1 - a)[:, None]; w[:, ix['B_Jaw']] += a
    e = ss(-.004, .014, (q - H.to(H.EAR) * [1, -1, 1]) @ un([.20, -.10, 1.])) * (np.linalg.norm(q - H.to(H.EAR + [0.012, 0, .036]) * [1, -1, 1], axis=1) < .062)
    out = np.zeros_like(w)
    for s, k in (('L', 1), ('R', -1)):
        on = sg == k; p = q[on]; ww = w[on].copy(); ww[:, ix['B_Head']] -= e[on] * ww[:, ix['B_Head']]; ww[:, ix[f'B_{s}_Ear']] += e[on] * w[on][:, ix['B_Head']]; Q = f'B_{s}_'
        t = (p - B.S_) @ B.ua / np.linalg.norm(B.E_ - B.S_); da = B.arm(p) - B.trunk(p); a = ss(-.20, .16, t + .9 * (p[:, 0] - .235)) * ss(.055, -.030, da) * (p[:, 0] > .10); a = np.maximum(a, ss(.10, .22, t) * (p[:, 0] > .21)); cl = .62 * ss(.075, .19, p[:, 0]) * ss(1.20, 1.34, p[:, 2]) * (1 - hd[on]) * (u[on] < 4.2); ww[:, ix[Q + 'Clavicle']] += cl * ww[:, [ix['B_Spine2'], ix['B_Spine1'], ix['B_Neck']]].sum(1)
        for n in ('B_Spine2', 'B_Spine1', 'B_Neck'): ww[:, ix[n]] *= 1 - cl
        ww *= (1 - a)[:, None]; f = (p - B.E_) @ B.fa; g_ = np.linalg.norm(B.H_ - B.E_); bis = un(B.ua + B.fa); e_ = (p - B.E_) @ bis; el = ss(-.034, .034, e_); kt = ss(.15, .75, t); ha = ss(-.022, .020, (p - B.H_) @ un(B.fa + B.HX)) * (f > g_ * .7); ft = ss(.12, .85, f / g_); A = a * (1 - el)
        ww[:, ix[Q + 'UpperArmTwist']] += A * (1 - kt); ww[:, ix[Q + 'UpperArm']] += A * kt; ww[:, ix[Q + 'Forearm']] += a * el * (1 - ft); ww[:, ix[Q + 'ForearmTwist']] += a * el * ft * (1 - ha); hw_ = a * el * ft * ha; h = hq(p); D = []; W_ = []
        for fn in '0124':
            pt = B.FING[fn]; d3 = np.array([seg(h, pt[i], pt[i + 1])[0] - B.FR[fn][i] for i in range(3)]); D.append(d3.min(0)); x = np.zeros((len(p), 4)); r = B.FR[fn]; c = [np.ones(len(p))]
            for i in range(3): ax_ = un(un(pt[i + 1] - pt[i]) + (un(pt[i] - pt[i - 1]) if i else un(pt[1] - pt[0]))); wd = r[i] * (.95 if i else 1.15); c.append(np.where(D[-1] < .03, ss(-wd, wd, (h - pt[i]) @ ax_), 0))
            c[2] = np.minimum(c[2], c[1]); c[3] = np.minimum(c[3], c[2]); x[:, 0] = 1 - c[1]; x[:, 1] = c[1] - c[2]; x[:, 2] = c[2] - c[3]; x[:, 3] = c[3]; W_.append(x)
        D = np.array(D).T; b = D.argmin(1); K = ['0', '1', '2', '4']; o2 = np.sort(D, 1); 
        for i, fn in enumerate(K):
            m = b == i; x = W_[i][m] * hw_[m][:, None]; ww[np.ix_(np.nonzero(m)[0], [ix[Q + 'Hand'], ix[f'{Q}Finger{fn}'], ix[f'{Q}Finger{fn}1'], ix[f'{Q}Finger{fn}2']])] += x
        out[on] = ww
    return out
class Src:
    """weights of a surface at the nearest point"""
    def __init__(s, v, f, w): s.t = Tree(v, f); s.v, s.w = np.asarray(v, float), w
    def __call__(s, p):
        q, i, _ = s.t.near(p); T = s.t.T[i]; a, b, c = s.v[T[:, 0]], s.v[T[:, 1]], s.v[T[:, 2]]; e0, e1, e2 = b - a, c - a, q - a; d00, d01, d11, d20, d21 = (np.einsum('ij,ij->i', x, y) for x, y in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1))); D = d00 * d11 - d01 ** 2 + 1e-18; u = np.clip((d11 * d20 - d01 * d21) / D, 0, 1); v = np.clip((d00 * d21 - d01 * d20) / D, 0, 1 - u); return s.w[T[:, 0]] * (1 - u - v)[:, None] + s.w[T[:, 1]] * u[:, None] + s.w[T[:, 2]] * v[:, None]
def legw(v):
    """pelvis, thigh, calf, foot, toes for bare legs, trousers and boots"""
    sg = np.where(v[:, 0] >= 0, 1, -1); q = np.c_[np.abs(v[:, 0]), -v[:, 1], v[:, 2]]; w = np.zeros((len(v), NJ)); sp_ = ss(.955, 1.03, q[:, 2]); hip = ss(.90, .77, q[:, 2] + .30 * (q[:, 1] + .10) * -1 - .20 * (q[:, 0] - .09)) * (1 - .75 * np.exp(-(q[:, 0] / .050) ** 2) * ss(.52, .60, q[:, 2])); tu, cu = un(B.K0 - B.H0), un(B.A0 - B.K0); kn = ss(-.050, .050, (q - B.K0) @ un(tu + cu)) * np.maximum(ss(.004, .055, q[:, 0]), ss(.56, .46, q[:, 2])); w[:, ix['B_Pelvis']] = (1 - hip) * (1 - sp_); w[:, ix['B_Spine']] = (1 - hip) * sp_
    mid = ss(-.050, .050, v[:, 0])                         # between the legs both thighs share
    for s, k in (('L', 1), ('R', -1)): m = mid if k > 0 else 1 - mid; w[:, ix[f'B_{s}_Thigh']] = hip * (1 - kn) * m; w[:, ix[f'B_{s}_Calf']] = hip * kn * np.where(sg == k, 1., 0)
    return w
def bootw(v):
    sg = np.where(v[:, 0] >= 0, 1, -1); q = np.c_[np.abs(v[:, 0]), -v[:, 1], v[:, 2]]; r = q - B.fw(0, 0, 0); al = r @ B.FD; z = q[:, 2]; an = ss(.158, .088, z + .35 * al); t = ss(.060, .106, al) * an; w = np.zeros((len(v), NJ))
    for s, k in (('L', 1), ('R', -1)): m = sg == k; w[m, ix[f'B_{s}_Calf']] = (1 - an)[m]; w[m, ix[f'B_{s}_Foot']] = (an - t)[m]; w[m, ix[f'B_{s}_Toe0']] = t[m]
    return w
def tailw(v):
    q = v * [0, -1, 1]; c = B.TAILT.c; i = cKDTree(c).query(q)[1]; k = cKDTree(c).query(B.TJ)[1].astype(float); s = np.interp(i, k, np.arange(8)); s = np.where(i < k[0], (i - k[0]) / (k[1] - k[0]), s); w = np.zeros((len(v), NJ)); cum = [np.ones(len(v))] + [ss(n - .45, n + .45, s) for n in range(8)] + [np.zeros(len(v))]
    for n in range(9): w[:, ix['B_Pelvis'] if n == 0 else ix[f'Tail{n - 1}']] = cum[n] - cum[n + 1]
    return w
def islands(n, f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    T = tris(f)[0]; return connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(n, n)), directed=False)[1]
def solid(v, f, w):                                       # every loose piece turns as one
    c = islands(len(v), f); o = np.zeros((c.max() + 1, w.shape[1])); np.add.at(o, c, w); return (o / np.bincount(c)[:, None])[c]
BODY = {}
def drape(v, f, w):
    """over the shoulder the torn edge lies on the fur and falls with the arm: there the cloth takes the weights of the skin under it"""
    s = load('Skin'); T = tris(s.lf)[0]; sk = Src(s.lv, T, weights('Skin', s.lv, s.lf)); b = load('Vest'); import garment as GA; B_ = b.lv[np.unique(edges_open(tris(b.lf)[0][np.array([str(x) for x in b.lm])[tris(b.lf)[1]] == 'vest']))]; B_ = B_[GA.EDGE(B_)]
    k = (ss(.095, .022, cKDTree(B_).query(v)[0]) * ss(1.10, 1.17, v[:, 2]))[:, None]      # collar, lapels and arm holes go with the skin they lie on
    return w * (1 - k) + sk(v) * k
def edges_open(T): e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); u, i, c = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); return e[c[i.ravel()] == 1]
def weights(n, v, f):
    E = edges(f)
    if n == 'Skin': w = bodyw(v); return smooth(w, E, 2 if len(v) < 20000 else 6)
    if n == 'Vest':
        w = bodyw(v, False); keep = ['B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_L_Clavicle', 'B_R_Clavicle', 'B_L_UpperArmTwist', 'B_R_UpperArmTwist']; o = np.zeros_like(w); i = [ix[x] for x in keep]; o[:, i] = w[:, i]; o[:, ix['B_Spine2']] += np.maximum(0, w.sum(1) - o.sum(1)); w = o
        for s in 'LR': move(w, f'B_{s}_UpperArmTwist', f'B_{s}_Clavicle', .55 * ss(1.33, 1.28, v[:, 2])); move(w, f'B_{s}_Clavicle', 'B_Spine2', .30 * (1 - ss(.15, .19, np.abs(v[:, 0])) * ss(1.29, 1.35, v[:, 2])))      # over the shoulder the cloth goes down with the arm, under it it stays
        lg = legw(v); th = [ix['B_L_Thigh'], ix['B_R_Thigh']]; k = np.minimum(lg[:, th], .6); w *= (1 - k.sum(1))[:, None]; w[:, th] += k; c = islands(len(v), f); w = smooth(w, E, 4 if len(v) < 9000 else 10); w = drape(v, f, w); return pairs(v, w)      # the collar goes a little with the neck
    if n == 'Trousers': w = legw(v); w = smooth(w, E, 4 if len(v) < 9000 else 10); w = smooth(w, E, 10 if len(v) < 9000 else 40, ss(.095, .05, np.abs(v[:, 0])) * ss(.54, .58, v[:, 2]) * ss(.80, .72, v[:, 2])); return pairs(v, w)
    if n in ('Boots', 'Toes'): return bootw(v)
    if n in ('Laces', 'ToeClaws'): return solid(v, f, bootw(v)) if n == 'ToeClaws' else bootw(v)
    if n == 'Tail': return tailw(v)
    if n == 'HandClaws': w = solid(v, f, bodyw(v)); o = np.zeros_like(w); o[np.arange(len(v)), w.argmax(1)] = 1; return o
    if n in ('Eyes', 'UpperTeeth', 'Whiskers'): return one(len(v), 'B_Head')
    if n in ('LowerTeeth', 'Tongue'): return one(len(v), 'B_Jaw')
    if n in ('Belt',): return TR(v)
    if n in ('Pouch', 'Stud'): return np.tile(TR(PC[None]), (len(v), 1))
    if n == 'StrapEnd': return np.tile(TR(v[:4]).mean(0), (len(v), 1))
    raise SystemExit('no weights for ' + n)
def pairs(v, w):                                          # outer and inner layer of cloth move together
    t = cKDTree(v); i = t.query(v, 2)[1][:, 1]; d = np.linalg.norm(v - v[i], axis=1); o = w.copy(); m = d < .0062; o[m] = .5 * (w[m] + w[i[m]]); return o
def limit(w, n=4): o = np.argsort(w, 1)[:, :-n]; w = w.copy(); np.put_along_axis(w, o, 0, 1); w[w < .01] = 0; return w / w.sum(1)[:, None]
SWORD = ('SwBlade', 'SwGrip', 'SwCollar', 'SwPommel'); METAL = ()
if __name__ == '__main__':
    ps = [f.stem for f in sorted((W / 'parts').glob('*.npz')) if f.stem not in SWORD and f.stem != 'Sword']; tr = load('Trousers'); PC = load('Pouch').lv.mean(0); T0 = tris(tr.lf)[0]; TR = Src(tr.lv, T0, legw(tr.lv)); V, FC, WW, part, mat, NR = [], [], [], [], [], []; o = 0
    for k, n in enumerate(ps):
        p = load(n)
        if n == 'Toes':                                     # what the boot covers lies a little deeper, so that a bent foot does not come through the leather
            bo = load('Boots'); tb = Tree(bo.lv, tris(bo.lf)[0]); nn = normals(p.lv, tris(p.lf)[0]); h_, i_, _ = tb.rays(p.lv - nn * .004, nn, .035); p.lv = p.lv - nn * (.0035 * (i_ >= 0) * ss(.105, .085, (np.c_[np.abs(p.lv[:, 0]), -p.lv[:, 1], p.lv[:, 2]] - B.fw(0, 0, 0)) @ B.FD))[:, None]
        T, src = tris(p.lf); w = limit(weights(n, p.lv, p.lf)); V.append(p.lv); FC.append(T + o); WW.append(w); part += [k] * len(p.lv); mat += np.asarray(p.lm)[src].tolist(); NR.append(normals(p.lv, T)); o += len(p.lv); print(f'{n:12s}{len(T):6d}', end='  ' if k % 5 < 4 else '\n')
    V, FC, WW, NR = map(np.vstack, (V, FC, WW, NR)); np.savez_compressed(W / 'rig.npz', v=V, n=NR, f=FC, w=WW, part=np.array(part), parts=np.array(ps), mat=np.array(mat), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=np.array([x[2] for x in JT]), R=np.array([x[3] for x in JT]), handL=np.array(GR['L']), handR=np.array(GR['R'])); print('\nRIG', len(V), 'points', len(FC), 'triangles; joints', NJ, 'influences', np.bincount((WW > 0).sum(1)).tolist())
