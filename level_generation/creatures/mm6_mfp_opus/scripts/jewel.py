"""Step 1g: jewellery. Bead chain round the hairline with small drops, bead chain along the parting to the back of the head, forehead pendant, long earrings, ring at her right nostril, pale bead rope on the
neckline, coins under the blouse, thin loose bangles and ankle rings. Every piece as a function of its number of sides, so that detail and game mesh agree. Writes work/jewel.npz."""
import hair as HR, blouse as BL
from base import *
GOLD, PALE, ORANGE, GREEN = (.83, .70, .36), (.90, .82, .66), (.80, .30, .10), (.25, .42, .22); TW = 2 * PI; CZ = HR.CZ
def onhead(a, py, off):
    """points on hair or skin at angle a and height py of the front master"""
    a, py = np.broadcast_arrays(np.asarray(a, float), np.asarray(py, float)); z = CZ(py); e = np.zeros(a.shape)
    for _ in range(14): p = HR.cap(a, e, 0.); sk = HR.HC + HR.dirs(a, e) * HR._look(HR.RS, a, e)[..., None]; r = np.maximum(np.linalg.norm(p - HR.HC, axis=-1), np.linalg.norm(sk - HR.HC, axis=-1)) + off; e = np.arcsin(np.clip((z - HR.HC[2]) / r, -.99, .99))
    return HR.HC + HR.dirs(a, e) * r[..., None]
CHAIN = np.array([(0, 236), (12, 233), (30, 222), (60, 200), (90, 180), (130, 168), (180, 166)], float)
def chain(n):
    a = np.linspace(0, TW, n, endpoint=False); ad = np.degrees(np.abs(wrap_(a))); from scipy.interpolate import PchipInterpolator; return onhead(a, PchipInterpolator(*CHAIN.T)(ad), .0016)
def parting(n):
    """from the pendant over the crown to the chain behind"""
    p0 = HR.angles(onhead(np.array([0.]), 236., 0.))[1][0]; p1 = HR.angles(onhead(np.array([PI]), 166., 0.))[1][0]; s = np.linspace(p0, PI - p1, n); a = np.where(s > PI / 2, PI, 0.); e = np.where(s > PI / 2, PI - s, s); p = HR.cap(a, e, 0.); sk = HR.HC + HR.dirs(a, e) * HR._look(HR.RS, a, e)[..., None]; r = np.maximum(np.linalg.norm(p - HR.HC, axis=-1), np.linalg.norm(sk - HR.HC, axis=-1)) + .0030; from scipy.ndimage import gaussian_filter1d
    return HR.HC + HR.dirs(a, e) * gaussian_filter1d(r, max(n / 60, .5), mode='nearest')[:, None]
def beads(c, r, S_, closed, per, waist=.45, up=(0, 0, 1)):
    """string of beads: `per` rows per bead; c runs over all rows"""
    n = len(c); t = (np.arange(n) % per) / per; rad = r * (waist + (1 - waist) * np.sin(PI * t) ** .6); return tube(c, rad, S_, up, closed=closed)
def disc(c, n, r, th, S_=20, dome=.0008, fine=True):
    """coin with a rim"""
    n = un(n); u = un(np.cross(n, [0, 0, 1.]) if abs(n[2]) < .95 else np.array([1., 0, 0])); w = np.cross(n, u); a = np.linspace(0, TW, S_, endpoint=False) + .3; q = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; rows = [c + q * r * k + n * h for k, h in (((.35, th / 2 + dome), (.72, th / 2 - .0002), (.82, th / 2 + .0004), (.95, th / 2 + .0004), (1, 0), (.9, -th / 2)) if fine else ((.86, th / 2 + .0004), (1, 0)))]; v, f = grid(np.array(rows), cap0=True, cap1=fine); v[-2 if fine else -1] += n * dome * .6; return v, (outward(v, f) if fine else (f if np.cross(v[f[-1][1]] - v[f[-1][0]], v[f[-1][2]] - v[f[-1][0]]) @ n > 0 else [x[::-1] for x in f]))
