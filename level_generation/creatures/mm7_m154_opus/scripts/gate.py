"""Mesh gate on every frame of every clip: how deep (mm) hand, forearm, bow, string and arrow go into him and each other, plates and quiver against
head and arms, everything against the floor. gate.py [clip ...]. Depth: distance of a vertex behind the nearest front face; edges are sampled too."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR, F, part = g['v'], g['w'], g['pos'], g['R'], g['f'], g['part']; NM = [str(x) for x in g['names']]; PN = [str(x) for x in g['parts']]; bow, arr = np.load(P / 'work/bow.npz'), np.load(P / 'work/arrow.npz')
clips = a or sorted({k.split('|')[0] for k in c.files if k[0] != '_'} - {'Cast', 'Dead'}); vp = np.array(PN)[part]; hand = lambda s: W[:, [i for i, n in enumerate(NM) if n.startswith(f'B_{s}_Finger') or n == f'B_{s}_Hand']].sum(1)
# his right hand holds the bow, his left hand (glove and cuff) draws
sel = lambda *n: np.isin(vp, [x for x in PN if x.startswith(n)]); fs = lambda m: F[m[F].all(1)]; hB, hD = sel('Hand.R') & (hand('R') > .5), sel('Hand.L') & (hand('L') > .5)
G = {'body': sel('Tunic', 'Thighs', 'Boot', 'Belt', 'Buckle', 'Strap', 'Gorget'), 'head': sel('Skin', 'Coif', 'Helmet', 'Horn'), 'draw': hD, 'cuff': sel('Cuff') | (sel('Hand.L') & ~hD), 'bowhand': hB, 'mailB': sel('Mail.R') & (np.abs(V[:, 0]) > .31), 'mailD': sel('Mail.L') & (np.abs(V[:, 0]) > .31), 'plateB': sel('Pauldron.R'), 'plateD': sel('Pauldron.L'), 'sleeve': sel('Tunic') & (np.abs(V[:, 0]) > .2), 'quiver': sel('Quiver', 'Arrows', 'Fletching'), 'thigh': sel('Thighs'), 'sleeves': sel('Tunic') & (np.abs(V[:, 0]) > .17), 'mailtop': sel('Mail') & ~np.isin(np.arange(len(V)), []), 'tunic': sel('Tunic'), 'boot': sel('Boot'), 'skirt': sel('Tunic') & (V[:, 2] < .95) & np.isin(np.arange(len(V)), F[g['mat'][:] != [str(x) for x in g['mats']].index('dark')]), 'all': ~sel('String', 'Quiver', 'Arrows', 'Fletching')}
def tree(v, f): return BVHTree.FromPolygons(v.tolist(), f.tolist())
def depth(pts, t, lim=.05):
    m = 0
    for q in pts:
        h, n, i, d = t.find_nearest(Vector(q), lim)
        if h is not None and (Vector(q) - h).dot(n) < 0 and d > m:
            # behind the nearest face: inside only if a ray outwards leaves through a back face
            k = t.ray_cast(Vector(q) + n * 1e-5, n, .4)
            if k[0] is not None and k[1].dot(n) > 0: m = d
    return m * 1000
def dense(v, f): e = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, ::2]]), 1), axis=0); return np.concatenate([v, *(v[e[:, 0]] * (1 - u) + v[e[:, 1]] * u for u in (.33, .67))])
_s = np.nonzero(sel('Tunic'))[0]; MT = []
for s_, k_ in (('L', 1), ('R', -1)):                       # mail under the short sleeve: how far it stands out of the cloth
    a_, b_ = B[NM.index(f'B_{s_}_UpperArm')], B[NM.index(f'B_{s_}_Forearm')]; x_ = (b_ - a_) / np.linalg.norm(b_ - a_); q_ = np.nonzero(sel('Mail.' + s_) & ((V - a_) @ x_ < .125) & ((V - a_) @ x_ > .04))[0]; f_ = fs(G['sleeves'] & (V[:, 0] * k_ > 0)); f_ = f_[(g['n'][f_].mean(1) * (V[f_].mean(1) - a_ - np.outer((V[f_].mean(1) - a_) @ x_, x_))).sum(1) > 0]; MT.append((q_, f_, NM.index(f'B_{s_}_UpperArm'), NM.index(f'B_{s_}_Forearm')))
def rest_pairs():                                         # each mail point with the sleeve face that lies over it at rest
    o = []
    for q, f, i, j in MT:
        tr = tree(V, f); hit = [tr.find_nearest(Vector(V[x])) for x in q]; o += [(x, f[h[2]], ) for x, h in zip(q, hit) if h[3] < .03]
    return np.array([x for x, _ in o]), np.array([F[k] if np.ndim(k) == 0 else k for _, k in o])
def out_of_sleeve(v):                                      # how far a mail point stands outside the sleeve face that covers it
    x, tri = REST; a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; n = np.cross(b - a, c - a); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    return ((v[x] - a) * n).sum(1) * SIGN * 1000
REST = rest_pairs(); x_, t_ = REST; n_ = np.cross(V[t_[:, 1]] - V[t_[:, 0]], V[t_[:, 2]] - V[t_[:, 0]]); SIGN = np.where((g['n'][t_].mean(1) * n_).sum(1) > 0, 1., -1.); OUT0 = np.maximum(out_of_sleeve(V), 0)
TREES = ('body', 'head', 'mailB', 'mailD', 'plateB', 'plateD', 'quiver', 'cuff', 'thigh', 'boot', 'sleeves')
PAIR = [('draw', 'body'), ('draw', 'head'), ('draw', 'mailB'), ('draw', 'quiver'), ('draw', 'plateD'), ('draw', 'plateB'), ('cuff', 'body'), ('cuff', 'head'), ('cuff', 'plateD'), ('cuff', 'mailB'), ('mailD', 'head'), ('mailD', 'quiver'), ('mailB', 'body'), ('mailB', 'head'), ('mailB', 'cuff'), ('bowhand', 'body'), ('bowhand', 'mailD'), ('bowhand', 'cuff'), ('plateB', 'head'), ('plateD', 'head'), ('plateD', 'quiver'), ('sleeve', 'head'), ('quiver', 'head'), ('skirt', 'thigh'), ('skirt', 'boot'), ('mailtop', 'sleeves')]
for cl in clips:
    R, p, s_ = c[cl + '|R'], c[cl + '|p'], c[cl + '|s']; res = {}
    def rec(k, d, f):
        if d > .5: res.setdefault(k, []).append((f, round(d, 1)))
    lowest = (9, 0); high = (-9, 0)
    for f in range(len(R)):
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; T = {k: tree(v, fs(G[k])) for k in TREES}
        for x, y in PAIR:                                  # a depth counts only where the two skins really cross
            if x == 'mailtop': rec('MAIL OUT OF SLEEVE', float((out_of_sleeve(v) - OUT0).max()), f); continue
            fx = fs(G[x]); h = tree(v, fx).overlap(T[y])
            if h: q = np.unique(fx[[i[0] for i in h]]); ny = {str(vp[fs(G[y])[i[1]][0]]) for i in h}; rec(f'{x} in {y} ' + '/'.join(sorted(ny)), max(.6, depth(v[np.unique(np.concatenate([q, np.nonzero(G[x])[0]]))], T[y], .03)), f)
        i = NM.index('Bow'); b = bow['v'] @ R[f, i].T + p[f, i]; bd = dense(b, bow['f']); st = v[sel('String')].reshape(3, 3, 3).mean(1); sp = np.concatenate([st[0] + (st[1] - st[0]) * u for u in np.linspace(0, 1, 40)[:, None]] + [st[1] + (st[2] - st[1]) * u for u in np.linspace(0, 1, 40)[:, None]]).reshape(-1, 3)
        for y in TREES: rec(f'bow in {y}', depth(bd, T[y]), f); rec(f'string in {y}', depth(sp, T[y]), f)
        tb = tree(b, bow['f']); rec('draw hand in bow', depth(v[G['draw']], tb), f); rec('BOW HAND in bow', depth(v[G['bowhand']], tb), f); rec('bow in BOW HAND', depth(bd, tree(v, fs(sel('Hand.R')))), f); rec('cuff in bow', depth(v[G['cuff']], tb), f)
        if s_[f] > 0:
            i = NM.index('Arrow'); q = arr['v'] * s_[f] @ R[f, i].T + p[f, i]; e = np.linspace(-.38, .41, 80)[:, None] * [0, 0, 1] * s_[f] @ R[f, i].T + p[f, i]; q = np.concatenate([q, e])
            for y in TREES[:6]: rec(f'arrow in {y}', depth(q, T[y]), f)
            rec('arrow in bow hand', depth(e, tree(v, fs(sel('Hand.R')))), f); rec('arrow in bow', depth(e, tb), f)
        z = min(v[G['all'], 2].min(), b[:, 2].min()); lowest = min(lowest, (z, f)); high = max(high, (min(v[G['all'], 2].min(), 9), f))
    # true crossings of triangles, four steps per frame: arrow (every size) and bow against everything but the hand that holds them; the arrow against the bow
    ib, ia = NM.index('Bow'), NM.index('Arrow'); ho = {'arrow': ~hD & ~hB & ~sel('String', 'Quiver', 'Arrows', 'Fletching'), 'bow': ~hB & ~sel('String')}
    def at(f): A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); return np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t, bow['v'] @ R[f, ib].T + p[f, ib], arr['v'] * s_[f] @ R[f, ia].T + p[f, ia]
    prev = at(0)
    for f in range(len(R) - 1):
        nxt = at(f + 1)
        for u in ((0, .25, .5, .75) if s_[f + 1] > 0 or s_[f] <= 0 else (0,)):
            v, b, r = (x * (1 - u) + y * u for x, y in zip(prev, nxt))
            for n, q, qf in (('arrow', r, arr['f']), ('bow', b, bow['f'])):
                if n == 'arrow' and s_[f] <= 0: continue
                ff = fs(ho[n]); h = tree(v, ff).overlap(tree(q, qf))
                for x in {vp[ff[i[0]][0]] for i in h}: rec(f'CROSS {n} {x}', sum(vp[ff[i[0]][0]] == x for i in h), f + u)
            if s_[f] > 0: h = tree(b, bow['f']).overlap(tree(r, arr['f'])); rec('CROSS arrow bow', len(h), f + u)
        prev = nxt
    print(f'{cl}: floor lowest {lowest[0] * 1000:.0f} mm (frame {lowest[1]}), highest sole {high[0] * 1000:.0f}')
    for k, l in sorted(res.items(), key=lambda x: -max(d for _, d in x[1])): print(f'   {k}: max {max(d for _, d in l)} mm, frames ' + ', '.join(f'{f}:{d}' for f, d in l[:24]))
