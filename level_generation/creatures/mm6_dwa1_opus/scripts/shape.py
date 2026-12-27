"""Distance fields of tunic, trousers and boots, shared by the detailed surfaces and the game mesh (both are laid on the same shape). Needs np, J, trunk tables of helpers.py."""
def un(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cone(p, a, b, ra, rb, sx=None):
    """Round cone from a to b; sx = (direction, factor): narrower or wider across that direction."""
    d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); q = p - a - np.outer(t, d)
    if sx is not None: u, f = sx; q = q + np.outer(q @ u, u) * (1 / f - 1)
    return np.linalg.norm(q, axis=1) - (ra + (rb - ra) * t)
_sl = {k: np.gradient(v, _g) for k, v in (('A', _A), ('F', _F), ('B', _B))}
def d_trunk(p, off=0.0):
    x, y, z = p[:, 0], p[:, 1] - YC, np.clip(p[:, 2], .405, 1.075); r = np.hypot(x, y); R = np.hypot(*(trunk(z, off, np.arctan2(y, x))[:, :2] - [0, YC]).T); a = np.arctan2(y, x)
    s = np.cos(a) ** 2 * np.interp(z, _g, _sl['A']) + np.sin(a) ** 2 * np.where(y < 0, np.interp(z, _g, _sl['F']), np.interp(z, _g, _sl['B'])); return (r - R) / np.sqrt(1 + s * s)
SLV = .152                                                 # length of the sleeve from the shoulder joint
ARM = {s: (J['upperarm01' + s][0], un(J['lowerarm01' + s][0] - J['upperarm01' + s][0])) for s in ('.L', '.R')}
def d_tunic(p):
    d = d_trunk(p) - .007 * np.exp(-((p[:, 2] - .752) / .022) ** 2)      # the cloth hangs a little over the belt
    for s, k in (('.L', 1), ('.R', -1)): S0, a = ARM[s]; d = smin(d, cone(p, S0 + a * .006 - np.array([k * .014, 0, .010]), S0 + a * .20, .080, .078), .050); d = smin(d, cone(p, np.array([k * .050, .022, 1.000]), S0 - np.array([k * .030, -.004, .006]), .064, .070), .030)      # sleeve; slope from the neck to the shoulder
    return d
def fold_big(p):
    """The large folds, metres outwards: the same for the detailed tunic and the game mesh. Slack that bags over the belt, pulls from the armpit to the lacing, gathers at the root of the sleeve."""
    x, y, z = p.T; ph = np.arctan2(y - YC, x); q = np.zeros(len(p)); s1 = .5 + .5 * np.sin(8 * ph + 1.1 * np.sin(2 * ph + .5) + 17 * (z - .75)); s2 = .5 + .5 * np.sin(5 * ph + 2.0 - 11 * (z - .75))
    q += ss(.722, .742, z) * ss(.865, .770, z) * (-.004 + .021 * s1 ** 1.3 + .007 * s2)
    for k in (1, -1):
        for sg, am in ((-1, 1.), (1, .7)):               # front, back
            a, b = np.array([k * .190, .925]), np.array([k * .035, .800 if sg < 0 else .840]); d = (b - a) / np.linalg.norm(b - a); r = np.stack([x, z], 1) - a; s = r @ d; w = r @ np.array([-d[1], d[0]]) * k
            q += (np.sign(y - YC) == sg) * am * .0115 * np.cos(2 * math.pi * (w + .012 * np.sin(s * 22)) / .078) * np.exp(-(w / .062) ** 2) * ss(.015, .055, s) * ss(.215, .110, s) * ss(.185, .160, np.abs(x))
        S0, a = ARM['.L' if k > 0 else '.R']; v = p - S0; t = v @ a; r = v - np.outer(t, a); e1 = un(np.array([0, 1., 0]) - a * a[1]); an = np.arctan2(r @ np.cross(a, e1), r @ e1); q += ss(.205, .245, x * k) * .0050 * np.sin(5 * an + 1.0 + 16 * t) * ss(.030, .060, t) * ss(.150, .105, t)
    return q * (1 - .55 * ss(.062, .040, np.abs(x)) * (y < YC) * ss(.725, .745, z) * ss(.900, .870, z))      # calmer under the lacing
TABS = {}
def tabs(s):
    """Sleeve hem: 16 angles, a tab of cloth on every second stretch between them: (angles, how far each tab hangs, height of the notch)."""
    if s not in TABS: g_ = np.random.default_rng(5 if s == '.L' else 9); TABS[s] = (np.radians(-135 + np.arange(16) * 22.5 + g_.uniform(-3.5, 3.5, 16) + np.tile([-1.8, 1.8], 8)), SLV - g_.uniform(0, .0065, 8), SLV - .0185 + g_.uniform(-.002, .002, 8))
    return TABS[s]
def grad(f, p, e=1e-4): return np.stack([(f(p + e * v) - f(p - e * v)) / (2 * e) for v in np.eye(3)], 1)
def onto(f, p, it=6):
    for _ in range(it): g = grad(f, p); p = p - g * (f(p) / np.maximum((g * g).sum(1), .2))[:, None]
    return p
def ray(f, c, d, far, n=60):
    """Outermost surface along rays from c: d (n, 3) unit."""
    c = np.broadcast_to(c, d.shape); t = np.linspace(far, 0, n); D = np.stack([f(c + d * x) for x in t]); i = np.argmax(D < 0, 0); lo, hi = t[i], t[np.maximum(i - 1, 0)]
    for _ in range(18): m = (lo + hi) / 2; q = f(c + d * m[:, None]) < 0; lo, hi = np.where(q, m, lo), np.where(q, hi, m)
    return c + d * lo[:, None]
# ---- boots: shaft and foot in one soft shape
YAW = 14.
def footframe(s): k = 1 if s == '.L' else -1; y = math.radians(YAW) * k; return k, np.array([math.sin(y), -math.cos(y), 0.]), np.array([math.cos(y), math.sin(y), 0.])
def d_boot(s):
    kn, an = J['lowerleg01' + s][0], J['foot' + s][0]; k, fw, sd = footframe(s); g = np.array([an[0], an[1], 0.]); P_ = lambda f, u, x=0.: g + fw * f + sd * x * k + np.array([0, 0, u]); top = kn + (an - kn) * .10
    def f(p):
        d = cone(p, top, P_(-.006, .105), .068, .052); d = smin(d, cone(p, P_(-.040, .058), P_(-.052, .046), .049, .046), .035); d = smin(d, cone(p, P_(.000, .100), P_(.090, .060), .046, .046, (sd, 1.12)), .040); d = smin(d, cone(p, P_(.085, .050, .002), P_(.146, .046, -.006), .046, .044, (sd, 1.34)), .035); d = smin(d, cone(p, P_(-.045, .046), P_(.100, .046), .046, .046, (sd, 1.08)), .015)
        return -smin(-d, p[:, 2] - .017, .008) if False else np.maximum(d, .017 - p[:, 2])
    return f
# ---- trousers: one tube per leg, wide at the hip, gathered above the boot
def d_leg(s):
    k = 1 if s == '.L' else -1; H, K = J['upperleg01' + s][0], J['lowerleg01' + s][0]; A = J['foot' + s][0]
    def f(p): return smin(cone(p, H + (-k * .006, -.014, .02), K + (0, .002, .02), .0860, .0790), cone(p, K + (0, 0, .02), K + (A - K) * .5, .0790, .058), .02)
    return f