NCH = 36; DROPS = [i for i in range(NCH) if i % 2 == 0 and i and min(i, NCH - i) <= 12]      # places of the chain in the game mesh; a drop hangs from every second one
def drop(c, n, S_): return tube(np.array([c + [0, 0, -.003], c + n * .0005 + [0, 0, -.0065], c + n * .0010 + [0, 0, -.0110], c + n * .0008 + [0, 0, -.0145], c + n * .0004 + [0, 0, -.0165]]), np.array([.0008, .0032, .0043, .0030, .0005]), S_, (0, 1, 0))
COINZ = -.0150
def coins():
    """centre and outward direction of every coin the sash leaves free"""
    out = []; n = 26
    for i in range(n):
        a = TW * (i + .5) / n; d = np.array([math.sin(a), -math.cos(a), 0]); c0 = np.array([0, -.05, BL.under(np.array(a)) + .001]); t = BODY.ray([c0], [d], .4)[0][0]; p = c0 + d * t; x, y = p[:2]
        if (y < -.05 and -.012 < x < .062) or (y >= .0 and -.045 < x < .036): continue
        n_ = un(d * [1, 1, 0] + [0, 0, .10]); out.append((p + d * .0068 + [0, 0, COINZ], n_))
    return out
def necklace(n):
    """bead rope over the edge of the neckline"""
    h = n // 2; t = np.linspace(-1, 1, h, endpoint=False); x = t * BL.NW; zf = 1.262 + (1.322 - 1.262) * np.abs(t) ** 2.3; tb = -t; xb = tb * BL.NW; zb = 1.278 + (1.322 - 1.278) * np.abs(tb) ** 2.3; P0 = np.c_[x, np.full(h, -.6), zf]; q = [] ; bl = Tree(*BL.shell()[:2]) if not hasattr(necklace, 'T') else necklace.T; necklace.T = bl
    f = BODY.ray(np.c_[x, np.full(h, -.6), zf], [0, 1, 0])[0] - .6; b = .6 - BODY.ray(np.c_[xb, np.full(h, .6), zb], [0, -1, 0])[0]; p = np.vstack([np.c_[x, f, zf], np.c_[xb, b, zb]]); from scipy.ndimage import gaussian_filter1d; w = np.r_[np.abs(t), np.abs(tb)]; p = np.where(np.isfinite(p), p, np.nan)
    for k in range(3): g = np.isfinite(p[:, k]); p[:, k] = np.interp(np.arange(len(p)), np.flatnonzero(g), p[g, k], period=len(p))
    p = gaussian_filter1d(p, n * .012, axis=0, mode='wrap')
    for _ in range(3): d, _, q, _, m = BODY.near(p); p = q + m * .0050; p = gaussian_filter1d(p, n * .008, axis=0, mode='wrap')
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1))]; s = np.linspace(0, L[-1], n, endpoint=False); p2 = np.vstack([p, p[:1]]); return np.stack([np.interp(s, L, p2[:, k]) for k in range(3)], 1)
def hoop(c, ax, tilt, R, r, S_, s):
    """thin ring round a limb"""
    ax = un(ax); u = un(np.cross(ax, [0, 1., 0])); w = np.cross(ax, u); n = un(ax + u * math.tan(math.radians(tilt[0])) + w * math.tan(math.radians(tilt[1]))); u = un(np.cross(n, w)); w = np.cross(n, u); a = np.linspace(0, TW, S_, endpoint=False); p = c + R * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w); return p, n
def bangles(S_=48, s=10):
    out = []
    for k, sg in (('L', 1), ('R', -1)):
        A = ARM[k]
        for i, (x, tx, ty, dR) in enumerate(((-.010, 8, -5, .0046), (-.021, -9, 6, .0042), (-.032, 5, 9, .0038), (-.044, -7, -8, .0034), (-.056, 10, 4, .0032))):
            x = A.Lw + x * (1 + .08 * sg); c = A.at(np.array([x]))[0]; t = A.frame(np.array([x]))[0][0]; r = float(A.R(np.full(24, x), np.linspace(0, TW, 24, endpoint=False)).max()); p, n = hoop(c + [0, 0, 0], t, (tx * sg, ty), r + dR, 0, S_, s); out.append((f'Bangle{i}.{k}', p, n))
        an = J['foot.' + k]; kn = J['lowerleg01.' + k]; t = un(kn - an)
        for i, (z, tx, ty, dR) in enumerate(((.112, 5, 6, .0030), (.124, -7, 3, .0028), (.137, 6, -8, .0028), (.150, -5, 7, .0026), (.165, 9, -4, .0026))):
            c = an + t * ((z - an[2]) / t[2]); q = bv[(ba[:, 2] > .5) & (bv[:, 0] * sg > 0) & (np.abs(bv[:, 2] - z) < .007)]; c = np.r_[(q.min(0) + q.max(0))[:2] / 2, z]; r = np.linalg.norm((q - c)[:, :2], axis=1).max(); p, n = hoop(c, np.array([0, 0, 1.]), (tx * sg, ty), r + dR, 0, S_, s); out.append((f'Anklet{i}.{k}', p, n))
    return out
