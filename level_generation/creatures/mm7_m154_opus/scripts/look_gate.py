"""look_gate.py [clip ...] [yaw=0,60,-60] [pitch=0,35,-35]: the head turned as the game does it (game/fx/ActorModelAim.h: pitch, then yaw, half the turn on B_Neck and half on B_Head) on the frames of a clip, final game mesh.
Per turn the worst frame of: head parts inside collar, plates, quiver, arrows, strap, tunic (mm, both ways round); coif and neck skin coming out over the collar; face skin through the coif; hand, bow, string, arrow
against the head; longest stretch in coif and skin; rays round the neck that meet a back face first (holes). Turn 0,0 is the measure of what is there anyway. Blender (BVH)."""
import sys, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); PN = [str(x) for x in g['parts']]; N = [str(x) for x in g['names']]; V, W, F, part = g['v'].astype(float), g['w'], g['f'], g['part']; fp = part[F[:, 0]]; J, BR, PA = g['pos'], g['R'], g['parent']
dark = np.array([str(x) for x in g['mats']])[g['mat']] == 'dark'; a = sys.argv[sys.argv.index('--') + 1:]; opt = {k: [float(y) for y in v.split(',')] for k, v in (x.split('=') for x in a if '=' in x)}; clips = [x for x in a if '=' not in x] or ['Standing', 'Walking', 'Attack']
YA, PI_ = opt.get('yaw', [0, 60, -60]), opt.get('pitch', [0, 35, -35]); TURNS = [(0, 0)] + [(y, p) for y in YA for p in PI_ if (y, p) != (0, 0)]; nk, hd = N.index('B_Neck'), N.index('B_Head'); STEP = {'Standing': 12, 'Walking': 3, 'Running': 2, 'Fidget': 6, 'Hit': 2}
def below(j): return [i for i in range(len(N)) if i == j or any(True for _ in [0] if anc(i, j))]
def anc(i, j):
    while i >= 0:
        if i == j: return True
        i = PA[i]
    return False
KN, KH = below(nk), below(hd)
def rot(ax, t): ax = ax / np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def share(y, p):                                           # he faces -y: forward x up = -x
    M = rot(np.array([0, 0, 1.]), math.radians(y)) @ rot(np.array([-1., 0, 0]), math.radians(p)); t = math.acos(np.clip((np.trace(M) - 1) / 2, -1, 1))
    return np.eye(3) if t < 1e-6 else rot(np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]), t / 2)
def turned(R, p, S):
    R, p = R.copy(), p.copy()
    for j, K in ((nk, KN), (hd, KH)): o = p[j].copy(); R[K] = S @ R[K]; p[K] = (p[K] - o) @ S.T + o
    return R, p
def pose(R, p): A = R @ BR.transpose(0, 2, 1); q = p - np.einsum('jab,jb->ja', A, J); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ q
isp = lambda *n: np.isin(fp, [i for i, x in enumerate(PN) if x.split('.')[0] in n]); vis = lambda *n: F[isp(*n) & ~dark]; tree = lambda v, f: BVHTree.FromPolygons(v.tolist(), f.tolist())
def depth(pts, t, lim=.05):
    m = 0
    for q in pts:
        q = Vector(q); h, n, i, d = t.find_nearest(q, lim)
        if h is not None and (q - h).dot(n) < 0 and d > m:
            k = t.ray_cast(q + n * 1e-5, n, .4)
            if k[0] is not None and k[1].dot(n) > 0: m = d
    return m * 1000
def cross(v, fx, fy):
    """points of fx inside fy where the two skins cross, mm"""
    tx, ty = tree(v, fx), tree(v, fy); h = tx.overlap(ty)
    if not h: return 0
    i = np.unique([x[0] for x in h]); j = np.unique([x[1] for x in h]); return max(.5, depth(v[np.unique(fx[i])], ty), depth(v[np.unique(fy[j])], tx))
FACE = vis('Skin'); FACE = FACE[(V[FACE][:, :, 2] > 1.405).all(1)]; H = {'coif': vis('Coif'), 'helmet': vis('Helmet', 'Stud', 'Spike', 'SpikeBase', 'Socket'), 'horn': vis('Horn'), 'face': FACE}; O = {'collar': vis('Gorget'), 'plates': vis('Pauldron', 'Knobs'), 'quiver': vis('Quiver'), 'arrows': vis('Arrows', 'Fletching'), 'strap': vis('Strap'), 'tunic': vis('Tunic')}
ARM = {'hand': vis('Hand.L', 'Hand'), 'cuff': vis('Cuff'), 'mail': vis('Mail')}; PR = {n: np.load(P / f'work/{n}.npz') for n in ('bow', 'arrow')}
def out(v, tr, d, s, back):
    r = np.full(len(s), -1.)
    for i in range(len(s)):
        q = Vector(v[s[i]]); e = Vector(d[i]); h = tr.ray_cast(q, e, .06)[0]
        if h is None:
            k = tr.ray_cast(q, -e, back)[0]
            if k is not None: r[i] = (k - q).length
    return r
