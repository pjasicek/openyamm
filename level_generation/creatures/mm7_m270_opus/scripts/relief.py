"""Point 6 of panel round 2: a finger that sinks into the wood is eased out by its own joints only (hand, palm and staff stay). wood(q): how deep points in the staff's frame lie in the real, seven-sided shaft.
ease(b, side, finger, clear): per frame the smallest extra bend of the finger's three joints (and its fan) that leaves it at most `clear` in the wood, calm in time."""
import numpy as np
from scipy.optimize import minimize
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mx
from pose import *
RY, RR = np.array([-.985, -.645, -.295, 0., .217]), np.array([.019, .020, .0195, .0203, .019]); FA = np.radians(np.arange(7) * 360 / 7 + 180 / 7); _q = np.load(P / 'work/frozen/geo_Staff.npz'); _w = _q['v'][np.unique(_q['f'][_q['part'] == [str(x) for x in _q['parts']].index('Staff.wood')])] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T; _k = np.abs(_w[:, 1]) < .001; _c = np.sort(np.arctan2(_w[_k][:, 2], _w[_k][:, 0])); FA = _c + math.pi / 7; FN = np.stack([np.cos(FA), 0 * FA, np.sin(FA)], -1)          # the staff's own frame: y up the shaft
def wood(q): r = np.interp(q[..., 1], RY, RR) * math.cos(math.pi / 7); d = (r[..., None] - q @ FN.T).min(-1); return np.where((q[..., 1] > RY[0]) & (q[..., 1] < RY[-1]), d, -1.)
_B = np.array([(i / 6, j / 6, 1 - (i + j) / 6) for i in range(7) for j in range(7 - i)])          # points, edges and inside of every triangle: corners alone hid 1 to 2 mm (panel round 3)
def digit(S, f):
    t = F[np.isin(part[F[:, 0]], [i for i, n in enumerate(PARTS) if n.startswith(f'Hand.f{f + 1}') and n.endswith('.' + S)])]; return np.einsum('ka,tav->tkv', _B, V[t]).reshape(-1, 3), np.einsum('ka,taj->tkj', _B, W[t]).reshape(-1, NJ)
class Wall:
    """belt and buckle, stiff on the pelvis: how far points stand off them (mm, negative inside)"""
    def __init__(s):
        from scipy.spatial import cKDTree; t = V[F[np.isin(part[F[:, 0]], [i for i, n in enumerate(PARTS) if n in ('Belt', 'Knot.disc')])]]; b = np.array([(i / 10, j / 10, 1 - (i + j) / 10) for i in range(11) for j in range(11 - i)]); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; s.q = np.einsum('kb,tbi->tki', b, t).reshape(-1, 3); s.n = np.repeat(n, len(b), 0); s.K = cKDTree(s.q)          # belt as dense points with normals: fast, right to .3 mm
    def off(s, Y, R, p): j = ix['B_Pelvis']; q = np.einsum('nvb,nbc->nvc', Y[:, ::2] - p[:, None, j], R[:, j]) @ BR[j].T + Bp[j]; d, i = s.K.query(q); return ((d * np.where(((q - s.q[i]) * s.n[i]).sum(2) < 0, -1, 1)).min(1)) * 1000
