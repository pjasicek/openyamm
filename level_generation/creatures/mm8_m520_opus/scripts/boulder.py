"""The rock: a rough block with broken faces, ledges and cracks -> work/boulder_hi.npz, work/boulder.npz (game mesh). Its axes: x across (his left), y back, z up when he carries it before the belly; origin in the middle. Two sides (x = -+GX) are left rather flat for his palms."""
import subprocess, sys
from limb import *
TU = [float(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else (8, 311, 1.24)      # broken faces of a block, seed, largest radius
HX, HY, HZ, GX = .285, .222, .190, .262; rng = np.random.default_rng(1520)
def ico(n):
    p = (1 + 5 ** .5) / 2; v = np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float); f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]); v = un(v)
    for _ in range(n):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(3, -1) + len(v); v = np.vstack([v, un(v[u].mean(1))]); f = np.vstack([np.c_[f[:, 0], inv[0], inv[2]], np.c_[f[:, 1], inv[1], inv[0]], np.c_[f[:, 2], inv[2], inv[1]], np.c_[inv[0], inv[1], inv[2]]])
    return v, f
def noise(p, k, sd):
    """smooth value noise"""
    r = np.random.default_rng(sd); g = r.random((24, 24, 24)); q = p * k + 7.3; from scipy.ndimage import map_coordinates as mc; return mc(g, (q % 23).T, order=3, mode='wrap') * 2 - 1
d, f = ico(7); S = np.array([HX, HY, HZ]); wob = un(d + .012 * np.stack([noise(d, 2.2, s) for s in (1, 2, 3)], 1))
# three blocks with flat broken faces grown into one another: large faces with sharp edges, and steps and notches where the blocks meet. All are seen from one middle, so nothing folds over
PALMS = np.array([[1, .04, -.13], [-1, .05, -.12]])
def block(m, sd, lo, hi, K):
    """radius of one block: m planes in even directions, each at its own distance"""
    rg = np.random.default_rng(sd); c = un(rg.normal(size=(400, 3))); p = [c[0]]
    for _ in range(m - 1): p.append(c[np.argmax(np.min(1 - c @ np.array(p).T, axis=1) * rg.uniform(.75, 1, 400))])
    N = np.vstack([np.array(p), un(PALMS)]); H = np.r_[rg.uniform(lo, hi, m), GX / HX, GX / HX]; D = wob @ N.T; r = np.where(D > .05, H[None] / np.maximum(D, 1e-3), 9.); return -np.log(np.exp(-K * r).sum(1)) / K
