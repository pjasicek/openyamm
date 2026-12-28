"""His head: MakeHuman's open-mouthed head warped by thin plates through landmarks read off the native frames (front m468sa0, side m468sa2; 8.735 mm per pixel).
Landmarks in mm: MakeHuman's head (facegrid.py work/tmp/fg.png mouth-open=0.8) -> his head in its own frame (crown at 1887, ear canal at y -50); OFF then sets it on the neck."""
from geo import *
from scipy.interpolate import RBFInterpolator
OPEN = .8; OFF = np.array([0, -.052, .028])
# name, MakeHuman (x, y or None = on the surface seen from the front, z), his (x, y, z)
LM = [('crown', (0, -50, 1853), (0, -72, 1887)), ('crown f', (0, -120, 1838), (0, -136, 1870)), ('fore up', (0, -150, 1805), (0, -164, 1838)), ('fore', (0, -160, 1772), (0, -178, 1800)), ('glab', (0, -161, 1752), (0, -178, 1773)), ('nasion', (0, -156, 1738), (0, -170, 1752)),
      ('bridge', (0, -168, 1722), (0, -183, 1735)), ('tip', (0, -181, 1702), (0, -198, 1712)), ('subnas', (0, -165, 1690), (0, -181, 1696)), ('lip', (0, -164, 1675), (0, -180, 1681)), ('lip e', (0, -160, 1668), (0, -177, 1674)),
      ('low e', (0, -140, 1644), (0, -168, 1621)), ('low lip', (0, -142, 1640), (0, -171, 1615)), ('labiom', (0, -136, 1630), (0, -165, 1604)), ('pog', (0, -135, 1618), (0, -172, 1590)), ('menton', (0, -122, 1607), (0, -157, 1574)), ('throat', (0, -92, 1599), (0, -98, 1586)),
      ('m corner', (21, -138, 1655), (22.5, -157, 1647)), ('lip s', (12, None, 1672), (12.5, -177, 1677)), ('low s', (13, None, 1640), (12, -166, 1617)),
      ('inner', (17, None, 1737), (23, -160, 1754)), ('outer', (45, None, 1737), (60, -140, 1757)), ('uplid', (31, None, 1742), (43, -161, 1759)), ('lowlid', (31, None, 1733), (43, -158, 1749)), ('eye c', (31, -134, 1739.5), (43, -141, 1755)),
      ('brow in', (14, None, 1753), (15, -178, 1767)), ('brow mid', (33, None, 1757), (42, -172, 1771)), ('brow out', (52, None, 1750), (68, -144, 1773)), ('fore s', (45, None, 1800), (52, -146, 1822)),
      ('ala', (18, None, 1698), (17, -178, 1705)), ('cheek', (58, None, 1722), (68, -128, 1724)), ('hollow', (50, None, 1690), (50, -128, 1688)), ('temple', (72, -100, 1780), (82, -110, 1795)), ('side', (77, -40, 1770), (88, -45, 1790)), ('par', (62, -40, 1830), (66, -52, 1856)),
      ('jaw', (57, -70, 1655), (54, -75, 1655)), ('jaw2', (45, -100, 1625), (38, -106, 1601)), ('chin s', (25, None, 1612), (18, -158, 1584)), ('occ', (0, 48, 1770), (0, 60, 1793)), ('occ up', (0, 30, 1825), (0, 30, 1852)), ('nape', (0, 16, 1670), (0, 22, 1692)), ('occ s', (45, 30, 1770), (52, 34, 1790)), ('neck s', (54, -40, 1640), (48, -28, 1640))]
# the ear, moved after the rest: rim points of MakeHuman's ear -> narrow, upright, pointed, close to the head
EAR = [('top', (87, -50, 1746), (119, -38, 1832)), ('top b', (90, -40, 1740), (110, -32, 1795)), ('back', (90, -35, 1725), (102, -29, 1762)), ('back l', (84, -42, 1705), (88, -36, 1722)), ('lobe', (78, -57, 1692), (82, -56, 1700)), ('front', (75, -64, 1722), (84, -70, 1738)), ('front t', (80, -60, 1740), (100, -61, 1792))]
# neck front and chest against the sprite's side view: (y, z) at rest on the middle line, how far it goes there in the hunched pose (y, z), reach sideways; metres
FRONT = [((-.10, 1.20), (0, 0), .12), ((-.112, 1.34), (-.014, 0), .13), ((-.116, 1.478), (-.030, -.002), .13), ((-.098, 1.511), (-.036, -.008), .11), ((-.083, 1.532), (-.050, -.013), .075), ((-.094, 1.564), (-.044, -.016), .055), ((-.117, 1.581), (-.030, .002), .050), ((-.140, 1.594), (-.008, .014), .050), ((-.168, 1.598), (.004, .010), .040), ((-.200, 1.597), (0, 0), .03)]
def throat(v, body, W, under):
    P_, D, X_ = (np.array([q[i] for q in FRONT], float) for i in range(3)); u = np.linspace(0, len(P_) - 1, 200); I = lambda A: np.stack([np.interp(u, np.arange(len(A)), c) for c in np.atleast_2d(A.T)], 1); p, d, sx = I(P_), I(D), I(X_)[:, 0]
    a = math.radians(-25); c, s = math.cos(a), math.sin(a); d = np.c_[c * d[:, 0] - s * d[:, 1], s * d[:, 0] + c * d[:, 1]]; q = v[:, 1:]; l = np.linalg.norm(q[:, None] - p[None], axis=2); i = l.argmin(1); l = l.min(1); arm = W[:, under('upperarm01.L') + under('upperarm01.R')].sum(1)
    w = np.exp(-(np.abs(v[:, 0]) / sx[i]) ** 2.6) * (1 - ss(.030, .085, l)) * body * (1 - ss(.1, .5, arm)); o = v.copy(); o[:, 1:] += d[i] * w[:, None]; return o
