"""The accepted face on MakeHuman's head. Landmark pairs (mm) read off both heads in facegrid.py / prof.py: MPFB raw frame -> installed model's frame. HEAD: the head's size against the installed one (crown fixed)."""
from geo import *
from scipy.interpolate import RBFInterpolator
HEAD = 1.07; MID = 1.5; BACK = .048                                    # the installed face's middle line lies at x = +1.5 mm
# name, mpfb (x, y or None = surface at x, z), installed (x from the middle, y or None, z)
LM = [('crown', (0, -50, 1923), (0, -75, 1700)), ('crown f', (0, -100, 1917), (0, -130, 1696)), ('fore', (0, -146, 1880), (0, -157, 1674)), ('fore2', (0, -161, 1850), (0, -170, 1640)), ('glab', (0, -164, 1824), (0, -178, 1609)), ('nasion', (0, -160, 1804), (0, -177, 1594)), ('bridge', (0, -167, 1788), (0, -188, 1580)),
      ('tip', (0, -182, 1766), (0, -199, 1561)), ('subnas', (0, -174, 1755), (0, -188, 1548)), ('cupid', (0, -177, 1742), (0, -190.5, 1539.5)), ('sto', (0, -171.5, 1733), (0, -186, 1530.5)), ('lowlip', (0, -174, 1725), (0, -188, 1524)), ('labiom', (0, -167, 1714), (0, -183.5, 1514.5)), ('pog', (0, -165.5, 1703), (0, -185, 1504)), ('menton', (0, -158, 1691), (0, -174, 1492.5)), ('throat', (0, -108, 1680), (0, -134, 1484)), ('neck f', (0, -99, 1665), (0, -124, 1460)),
      ('inner', (17, None, 1804), (17.8, None, 1588)), ('outer', (46, None, 1804), (39.2, None, 1590.8)), ('uplid', (33, None, 1810.5), (28.5, None, 1597.0)), ('lowlid', (33, None, 1800.5), (28.5, None, 1583.4)), ('ala', (20.5, None, 1766), (16.5, None, 1558)), ('mouth c', (26.5, None, 1731), (20.8, None, 1528.5)),
      ('brow in', (14, None, 1822), (12, None, 1603)), ('brow mid', (33, None, 1826), (29, None, 1610)), ('brow out', (52, None, 1822), (43, None, 1605)), ('cheek', (52, None, 1785), (46, None, 1576)), ('temple', (75, -100, 1850), (70, -115, 1645)), ('side', (77, -40, 1830), (73, -80, 1625)), ('par', (62, -40, 1895), (58, -75, 1678)),
      ('jaw', (63, -75, 1745), (62, -108, 1533)), ('jaw2', (55, -90, 1715), (57, -115, 1511)), ('chin s', (28, None, 1700), (27, None, 1501)), ('ear t', (84, -48, 1815), (80, -77, 1596)), ('ear b', (79, -58, 1757), (72, -78, 1546)), ('ear bk', (86, -31, 1795), (82, -59, 1577)), ('ear f', (77, -65, 1788), (71, -91, 1572)),
      ('occ', (0, 49, 1830), (0, 13.5, 1605)), ('occ up', (0, 27, 1893), (0, -10, 1672)), ('nape', (0, 17, 1715), (0, -18, 1515)), ('occ s', (45, 25, 1830), (45, -12, 1610)), ('neck s', (60, -45, 1700), (59, -72, 1490))]
d_ = np.load(P / 'work/old/old.npz')
def old_frame(p): return (np.asarray(p, float) - [MID / 1e3, 0, 1.70]) * HEAD + [0, BACK, 1.70]
def target():
    """the installed head alone, mirrored to its mean, as a dense smooth point set"""
    v, f = d_['v'], d_['f']; hd = d_['hw'][f].min(1) > .5; v2, f2 = compact(old_frame(v), f[hd]); return v2, tri(f2)
