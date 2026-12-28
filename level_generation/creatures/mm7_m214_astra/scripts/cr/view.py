"""Grey pictures of work/rig.npz in the bind or in any frame of a clip file. view.py out.png set [clip frame] [clipfile]; colours by material, iris, brows and lips drawn in."""
import sys, json
from skin import *
from headpic import eyes
TONE = dict(Skin=(.47, .435, .41), Eye=(.62, .61, .60), Hair=(.60, .60, .61), Vest=(.27, .33, .27), Trousers=(.25, .30, .27), Edge=(.72, .71, .69), Cord=(.24, .17, .12), Pocket=(.27, .33, .28), Flap=(.23, .28, .24), Pouch=(.26, .19, .14), Tab=(.22, .15, .11), Pin=(.55, .55, .56), Tooth=(.72, .70, .64), Guard=(.33, .24, .16), Shaft=(.38, .28, .19), Fletch=(.50, .49, .50), Feather=(.45, .45, .47), String=(.6, .58, .5), bow_wood=(.33, .23, .15), bow_horn=(.55, .5, .42), bow_riser=(.24, .17, .12), bow_bronze=(.5, .42, .28), bow_wrap=(.22, .15, .1))
def split(v, f, n, tag, times=3, sub=None):
    """triangles cut in four, points and normals straight between the corners: same surface, finer colours"""
    for _ in range(times):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel(); m = len(f); sub is not None and sub.append(u); a, b, c = (i[k * m:(k + 1) * m] + len(v[0]) for k in range(3)); v = [np.vstack([x, x[u].mean(1)]) for x in v]; n = np.vstack([n, n[u].mean(1)]); f = np.vstack([np.c_[f[:, 0], a, c], np.c_[a, f[:, 1], b], np.c_[c, b, f[:, 2]], np.c_[a, b, c]]); tag = np.tile(tag, 4)
    return v, f, n, tag
