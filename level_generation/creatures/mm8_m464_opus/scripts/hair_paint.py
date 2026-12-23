"""Own paint for the hair after STOP B: long strands that follow the hair from the crown to the tips. Smooth noise is averaged along the flow lines of hair.py (so it can only run in lines): a wide one
gives the locks, a narrow one the strands, both at least three texels of the 1K map wide, so nothing turns into flecks. Also how far a point lies above the edge of the fringe along its own strand.
hair_paint.py -> work/repaint/hair_flow.npz (lock, tone, mid and fine strands as noise of spread 1, own mask, edge = mm to the tip, down). Only needed again when hair or fringe change."""
from hair import *
from scipy.ndimage import gaussian_filter as _g, map_coordinates as _m
R = np.random.default_rng(11); n = 96; BOX = np.array([-.13, -.18, 1.42]), .28
def field(cell): a = R.normal(size=(n, n, n)).astype('f4') if cell is None else _g(R.normal(size=(int(BOX[1] / cell * 2),) * 3).astype('f4'), .9, mode='wrap'); return a / a.std()
def at(a, p): return _m(a, ((p - BOX[0]) / BOX[1] * a.shape[0]).T, order=1, mode='wrap')
LOCK, TONE, FINE, MID = field(.0085), field(.011), field(.0021), field(.0040)
def tw(p): return .42 * noise(p, 9, 3) + .20 * noise(p, 22, 5)
def step(p, s): d, _ = flow(p, tw(p)); return on(p + d * s, 0.)
def main():
    z = np.load(P / 'work/repaint/paint_Head.npz'); g = np.load(P / 'work/final.npz'); PT = [str(x) for x in g['parts']]; m = z['own'] & (z['part'] == PT.index('Hair')); X = z['pos'][m].astype(float); v = g['v']; e = np.arange(3430, 3459); ea = azs(v[e]); o = np.argsort(ea); ea, ez = ea[o], v[e][o, 2]
    # the outline as drawn between the vertices
    q0 = on(X, 0.); ds = .0016; K = 26; S = {k: np.zeros(len(X)) for k in 'ltfm'}; W = 0.; edge = np.full(len(X), .05); L = 0
    for sgn in (1, -1):
        p = q0.copy()
        for k in range(0 if sgn > 0 else 1, K):
            w = .5 + .5 * math.cos(math.pi * k / K); W += w; S['l'] += w * at(LOCK, p); S['t'] += w * at(TONE, p); w2 = max(0, .5 + .5 * math.cos(math.pi * min(1, k / 17))); S['f'] += w2 * at(FINE, p); S['m'] += w2 * at(MID, p); p = step(p, ds * sgn)
            if sgn > 0:
                a = azs(p); low = (p[:, 2] < np.interp(a, ea, ez)) & (np.abs(a) < 52); edge = np.where(low & (edge > .049), (k + 1) * ds, edge)
        print('flow', sgn, flush=True)
    N1 = {k: (x - x.mean()) / x.std() for k, x in S.items()}; out = {}
    for k, x in dict(lock=N1['l'], tone=N1['t'], fine=N1['f'], mid=N1['m'], edge=edge, down=np.linalg.norm(q0 - W_, axis=1)).items(): a = np.zeros(m.shape, 'f4'); a[m] = x; out[k] = a
    np.savez_compressed(P / 'work/repaint/hair_flow.npz', mask=m, **out); print('HAIR', m.sum(), 'texels, near the fringe edge', (edge < .012).sum())
W_ = W.copy()
if __name__ == '__main__': main()
