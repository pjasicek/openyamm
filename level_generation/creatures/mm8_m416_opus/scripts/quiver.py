"""Step 1f: the quiver at her right hip: slim leather tube with a rim, eight bolts with white vanes, two straps that hang from loops on the belt in front of and behind the hip. Writes work/quiver.npz (model space; pivot = PIV on the belt)."""
import garments as G
from limb import *
LE, WOOD, WHITE, DK = (.32, .19, .11), (.45, .30, .17), (.90, .90, .88), (.22, .13, .08); PI = math.pi; from warp import warp; PIV = warp([[-.175, -.01, 1.09]])[0]
def build(seg=10):
    m = Mesh(); L = Mesh.load(P / 'work/low.npz'); T = Tree(L.p['Trousers'][0], L.p['Trousers'][1]); top, bot = np.array([0, -.030, .905]), np.array([0, -.052, .615])
    lim = lambda p: -(T.ray(np.array([[-.6, p[1] + d, p[2]] for d in (-.03, 0, .03)]), [1, 0, 0])[0].min() - .6)       # how far out the hip and thigh reach
    top[0] = -max(lim(top), lim(top + [0, 0, .04]), lim(top - [0, 0, .06])) - .044; bot[0] = min(-max(lim(bot), lim(bot + [0, 0, .08])) - .040, top[0]); ax = un(top - bot); ey = un(np.array([0, -1., 0]) - ax * -ax[1]); ex = np.cross(ey, ax); L_ = np.linalg.norm(top - bot); a = np.linspace(0, 2 * PI, seg, endpoint=False)
    pt = lambda t, r, a=a, o=0.: bot + ax * (t * L_) + (np.cos(a)[:, None] * ex * .86 + np.sin(a)[:, None] * ey) * (r + o)
    rows = [pt(.93, .029), pt(1., .0345), pt(1.006, .0385), pt(.95, .0395), pt(.935, .0365), pt(.55, .0345), pt(.12, .0320), pt(.03, .0300), pt(-.015, .020)]; v, f = grid(np.array(rows), cap0=True, cap1=True); m.add('Tube', v, outward(v, f), LE)
    v, f = grid(np.array([pt(.60, .0345), pt(.60, .0378), pt(.545, .0378), pt(.545, .0345)])); m.add('Band', v, outward(v, f), DK)
    rg = np.random.default_rng(5); k = 8
    for i in range(k):
        b = i * 2.399; r = .0225 * math.sqrt((i + .4) / k); c = bot + ax * (.90 * L_) + ex * r * math.cos(b) * .86 + ey * r * math.sin(b); d = un(ax + ex * rg.normal(0, .05) + ey * rg.normal(0, .05)); l = .110 + rg.uniform(-.014, .014); x = un(np.cross(d, ey)); y = np.cross(d, x); an = np.arange(3) * 2 * PI / 3 + rg.uniform(0, 2); q = np.cos(an)[:, None] * x + np.sin(an)[:, None] * y
        v, f = grid(np.array([c + q * .0028, c + d * l + q * .0028]), cap1=True); m.add('Shaft%d' % i, v, outward(v, f), WOOD)
        for j, u in enumerate(q):
            s = np.cross(d, u) * .0002; e0, e1 = c + d * (l - .058), c + d * (l - .006); v = np.array([e0, e0 + u * .010 + d * .014, e1 + u * .011 + d * .002, e1]); m.add(f'Vane{i}{j}', np.vstack([v + s, v - s]), [[3, 2, 1, 0], [4, 5, 6, 7]], WHITE)
    rim = lambda sgn: pt(.965, .0405, np.array([sgn * PI / 2]))[0]
    for n, az, sg in (('Front', -.95, 1), ('Back', -2.25, -1)):
        z = np.array([1.102, 1.088, 1.062]); u = [warp(G.TR.pt(np.array([az]), np.array([q]), np.array([o])))[0] for q, o in zip(z, (.0165, .0205, .0215))]; e = rim(sg); lo = pt(.90, .0400, np.array([sg * PI / 2]))[0]; mid = [u[-1] * (1 - w) + e * w for w in (.33, .67)]
        for i_, w_ in enumerate(mid):                            # over the hip, not through it
            D = Tree(L.p['Sash'][0], L.p['Sash'][1]).signed(w_[None])[0]; D2 = T.signed(w_[None])[0]; push = max(.006 - D, 0) + max(.007 - D2, 0); o_ = un(w_ * [1, 1, 0]); mid[i_] = w_ + o_ * push
        c = np.array([*u, *mid, e, lo]); c0 = c; t = un(np.gradient(c, axis=0)); o = np.array([un(q * [1, 1, 0]) for q in c]); o[-2:] = un(ey * sg + o[-1] * .9); o[-3] = un(o[-3] * 1.6 + ey * sg); o = un(o - t * (o * t).sum(1)[:, None]); s = np.cross(t, o) * .0085; h = o * .0034; rows = np.stack([c - s, c - s + h, c + s + h, c + s], 1); v, f = grid(rows, cap0=True, cap1=True); m.add('Strap' + n, v, outward(v, f), DK)
        q = warp(G.TR.pt(np.array([az]), np.array([1.087]), np.array([.0150])))[0]; o = un(q * [1, 1, 0]); w = np.cross([0, 0, 1.], o); rows = [np.array([q + w * a_ * .0135 * g + np.array([0, 0, b_ * .0215 * g]) + o * h_ for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for h_, g in ((-.0065, 1.), (.0090, .94))]; v, f = grid(np.array(rows), cap1=True); m.add('Loop' + n, v, outward(v, f), LE)
    return m
if __name__ == '__main__': m = build(); m.save(P / 'work/quiver.npz'); print('QUIVER', sum(len(tri(f if not isinstance(f, np.ndarray) else f)) for v, f, c in m.p.values()), {n: v.min(0).round(3).tolist() + v.max(0).round(3).tolist() for n, (v, f, c) in m.p.items() if n[:4] in ('Tube', 'Stra')})
