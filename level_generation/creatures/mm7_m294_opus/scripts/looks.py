"""Head turning at the look limits of the binding, with the game's own maths (game/fx/ActorModelAim.h: neck and head each take half of the turn), on every clip in which the game turns the head.
looks.py [yaw up down] -> table in mm: how deep chin, hair and hands go into each other, beside the clip without a turn; pictures of the worst frames in work/tmp/looks_<clip>.png
looks.py pics clip frame yaw pitch ... draws one pose."""
import sys
A_ = sys.argv[1:]; sys.argv[1:] = []
from anim import *
from anim import _arm
from scipy.spatial.transform import Rotation as Ro
YAW, UP, DOWN = (float(x) for x in (A_ + ['50', '25', '25'][len(A_):])[:3]) if not A_ or A_[0] != 'pics' else (35, 25, 12); d = np.load(P / 'work/clips.npz'); NK, HD = ix['B_Neck'], ix['B_Head']; sub = lambda j: [k for k in range(len(NM)) if (lambda q: any(q == j or a == j for a in anc(k)))(k)]
def anc(k):
    o = [k]
    while r.par[o[-1]] >= 0: o.append(r.par[o[-1]])
    return o
KN, KH = [k for k in range(len(NM)) if NK in anc(k)], [k for k in range(len(NM)) if HD in anc(k)]
def turn(R, p, yaw, pitch):
    """R, p of a clip with the look laid over it; she faces -Y, yaw to her left positive, pitch up positive"""
    q = Ro.from_euler('z', yaw, degrees=True) * Ro.from_euler('x', -pitch, degrees=True); S = Ro.from_rotvec(q.as_rotvec() / 2).as_matrix(); R, p = R.copy(), p.copy()
    for J, K in ((NK, KN), (HD, KH)):
        o = p[:, J].copy()
        for k in K: R[:, k] = S @ R[:, k]; p[:, k] = o + (p[:, k] - o) @ S.T
    return R, p
part = lambda *b: F[np.isin(BASE[F[:, 0]], b)]; vert = lambda *b: np.flatnonzero(np.isin(BASE, b)); outer = lambda f, n: f      # the outside of the shoulder piece
HEADF, CLO, TUN, CAPE = part('Head'), part('Capelet'), F[PT[F[:, 0]] == 'Tunic'], part('Cape'); ci = vert('Capelet')[0]; CLO = CLO[(CLO.max(1) < ci + 160)]; ARM = F[(BASE[F[:, 0]] == 'Hand') | ((BASE[F[:, 0]] == 'Tunic') & (_arm[F].mean(1) > .5))]; TRUNK = TUN[_arm[TUN].mean(1) < .5]; HV_, HR_, LK = np.flatnonzero((BASE == 'Head') & ((r.V[:, 2] > 1.500) | (r.V[:, 1] < -.095))), vert('Hair', 'Locks'), vert('Locks'); st = np.load(P / 'work/strand_ids.npy'); FRONT = LK[st[0]:st[1]]; SIDE = np.setdiff1d(HR_, FRONT); HANDV = vert('Hand', 'Nails'); HAIRF = part('Hair', 'Locks')
def dep(X, i_, f, lim=.03):
    dd, i, q, _, n = Tree(X, f).near(X[i_], lim); so = ((X[i_] - q) * n).sum(1); return np.where((i < 0) | (so > 0), 0, dd)
def closed(X, i_, f): t = Tree(X, f); k = t.inside(X[i_]); g = t.near(X[i_], .2)[0]; return np.where(k, g, 0)
def measure(X): return dict(chin_collar=dep(X, HV_, TRUNK, .03).max(), chin_cape=dep(X, HV_, CLO).max(), front_capelet=dep(X, FRONT, CLO).max(), front_tunic=dep(X, FRONT, TRUNK).max(), side_capelet=dep(X, SIDE, CLO).max(), side_tunic=dep(X, SIDE, TRUNK).max(), hair_cape=dep(X, SIDE, CAPE, .012).max(), hands_head=dep(X, HANDV, HEADF).max(), hair_arms=closed(X, HR_, ARM).max(), hands_hair=dep(X, HANDV, HAIRF, .02).max())
def rows(clip, step):
    R, p = d[clip + '|R'], d[clip + '|p']; fs = list(range(0, len(R), step)); base = [measure(X) for X in r.skin(R[fs], p[fs])]; o = {}
    print(f'== {clip}', len(fs), 'frames; without turn', {k: round(1000 * float(max(b[k] for b in base)), 1) for k in base[0]})
    for n, y, q in (('left', YAW, 0), ('right', -YAW, 0), ('up', 0, UP), ('down', 0, -DOWN), ('left up', YAW, UP), ('left down', YAW, -DOWN), ('right up', -YAW, UP), ('right down', -YAW, -DOWN)):
        m = [measure(X) for X in r.skin(*turn(R[fs], p[fs], y, q))]; w = {}
        for k in m[0]: a = np.array([x[k] for x in m]); w[k] = (round(1000 * float(a.max()), 1), fs[int(a.argmax())])
        print(f'   {n:11s}', {k: v for k, v in w.items() if v[0] > 1000 * max(b[k] for b in base) + 1.5}); o[n] = w
    return o
if __name__ == '__main__' and not (A_ and A_[0] == 'pics'):
    print('limits', YAW, UP, DOWN)
    for c, s in (('Standing', 45), ('Walking', 4), ('Cast', 4), ('Fidget', 10), ('Hit', 4), ('Jog', 5)): rows(c, s)

def board(which, out, S=.62, H=380):
    """[(clip, frame)]: one row per frame: no turn, then the eight limits, seen from where she looks, 12 degrees from above"""
    import sys as _s; _s.argv[1:] = ['none']
    import boards as B; from PIL import Image, ImageDraw
    L = [('', 0, 0), ('left', YAW, 0), ('right', -YAW, 0), ('up', 0, UP), ('down', 0, -DOWN), ('left up', YAW, UP), ('left down', YAW, -DOWN), ('right up', -YAW, UP), ('right down', -YAW, -DOWN)]; rows_ = []
    for c, f in which:
        cells = []
        for n, y, q in L:
            R, p = turn(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1], y, q); X = r.skin(R, p)[0]; at = p[0, HD]; w = R[0, HD] @ r.BR[HD].T @ [0, -1., 0]; az = np.degrees(np.arctan2(w[0], -w[1])); im = Image.fromarray(B.u8(B.view(X, F, B.col, az, 8, tuple(at + [0, 0, -.07]), S, H, wh=1., cull=True, paint=B.PAINT, rest=r.V, light=B.LIGHT))); ImageDraw.Draw(im).text((6, 5), f'{c} {f} {n}', fill=(255, 235, 140)); cells.append(np.asarray(im))
        rows_.append(np.concatenate(cells, 1))
    Image.fromarray(np.concatenate(rows_)).save(P / out)
if __name__ == '__main__' and A_ and A_[0] == 'pics': board([(x.split(':')[0], int(x.split(':')[1])) for x in A_[2:]], A_[1])