NEED = 2.5
def deep(b, S, f, x=None, wall=None, clear=.6):
    """mm in the wood per frame, with extra turns x (frames, 4: bend of the three joints and fan of the first, degrees)"""
    X, w = digit(S, f); js = [ix[f'B_{S}_Finger{f}{"" if i == 0 else i}'] for i in range(3)]; p = b.pos(); R = b.R.copy(); k = 1 if S == 'L' else -1
    if x is not None:
        q = [ax(2, np.radians(x[:, 3]) * k) @ ax(1, np.radians(x[:, 0])), ax(1, np.radians(x[:, 1])), ax(1, np.radians(x[:, 2]))]; l = [np.einsum('nba,nbc->nac', R[:, par[j]], R[:, j]) for j in js]
        for i, j in enumerate(js): R[:, j] = R[:, par[j]] @ l[i] @ q[i]; p[:, j] = p[:, par[j]] + np.einsum('nab,b->na', R[:, par[j]], loc[j])
    use = np.nonzero(w.max(0))[0]; A = R[:, use] @ BR[use].transpose(0, 2, 1); T = p[:, use] - np.einsum('njab,jb->nja', A, Bp[use]); Y = np.einsum('vj,njab,vb->nva', w[:, use], A, X, optimize=True) + np.einsum('vj,nja->nva', w[:, use], T); st = ix['Staff']; d = wood(np.einsum('nvb,nba->nva', Y - p[:, None, st], R[:, st])).max(1) * 1000; return (d if wall is None else np.maximum(d, clear * .5 + NEED - wall.off(Y, R, p))), R
def ease(b, S, f, clear=.6, on=None, wall=None):
    """on: frames in which the finger may move (weight 0..1 per frame)"""
    n = b.n; d0, _ = deep(b, S, f, wall=wall, clear=clear); on = np.ones(n) if on is None else on; x = np.zeros((n, 4)); todo = [i for i in range(n) if d0[i] > clear and on[i] > 0]
    class One:
        pass
    for i in todo:
        o = One(); o.n = 1; o.R = b.R[i:i + 1]; o.root = b.root[i:i + 1]; o.pos = lambda o=o: fk(o.R, o.root); start = x[i - 1] if i else x[i]; c = lambda a: 9 * max(deep(o, S, f, a[None], wall, clear)[0][0] - clear * .5, 0) ** 2 + .010 * (a[:3] ** 2).sum() + .022 * a[3] ** 2 + .004 * ((a - start) ** 2).sum(); r = min((minimize(c, s, method='Nelder-Mead', options=dict(maxiter=160 if wall else 500, xatol=.05, fatol=1e-3, initial_simplex=np.vstack([s, s + np.diag([-6., -6, -6, 4])]))) for s in (start, start + [-6, 0, 0, 0], start + [0, -6, 0, 4], start + [0, 0, -6, -4])), key=lambda r: r.fun); x[i] = r.x
    y = x.copy(); y = gf(np.vstack([x[:1]] * 4 + [x] + [x[-1:]] * 4), 1.1, axis=0)[4:-4]
    for k in np.linspace(1, 1.6, 7):          # calm in time, but no frame deeper again
        d, R = deep(b, S, f, y * k * 1., wall, clear)
        if d[on > 0].max() < clear + .6: break
    b.R = R; js = [ix[f'B_{S}_Finger{f}{"" if i == 0 else i}'] for i in range(3)]; print(f'   finger {S}{f}: in the wood mm {d0.max():.1f} (f{d0.argmax()}) -> {d.max():.1f} (f{d.argmax()}); extra turns most {np.abs(y * k).max(0).round(0).tolist()}, a frame {np.abs(np.diff(y * k, axis=0)).max():.0f} degrees', flush=True); return y * k
if __name__ == '__main__':
    import sys
    c = np.load(sys.argv[1] if len(sys.argv) > 1 else OUT_) if len(sys.argv) > 1 else np.load(P / 'work/clips.npz'); bad = 0
    for cl in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death'):
        class C: pass
        b = C(); b.R, b.p = c[cl + '|R'], c[cl + '|p']; b.n = len(b.R); b.pos = lambda b=b: b.p.copy(); m = 14 if cl == 'Death' else b.n
        for S in 'LR':
            o = []
            for f in range(5): d = deep(b, S, f)[0][:m]; o.append(f'{("thumb", "index", "middle", "ring", "little")[f]} {max(d.max(), 0):.1f} (f{d.argmax()})'); bad += d.max() > 2.5
            print(f'{cl:9s}{S}', ', '.join(o))
    print('FINGERS', 'PASSED' if not bad else f'FAILED {bad}')