class Model:
    def __init__(s, rig=P / 'work/rig.npz', face=True):
        g = dict(np.load(rig, allow_pickle=True)); s.g = g; s.v, s.f, s.n, s.w = g['v'], g['f'], g['n'], g['w']; s.m = np.array([str(x) for x in g['mats']])[g['mat']]; s.p = np.array([str(x) for x in g['parts']])[g['part']]; c = np.array([TONE.get(m, (.45, .43, .41)) for m in s.m]); s.eye = g.get('eye')
        s.sub, s.used = [], None
        if face and s.eye is not None:                     # finer faces on the front of the head only
            hd = (s.p[s.f[:, 0]] == 'Head') & np.isin(s.m, ['Skin', 'Eye']) & (s.v[s.f].mean(1)[:, 1] < -.045); used = np.unique(s.f[hd]); mp = np.full(len(s.v), -1); mp[used] = np.arange(len(used)); (hv, hw), hf, hn, ht = split([s.v[used], s.w[used]], mp[s.f[hd]], s.n[used], (s.m[hd] == 'Eye').astype(int), 4, s.sub); s.used = used
            q = hv[hf].mean(1); E = s.eye * np.where(q[:, :1] > 0, 1, [-1, 1, 1]); d = unit(q - E); sg = np.where(q[:, 0] > 0, 1, -1); aim = unit(np.c_[-.03 * sg, -np.ones(len(q)), np.full(len(q), -.045)]); an = np.arccos(np.clip((d * aim).sum(1), -1, 1)) * float(s.g['eyer']); col = np.tile(TONE['Skin'], (len(q), 1)); ey = ht > 0; col[ey] = TONE['Eye']; col[ey & (an < .0062)] = (.06, .05, .045); col[ey & (an < .0053)] = (.22, .19, .14); col[ey & (an < .0026)] = (.02, .02, .02)
            a, z = np.abs(q[:, 0]), q[:, 2] - s.eye[2]; bx, bz, bw = [.0095, .020, .031, .042, .050], [.0125, .0165, .0190, .0185, .0140], [.0030, .0030, .0026, .0019, .0008]; w = ~ey & (a > .0085) & (a < .051) & (np.abs(z - np.interp(a, bx, bz)) < np.interp(a, bx, bw)); col[w] = (.13, .11, .10); lp = s.g['lip4']; pt = np.vstack([lp, lp * [-1, 1, 1]]); ce = pt.mean(0); A = lambda p: np.arctan2(p[:, 2] - ce[2], p[:, 0]); o = np.argsort(A(pt)); r = np.interp(A(q), A(pt)[o], np.hypot(pt[o, 0], pt[o, 2] - ce[2]), period=2 * np.pi); lip = ~ey & (np.hypot(q[:, 0], q[:, 2] - ce[2]) < r) & (np.abs(q[:, 2] - ce[2]) < .02); col[lip] = (.36, .27, .25)
            k = len(s.v); s.v, s.n, s.w = np.vstack([s.v, hv]), np.vstack([s.n, hn]), np.vstack([s.w, hw]); s.f = np.vstack([s.f[~hd], hf + k]); c = np.vstack([c[~hd], col]); s.m = np.r_[s.m[~hd], np.full(len(hf), 'Face')]; s.p = np.r_[s.p, np.full(len(hv), 'Head')]
        s.c = c; s.pos, s.R = g['pos'], g['R']; s.n = unit(s.n)
    def pose(s, R, p, scale=None):
        A = R @ s.R.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, s.pos); v = np.einsum('vj,jab,vb->va', s.w, A, s.v) + s.w @ t; n = np.einsum('vj,jab,vb->va', s.w, A, s.n)
        if s.used is not None:                             # the finer face follows the corners of the coarse one: no slits beside it in a bent pose
            a, b = v[s.used], n[s.used]
            for u in s.sub: a, b = np.vstack([a, a[u].mean(1)]), np.vstack([b, b[u].mean(1)])
            v[-len(a):], n[-len(a):] = a, b
        if scale is not None: k = s.g['names'].tolist().index('Arrow'); on = s.w[:, k] > .5; v[on] = p[k] + (v[on] - p[k]) * max(scale, 1e-4)
        return v, unit(n)
    def draw(s, v, n, az, el, at, size, res=700, ss_=2, hide=(), persp=0, only=None):
        k = ~np.isin(s.m, hide) & (~np.isin(s.p[s.f[:, 0]], ('Arrow.live',)) if 'Arrow.live' in hide else True)
        if only is not None: k &= only
        return fast.draw(v, s.f[k], s.c[k], az, el, at, size, res, ss_, N=n, persp=persp)
SETS = dict(head=[((0, 0), (-40, 0), (40, 0), (-90, 0)), ((90, 0), (180, 0), (0, 40), (0, -30))], body=[((0, 0), (-45, 0), (-90, 0), (-135, 0), (180, 0))], torso=[((0, 0), (-45, 0), (-90, 0), (180, 0))], foot=[((0, 12), (-60, 12), (90, 12), (180, 12))], leg=[((0, 0), (-45, 0), (-90, 0), (180, 0))])
AT = dict(head=((0, -.03, 1.615), .33, 1.), body=((0, 0, .87), 1.86, 0), torso=((0, 0, 1.24), .66, 0), foot=((.196, -.06, .07), .30, 0), leg=((0, 0, .60), .92, 0))
if __name__ == '__main__':
    M = Model(); at, size, ps = AT[sys.argv[2]]; v, n = M.v, M.n; hide = ('Arrow.live',); at = np.array(at)
    if len(sys.argv) > 3:
        c = np.load(sys.argv[5] if len(sys.argv) > 5 else P / 'work/cr/clips.npz'); k, fr = sys.argv[3], int(sys.argv[4]); v, n = M.pose(c[k + '|R'][fr], c[k + '|p'][fr], float(c[k + '|s'][fr])); at = at + (c[k + '|p'][fr][0] - M.pos[0]) * [1, 1, 0]
    fast.save([[M.draw(v, n, a, e, at, size, 640, 2, hide, ps) for a, e in r] for r in SETS[sys.argv[2]]], sys.argv[1])