def fit(v, J, JT, W, ix, under, body, base, raw):
    F = [list(dict.fromkeys(q)) for q in base['faces'] if body[q].all()]; A = Tree(*(lambda a, b: (a, tri(b)))(*compact(raw, F)))
    surf = lambda x, z: (-1. + float(A.ray([[x / 1e3, -1., z / 1e3]], (0, 1, 0), 3.)[0][0])) * 1e3
    def rows(L):
        s_, d_ = [], []
        for n, a, b in L:
            y = surf(a[0] + .01, a[2]) if a[1] is None else a[1]
            for s in ((1, -1) if a[0] else (1,)): s_.append((s * a[0], y, a[2])); d_.append((s * b[0], b[1], b[2]))
        return np.array(s_) / 1e3, np.array(d_) / 1e3
    src, dst = rows(LM); rb = RBFInterpolator(src, dst, kernel='thin_plate_spline', smoothing=3e-6, degree=1); new = v.copy(); nw = W[:, under('neck01')].sum(1); m = nw > 0; q = rb(raw[m])
    # ears
    es, ed = rows(EAR); p = raw[m]; e = np.array([.083, -.049, 1.719]); aq = np.abs(p) * [1, 0, 1] + p * [0, 1, 0]; ew = ss(.0745, .080, aq[:, 0]) * (np.abs(aq[:, 1] - e[1]) < .030) * (np.abs(aq[:, 2] - e[2]) < .036)
    rr = np.linalg.norm((aq - e) / [1, .030, .036], axis=1); ring = np.flatnonzero((rr > .9) & (rr < 1.5) & (aq[:, 0] > .05)); a_ = np.vstack([p[ring][::3], es]); b_ = np.vstack([q[ring][::3], ed]); re_ = RBFInterpolator(a_, b_, kernel='thin_plate_spline', smoothing=1e-7, degree=1); q = q * (1 - ew)[:, None] + re_(p) * ew[:, None]
    # onto the neck: the head part takes the warp, the neck below flows between it and the shoulders
    z = raw[:, 2]; hdw = W[:, under('head')].sum(1); k = np.zeros(len(v)); k[m] = np.maximum(ss(1.600, 1.660, z[m] - .55 * np.clip(raw[m, 1] + .07, 0, .2)) * ss(.02, .3, nw[m]), ss(.35, .85, hdw[m])); new[m] = v[m] * (1 - k[m])[:, None] + (q + OFF) * k[m][:, None]
    ed_ = edges(F); fr = np.zeros(len(v)); fr[:] = body * (1 - ss(.75, 1, k)) * ss(1.515, 1.60, z) * (1 - ss(.10, .17, np.abs(raw[:, 0]))); new = np.vstack([smooth(new, np.vstack([ed_, [[len(v) - 1, len(v) - 1]]]), 120, .5, fr)])
    for g in ('helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue'): i = base['g_' + g]; new[i] = rb(raw[i]) + OFF
    new = throat(new, body, W, under)
    eyes = []
    for s, sg in (('l', 1), ('r', -1)):                      # round eyeballs; the lids lie on them
        i = base[f'g_helper-{s}-eye']; c0 = (raw[i].min(0) + raw[i].max(0)) / 2; r0 = np.ptp(raw[i], axis=0).max() / 2; r1 = .0185; c1 = np.array([sg * .0425, -.141, 1.7548]) + OFF; new[i] = (raw[i] - c0) * r1 / r0 + c1
        x = new - c1; L = np.linalg.norm(x, axis=1); on = body & (L < r1 + .0012) & (L > r1 * .5) & (x[:, 1] < -.001); new[on] = c1 + x[on] / L[on][:, None] * (r1 + .0012); q_ = (new - OFF) * 1e3; xa = np.abs(q_[:, 0]); u_ = np.clip((xa - 23) / 37, 0, 1); hi = 1754 + 3 * u_ + 14 * u_ * (1 - u_); lo_ = 1754 + 3 * u_ - 22 * u_ * (1 - u_); ins = body & (np.sign(new[:, 0]) == sg) & (xa > 24.2) & (xa < 59) & (q_[:, 2] < hi - .9) & (q_[:, 2] > lo_ + .9) & (L < r1 + .006) & (x[:, 1] < -.002); x = new - c1; L = np.linalg.norm(x, axis=1); new[ins] = c1 + x[ins] / L[ins][:, None] * (r1 - .0025); eyes.append(c1.round(4).tolist() + [int(ins.sum())])      # skin over the open eye sinks behind the ball
    for b in under('neck01'):
        if b in under('head'): J[b], JT[b] = rb(base['head'][b][None])[0] + OFF, rb(base['tail'][b][None])[0] + OFF
    err = np.linalg.norm(rb(src) - dst, axis=1) * 1e3; names = [n for n, a, b in LM for _ in range(2 if a[0] else 1)]
    return new, J, JT, {'eyes': eyes, 'landmarks off by mm': {n: round(float(e), 1) for n, e in zip(names, err) if e > 2}}