# what the collar covers at rest (coif, neck skin), and the skin that the coif covers
sp = N.index('B_Spine1'); C0 = []
tr = tree(V, vis('Gorget')); trc = tree(V, vis('Coif'))
for lo in ('Coif', 'Skin'):
    s = np.unique(vis(lo)); s = s[V[s, 2] > 1.20]; d = np.array([np.array(tr.find_nearest(Vector(V[x]))[1]) for x in s]); w = V[s] - np.array([0, -.022, 1.20]); w /= np.linalg.norm(w, axis=1)[:, None]; d = np.where((d * w).sum(1)[:, None] > 0, d, -d); k = np.array([tr.ray_cast(Vector(V[x]), Vector(e), .06)[0] is not None for x, e in zip(s, d)]); C0.append((lo + ' out of collar', vis('Gorget'), s[k], d[k], sp))
s = np.unique(vis('Skin')); d = V[s] - np.c_[np.zeros(len(s)), np.full(len(s), -.02), V[s, 2]]; d /= np.linalg.norm(d, axis=1)[:, None]; k = np.array([trc.ray_cast(Vector(V[x]), Vector(e), .05)[0] is not None for x, e in zip(s, d)]); C0.append(('skin out of coif', vis('Coif'), s[k], d[k], hd))
E_ = {n: np.unique(np.sort(np.vstack([vis(n)[:, [0, 1]], vis(n)[:, [1, 2]], vis(n)[:, [2, 0]]]), 1), axis=0) for n in ('Coif', 'Skin')}; L0 = {n: np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) for n, e in E_.items()}; E_ = {n: e[L0[n] > .005] for n, e in E_.items()}; L0 = {n: l[l > .005] for n, l in L0.items()}
def holes(v, ctr):
    """rays from round about at the neck: the first face met is a back face and no front face lies within 25 mm behind it"""
    t = tree(v, F); n = 0
    for az in range(-150, 181, 30):
        for el in (-25, 15, 45):
            z, e = math.radians(az), math.radians(el); d = np.array([math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)]); r = np.cross([0, 0, 1.], d); r /= np.linalg.norm(r); u = np.cross(d, r)
            for x in np.linspace(-.13, .13, 27):
                for y in np.linspace(-.09, .09, 19):
                    q = Vector(ctr + r * x + u * y + d * 1.); D = Vector(-d); h = t.ray_cast(q, D, 2.)
                    if h[0] is None or h[1].dot(D) < 0: continue
                    s = 0; p = h[0]
                    while s < .025:
                        k = t.ray_cast(p + D * 1e-4, D, .025 - s)
                        if k[0] is None: n += 1; break
                        if k[1].dot(D) < 0: break
                        s += k[3] + 1e-4; p = k[0]
    return n
for cl in clips:
    R, p, sc = c[cl + '|R'], c[cl + '|p'], c[cl + '|s']; fr = range(0, len(R), STEP.get(cl, 1)); print(f'LOOK {cl} {len(fr)} frames')
    for y, q in TURNS:
        S = share(y, q); res = {}
        def rec(k, d, f):
            if d > .45: o = res.setdefault(k, [0, f, 0]); o[2] += 1; o[:2] = [d, f] if d > o[0] else o[:2]
        for f in fr:
            R1, p1 = turned(R[f], p[f], S); v = pose(R1, p1)
            for a_, fa in H.items():
                for b_, fb in O.items():
                    if (a_, b_) in (('coif', 'collar'), ('coif', 'tunic'), ('face', 'tunic')): continue
                    rec(f'{a_}/{b_}', cross(v, fa, fb), f)
                if cl in ('Attack', 'Fidget'):
                    for b_, fb in ARM.items(): rec(f'{a_}/{b_}', cross(v, fa, fb), f)
                    for n, m in PR.items():
                        s_ = 1. if n == 'bow' else sc[f]
                        if s_ > 0: i = N.index(n.capitalize()); b = m['v'] * s_ @ R1[i].T + p1[i]; rec(f'{a_}/{n}', depth(b, tree(v, fa)) if tree(v, fa).overlap(tree(b, m['f'])) else 0, f)
            for nm, fb, s, d, j in C0: rec(nm, out(v, tree(v, fb), d @ (R1[j] @ BR[j].T).T, s, .012).max() * 1000, f)      # 12 mm: a longer ray crosses the opened mail and meets its far side
            for n, e in E_.items(): x = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1) / L0[n]; rec(f'stretch {n}', x.max() if x.max() > 2.2 else 0, f)
            if f in (0, 12, 24) and 'holes' in opt: rec('holes', holes(v, p1[nk] + np.array([0, -.02, .04])), f)
        print(f'  {y:+4.0f},{q:+3.0f}: ' + ('; '.join(f'{k} {d:.1f} (f{f}, {n}x)' for k, (d, f, n) in sorted(res.items(), key=lambda x: -x[1][0])) or 'nothing'), flush=True)
print('LOOK done')