def lobe(k):
    """where the earring leaves the ear"""
    v = HR.HV; sg = 1 if k == 'L' else -1; i = np.flatnonzero((v[:, 0] * sg > .062) & (v[:, 1] > HR.TIP + .088) & (v[:, 1] < HR.TIP + .14) & (v[:, 2] > CZ(640)) & (v[:, 2] < CZ(430))); j = i[v[i, 0] * sg > np.quantile(v[i, 0] * sg, .5)]; b = j[v[j, 2] < v[j, 2].min() + .006]; c = v[b].mean(0); return c + [.0015 * sg, -.001, .002]
EARR = [(0, .0030), (-.006, .0030), (-.0095, .0012), (-.017, .0052), (-.023, .0020), (-.031, .0056), (-.0375, .0020), (-.0455, .0058), (-.052, .0020), (-.060, .0052), (-.0665, .0012), (-.070, .0006)]
def earring(k, S_):
    c = lobe(k); return tube(np.array([c + [.0010 * (1 if k == 'L' else -1), 0, z] for z, _ in EARR]), np.array([r for _, r in EARR]), S_, (0, 1, 0))
def nose():
    """middle, axis of the ring at her right nostril"""
    x, py = 584.5, 575.; p = np.array([(x - 640) * HR.K_, -.6, CZ(py)]); t = HR.HT.ray([p], [0, 1, 0])[0][0]; q = p + [0, t, 0]; _, _, q, _, n = HR.HT.near([q]); return q[0] + n[0] * .0012, n[0]
def pend():
    """pendant on the forehead: middle of the disc, its direction"""
    p = onhead(np.array([0.]), 250., .0030)[0]; return p, un(np.array([0, -1., .10]))
if __name__ == '__main__':
    m = Mesh(); V, F, o = [], [], 0
    def put(n, parts, col):
        V, F, o = [], [], 0
        for v, f in parts: V.append(v); F += [[int(x) + o for x in q] for q in f]; o += len(v)
        m.add(n, np.vstack(V), F, col)
    put('Chain', [beads(chain(72 * 6), .0034, 10, True, 6)], PALE); q = chain(NCH); nrm = un((q - HR.HC) * [1, 1, .3]); put('Drops', [drop(c, n, 10) for c, n in ((q[i], nrm[i]) for i in DROPS)], ORANGE)
    put('Parting', [beads(parting(17 * 8), .0040, 12, False, 8, .35, (1, 0, 0))], PALE); c, n = pend(); put('Pendant', [disc(c, n, .0098, .0036, 28, .0016)], GOLD); put('PendantStone', [disc(c + n * .0022, n, .0052, .0024, 20, .0016)], ORANGE); put('PendantDrop', [disc(c + [0, -.0022, -.0165], n, .0058, .0026, 20)], GREEN)
    put('Earrings', [earring(k, 14) for k in 'LR'], GOLD); c, n = nose(); t = un(np.cross(n, [0, 0, 1.])); a = np.linspace(0, TW, 24, endpoint=False); put('NoseRing', [tube(c + n * .0004 + .0034 * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * np.array([0, 0, 1.])), .00065, 8, t, closed=True)], GOLD)
    put('Necklace', [beads(necklace(66 * 6), .0050, 12, True, 6, .6)], PALE); put('Coins', [disc(c, n, .0118, .0022) for c, n in coins()], GOLD)
    for n, p, ax in bangles(): put(n, [tube(p, .0025, 8, ax, closed=True)], GOLD)
    m.save(P / 'work/jewel.npz'); print({k: len(q[1]) for k, q in m.p.items() if not k.startswith(('Bangle', 'Anklet'))}, len(coins()), 'coins')