R3 = np.stack([block(int(TU[0]), int(TU[1]), .62, .96, 220.), block(int(TU[0]) - 1, int(TU[1]) + 1, .56, .98, 220.), block(int(TU[0]), int(TU[1]) + 2, .54, .92, 220.)], 1); R3 = np.minimum(R3, TU[2]); r = np.log(np.exp(90. * R3).sum(1)) / 90.
for N_ in un(PALMS): D_p = wob @ N_; rp = np.where(D_p > .3, GX / HX / np.maximum(D_p, .3), 9.); q_ = d * S * np.minimum(rp, 2)[:, None]; w_ = ss(.165, .105, np.maximum(np.hypot((q_[:, 1] - .005) * .85, q_[:, 2] + .035), .92 * np.abs(.8 * q_[:, 2] + .6 * q_[:, 1])) + .022 * noise(d, 3.5, 55)) * (D_p > .3); r = r * (1 - w_) + rp * w_      # flat where a palm lies
E_ = edges(f); v = d * S * r[:, None]; v = smooth(v, E_, 4, .5); vw = smooth(v, E_, 160, .5); wo = ss(.15, .6, noise(d, 1.9, 91)); v = v + (vw - v) * (wo * .45)[:, None]      # some corners are worn round
# it breaks in layers that run a little slanted, some of them stepped back
L_ = un(np.array([.25, .35, 1.])); la = v @ L_ * 13 + .22 * noise(v, 9, 5); k_ = np.floor(la); fr = la - k_; st = np.random.default_rng(3).uniform(-1, 1, 64)[k_.astype(int) % 64]
n = vnorm(v, f); side = ss(.70, .90, np.abs(n[:, 0])) * ss(.75, .95, np.abs(v[:, 0]) / GX)
h = .0060 * st * ss(0, .12, fr) * ss(1, .88, fr) * ss(-.5, .2, noise(v, 5, 6)) - .0012 * np.exp(-(np.minimum(fr, 1 - fr) / .05) ** 2) * ss(-.1, .4, noise(v, 6, 31))
r2 = np.random.default_rng(8)
for q in range(3): a_ = un(r2.normal(size=3) * [1, 1, .6]); c_ = r2.uniform(-.13, .13); x_ = v @ a_ - c_ + .010 * noise(v, 12, 40 + q) + .004 * noise(v, 40, 60 + q); h -= r2.uniform(.030, .042) * np.exp(-(np.abs(x_) / r2.uniform(.008, .013)) ** 1.3) * ss(-.15, .30, noise(v, 4.2, 80 + q)) + .003 * ss(-.02, 0, x_) * ss(-.1, .4, noise(v, 4.2, 80 + q))
h += .0018 * noise(v, 26, 21) + .0016 * noise(v, 60, 22) * (1 + noise(v, 8, 24)) + .0009 * noise(v, 120, 23); h *= 1 - .6 * side; v = v + n * h[:, None]; print('ROCK size', np.ptp(v, axis=0).round(3), 'points', len(v)); COL = (.42, .38, .42); m = Mesh(); m.add('Boulder', v, f, COL); m.save(P / 'work/boulder_hi.npz')
vs = smooth(v, edges(f), 3, .5); t = P / 'work/tmp/rock.npz'; np.savez(t, **{'B|v': vs, 'B|f': f.astype('i4'), 'B|q': 1 + .2 * (v[:, 2] - v[:, 2].min()), 'B|n': np.array([600., 1.])}); subprocess.run([str(P.parent / 'claude_shared/meshlab_venv/bin/python'), str(P / 'scripts/reduce.py'), str(t)], check=True); q = np.load(t); q = dict(q)
def folds(v, f):
    """faces that are seen from behind from any side"""
    from rast import view as see
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); bad = np.zeros(len(f), bool)
    for a in range(0, 360, 20):
        for e in (-60, -30, 0, 30, 60): i = see(v, f, (1, 1, 1), a, e, v.mean(0), 1.0, 700, ss=1, buffers=True)[1]; a_, e_ = np.radians(a), np.radians(e); bad |= (np.bincount(i[i >= 0], minlength=len(f)) > 2) & (fn @ np.array([np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)]) < 0)
    return bad
for it in range(40):                                           # where the reducer folded the lip of a crack over, its points go back between their neighbours
    b_ = folds(q['B|rv'], q['B|rf'])
    if not b_.any(): break
    w_ = smooth(q['B|rv'], edges(q['B|rf']), 1, 1.); i_ = np.unique(q['B|rf'][b_]); q['B|rv'][i_] += .35 * (w_[i_] - q['B|rv'][i_])
print('folded faces left', int(b_.sum()), 'after', it, 'rounds'); m = Mesh(); m.add('Boulder', q['B|rv'], q['B|rf'], COL); m.save(P / 'work/boulder.npz')
def split(v, f, deg=24.):
    """hard edges: a corner is shared only by faces that meet at less than deg"""
    fn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); E = {}; [E.setdefault((min(a, b), max(a, b)), []).append(i) for i, t in enumerate(f) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; par = np.arange(3 * len(f))
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for (a, b), l in E.items():
        if len(l) == 2 and fn[l[0]] @ fn[l[1]] > math.cos(math.radians(deg)):
            for x in (a, b): i, j = (3 * k + int(np.flatnonzero(f[k] == x)[0]) for k in l); par[root(i)] = root(j)
    r_ = np.array([root(i) for i in range(3 * len(f))]); u, iv = np.unique(r_, return_inverse=True); return v[f.ravel()[u]], iv.reshape(-1, 3)
D_ = Mesh(); D_.add('Boulder', *split(q['B|rv'], q['B|rf']), COL); D_.save(P / 'work/boulder_draw.npz'); print('drawn points', len(D_.p['Boulder'][0])); m = D_
gx = Tree(q['B|rv'], q['B|rf']); print('palm sides, x at a few heights', [[round(float(s * (.6 - gx.ray([[s * .6, y, z]], (-s, 0, 0), 1.)[0][0])), 3) for z in (-.10, -.05, 0, .05)] for s in (1, -1) for y in (-.05, .05)])
from rast import view, sheet
sheet([view(x[0], tri(x[1]), COL, az=a, el=e, at=(0, 0, 0), size=.75, res=520) for x in (Mesh.load(P / 'work/boulder_hi.npz').p['Boulder'], m.p['Boulder']) for a, e in ((0, 10), (90, 10), (200, 25))], 3, P / 'work/film/boulder.png')
