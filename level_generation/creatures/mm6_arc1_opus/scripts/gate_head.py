"""Mesh gate on every frame of every clip: how deep (mm) hand, forearm, bow, string and arrow go into her and each other, hair and quiver against
head and arms, everything against the floor. gate.py [clip ...]. Depth: distance of a vertex behind the nearest front face; edges are sampled too."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig_split.npz'); c = np.load(P / 'work/clips.npz'); V, W, B, BR, F, part = g['v'], g['w'], g['pos'], g['R'], g['f'], g['part']; NM = [str(x) for x in g['names']]; PN = [str(x) for x in g['parts']]; bow, arr = np.load(P / 'work/bow.npz'), np.load(P / 'work/arrow.npz')
clips = a or sorted({k.split('|')[0] for k in c.files if k[0] != '_'} - {'Cast', 'Dead'}); vp = np.array(PN)[part]; fp = vp[F[:, 0]]; hand = lambda s: W[:, [i for i, n in enumerate(NM) if n.startswith(f'B_{s}_Finger') or n == f'B_{s}_Hand']].sum(1)
hL, hR = hand('L') > .5, hand('R') > .5; armv = {s: vp == f'Arm.{s}' for s in 'LR'}; sel = lambda *n: np.isin(vp, [x for x in PN if x.startswith(n)]); fs = lambda m: F[m[F].all(1)]
G = {'body': sel('Bodice', 'Trim', 'Skin', 'Trousers', 'Boot', 'Choker'), 'face': sel('Skin', 'Face') & (V[:, 2] > 1.48), 'hair': sel('Hair'), 'handR': armv['R'] & hR, 'foreR': armv['R'] & ~hR & (np.abs(V[:, 0]) > .33), 'handL': armv['L'] & hL, 'foreL': (armv['L'] & ~hL & (np.abs(V[:, 0]) > .33)) | sel('Bracer'), 'sleeveL': sel('Sleeve.L', 'Frill.L', 'Cap.L'), 'sleeveR': sel('Sleeve.R', 'Frill.R', 'Cap.R'), 'quiver': sel('Quiver'), 'skinbody': sel('Skin'), 'arrows': sel('Shaft', 'Nock', 'Vane'), 'all': ~sel('String')}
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
PAIR = [('arrows', 'hair'), ('hair', 'sleeveL'), ('hair', 'sleeveR'), ('hair', 'body'), ('hair', 'quiver'), ('handR', 'body'), ('handR', 'hair'), ('handR', 'face'), ('handR', 'sleeveL'), ('handR', 'foreL'), ('handR', 'sleeveR'), ('handR', 'quiver'), ('foreR', 'body'), ('foreR', 'hair'), ('foreR', 'face'), ('foreR', 'sleeveL'), ('foreR', 'quiver'), ('foreL', 'body'), ('foreL', 'hair'), ('handL', 'body'), ('handL', 'sleeveL'), ('quiver', 'hair'), ('sleeveR', 'hair'), ('sleeveR', 'face'), ('sleeveL', 'hair'), ('sleeveL', 'face'), ('sleeveR', 'quiver')]
for cl in clips:
    R, p, s_ = c[cl + '|R'], c[cl + '|p'], c[cl + '|s']; res = {}
    def rec(k, d, f):
        if d > .5: res.setdefault(k, []).append((f, round(d, 1)))
    lowest = (9, 0); high = (-9, 0)
    for f in range(len(R)):
        A = R[f] @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; T = {k: tree(v, fs(m)) for k, m in G.items() if k in ('body', 'hair', 'face', 'sleeveL', 'sleeveR', 'foreL', 'quiver')}
        for x, y in PAIR: rec(f'{x} in {y}', depth(v[G[x]], T[y]), f)
        i = NM.index('Bow'); b = bow['v'] @ R[f, i].T + p[f, i]; bd = dense(b, bow['f']); st = v[sel('String')].reshape(3, 3, 3).mean(1); sp = np.concatenate([st[0] + (st[1] - st[0]) * u for u in np.linspace(0, 1, 40)[:, None]] + [st[1] + (st[2] - st[1]) * u for u in np.linspace(0, 1, 40)[:, None]]).reshape(-1, 3)
        for y in ('body', 'hair', 'face', 'sleeveL', 'sleeveR', 'foreL', 'quiver'): rec(f'bow in {y}', depth(bd, T[y]), f); rec(f'string in {y}', depth(sp, T[y]), f)
        tb = tree(b, bow['f']); rec('handR in bow', depth(dense(v[G['handR']], F[:0]) if 0 else v[G['handR']], tb), f); rec('foreR in bow', depth(v[G['foreR']], tb), f)
        if s_[f] > 0:
            i = NM.index('Arrow'); q = arr['v'] * s_[f] @ R[f, i].T + p[f, i]; e = np.linspace(-.38, .41, 80)[:, None] * [0, 0, 1] * s_[f] @ R[f, i].T + p[f, i]; q = np.concatenate([q, e])
            for y in ('body', 'hair', 'face', 'sleeveL', 'sleeveR', 'foreL'): rec(f'arrow in {y}', depth(q, T[y]), f)
            rec('arrow in handL', depth(e, tree(v, fs(G['handL']))), f); rec('arrow in bow', depth(e, tb), f)
        z = min(v[G['all'], 2].min(), b[:, 2].min()); lowest = min(lowest, (z, f)); high = max(high, (min(v[G['all'], 2].min(), 9), f))
    # true crossings of triangles, four steps per frame: arrow (every size) and bow against everything but the hand that holds them; the arrow against the bow
    ib, ia = NM.index('Bow'), NM.index('Arrow'); ho = {'arrow': ~(hR & armv['R']) & ~(hL & armv['L']) & ~sel('String', 'Quiver', 'Shaft', 'Nock', 'Vane'), 'bow': ~(hL & armv['L']) & ~sel('String')}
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