def fit(v, J, JT, W, ix, under, body, base):
    raw = base['co'].astype(float); bv, bf = compact(raw, [list(dict.fromkeys(q)) for q in base['faces'] if body[q].all()]); A = Tree(bv, tri(bf)); To = Tree(d_['v'], d_['f']); src, dst = [], []
    def surf(T, x, z): t = T.ray([[x / 1e3, -1., z / 1e3]], (0, 1, 0), 3.)[0][0]; return (-1. + float(t)) * 1e3
    for n, a, b in LM:
        ya = surf(A, a[0], a[2]) if a[1] is None else a[1]; yb = b[1]
        if yb is None: q = [surf(To, MID + s * b[0], b[2]) for s in (1, -1)]; yb = float(np.nanmean(q))
        if n in ('uplid', 'lowlid'): ya = -156.; yb = -169.5
        for s in ((1, -1) if a[0] else (1,)): src.append((s * a[0], ya, a[2])); dst.append((s * b[0] + MID, yb, b[2]))
    src, dst = np.array(src) / 1e3, old_frame(np.array(dst) / 1e3); rb = RBFInterpolator(src, dst, kernel='thin_plate_spline', smoothing=2e-6, degree=1); hw = W[:, under('head')].sum(1); nw = W[:, under('neck01')].sum(1); m = nw > 0
    z = raw[:, 2]; k = ss(1.655, 1.695, z - .25 * np.clip(raw[:, 1] + .05, -.05, .1)) * (nw > .02); new = v.copy(); q = rb(raw[m]); new[m] = v[m] * (1 - k[m])[:, None] + q * k[m][:, None]
    # neck between body and head: relax
    F = [list(dict.fromkeys(p)) for p in base['faces'] if body[p].all()]; ed = edges(F); fr = body & (k < .999) & (raw[:, 2] > 1.60) & (nw > .02); new = smooth(new, ed, 90, .5, fr * 1.)
    print('landmarks off, mm:', {LM_[0]: round(float(1e3 * np.linalg.norm(rb(np.array([[a_ / 1e3 for a_ in (LM_[1][0], src[i_][1] * 1e3, LM_[1][2])]]))[0] - dst[i_])), 1) for i_, LM_ in zip(np.cumsum([0] + [2 if l[1][0] else 1 for l in LM])[:-1], LM) if 1e3 * np.linalg.norm(rb(src[i_][None])[0] - dst[i_]) > 1.5})
    # onto the installed surface: signed offsets, averaged widely so that its facets do not come along; eyes, lips, nostrils and ears keep their own form
    tv, tf = target(); T = Tree(tv, tf); hv = np.flatnonzero(body & (k > .999)); eyes = np.array([[s * .0285 * HEAD, -.170 * HEAD + BACK, 1.70 - .110 * HEAD] for s in (1, -1)])
    for it in range(3):
        p = new[hv]; dd, i, qn, w_, n = T.near(p, .03); ok = i >= 0; off = np.where(ok[:, None], qn - p, 0); L = np.linalg.norm(off, axis=1); ear = (np.abs(p[:, 0]) > .066 * HEAD) & (np.abs(p[:, 1] - BACK + .075 * HEAD) < .03) & (np.abs(p[:, 2] - 1.70 + .129 * HEAD) < .036); ew = np.linalg.norm((p[:, None] - eyes[None]) / [.022, .03, .014], axis=2).min(1); lip = np.linalg.norm((p - [0, -.187 * HEAD + BACK, 1.70 - .169 * HEAD]) / [.030, .05, .015], axis=1); nos = np.linalg.norm((p - [0, -.185 * HEAD + BACK, 1.70 - .146 * HEAD]) / [.021, .05, .010], axis=1)
        good = ok & (L < .012) & ~ear & (ew > 1) & (lip > 1) & (nos > 1); from scipy.spatial import cKDTree
        tr = cKDTree(p[good]); ds, js = tr.query(p, k=40); g = np.exp(-(ds / .010) ** 2) + 1e-9; mv = (off[good][js] * g[..., None]).sum(1) / g.sum(1)[:, None]; mv *= np.exp(-(ds[:, 0] / .02) ** 2)[:, None]; mv = (mv + (mv[tr_ := cKDTree(p).query(p * [-1, 1, 1])[1]] * [-1, 1, 1])) / 2; new[hv] = p + mv
    for s in ('.L', '.R'):                                    # eyeballs follow the lids as one rigid ball
        pass
    lobe = np.exp(-(np.linalg.norm((np.abs(new) * [1, 0, 1] + new * [0, 1, 0] - old_frame([.074, -.082, 1.550]) * [1, 1, 1]) / [.02, .012, .010], axis=1)) ** 2); new = smooth(new, ed, 6, .5, lobe * body)
    ex = []
    for s, sg in (('l', 1), ('r', -1)): e = base[f'g_helper-{s}-eye']; c0 = (raw[e].min(0) + raw[e].max(0)) / 2; r0 = np.ptp(raw[e], axis=0).max() / 2; r1 = .0119 * HEAD; c1 = old_frame([MID / 1e3 + sg * .0282, 0, 1.5897]); c1[1] = -.1655 * HEAD + BACK + r1; q_ = new - c1; L_ = np.linalg.norm(q_, axis=1); m_ = body & (L_ < r1 + .0013) & (L_ > r1 * .55) & (q_[:, 1] < -.001); new[m_] = c1 + q_[m_] / L_[m_][:, None] * (r1 + .0013); new[e] = (raw[e] - c0) * r1 / r0 + c1; ex.append(c1.round(4).tolist())
    for b in under('neck01'):
        if b in under('head'): J[b], JT[b] = rb(base['head'][b][None])[0], rb(base['tail'][b][None])[0]
    dd = T.near(new[hv], .05)[0]; return new, J, JT, {'eyes': ex, 'head to installed surface mm p50 p90': (np.percentile(dd, [50, 90]) * 1e3).round(2).tolist()}
