"""Shared by the dress scripts (after helpers.py): smooth, convex sections of the trunk, as cloth spans it."""
def hull2(p):
    """Convex hull, counter-clockwise."""
    p = p[np.lexsort((p[:, 1], p[:, 0]))]; cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); H = []
    for q in (p, p[::-1]):
        h = []
        for x in q:
            while len(h) > 1 and cr(h[-2], h[-1], x) <= 0: h.pop()
            h.append(x)
        H += h[:-1]
    return np.array(H)
def gaussian_filter1d(x, sig, axis=0, mode='nearest'):
    x = np.moveaxis(np.asarray(x, float), axis, 0); n = int(4 * sig + 1); k = np.exp(-.5 * (np.arange(-n, n + 1) / sig) ** 2); k /= k.sum(); i = np.arange(len(x))[:, None] + np.arange(-n, n + 1); i = i % len(x) if mode == 'wrap' else np.clip(i, 0, len(x) - 1)
    return np.moveaxis(np.tensordot(k, x[i], (0, 1)), 0, axis)
AN = 256; AU = np.linspace(0, 2 * math.pi, AN, endpoint=False); CY = -.022                  # angle 0 = her left (+x), -90 deg = front
ZT = np.arange(.80, 1.50, .005)
def _section(z):
    c = Vector((0, CY, z)); r = np.empty(AN)
    for i, a in enumerate(AU):
        d = Vector((math.cos(a), math.sin(a), 0)); o = c.copy(); h = BV.ray_cast(o, d, .5); r[i] = h[3] if h[0] else np.nan
    side = np.interp(z, [1.0, 1.25, 1.33, 1.5], [.30, .165, .150, .140]); lim = side / np.maximum(np.abs(np.cos(AU)), .3)        # not out into the arm
    r = np.nan_to_num(r, nan=.12); r = np.minimum(r, lim); q = np.c_[np.cos(AU) * r, np.sin(AU) * r]; H = hull2(q); H = np.vstack([H, H[:1]]); out = np.zeros(AN)
    for i, a in enumerate(AU):                              # radius of the hull along each ray
        d = np.array([math.cos(a), math.sin(a)]); A, B = H[:-1], H[1:]; e = B - A; den = d[0] * e[:, 1] - d[1] * e[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        t = (A[:, 0] * e[:, 1] - A[:, 1] * e[:, 0]) / den; s = (A[:, 0] * d[1] - A[:, 1] * d[0]) / den; k = (s > -1e-6) & (s < 1 + 1e-6) & (t > 0); out[i] = t[k].max()
    return out
TR = np.array([_section(z) for z in ZT]); TR = gaussian_filter1d(TR, 3.0, axis=0, mode='nearest'); TR = gaussian_filter1d(TR, 3.0, axis=1, mode='wrap')
def trunk(a, z):
    """Radius from the axis (0, CY) at angle a and height z (arrays)."""
    a = np.asarray(a, float) % (2 * math.pi); z = np.asarray(z, float); a, z = np.broadcast_arrays(a, z); fi = a / (2 * math.pi) * AN; i0 = np.floor(fi).astype(int) % AN; fa = fi - np.floor(fi); i1 = (i0 + 1) % AN
    fz = np.clip((z - ZT[0]) / .005, 0, len(ZT) - 1.001); k = np.floor(fz).astype(int); w = fz - k; return (TR[k, i0] * (1 - fa) + TR[k, i1] * fa) * (1 - w) + (TR[k + 1, i0] * (1 - fa) + TR[k + 1, i1] * fa) * w
def pt(a, z, off=0.0):
    a, z, off = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float), np.asarray(off, float)); r = trunk(a, z) + off; return np.stack([np.cos(a) * r, CY + np.sin(a) * r, z], -1)
def angle_of(x, z, back=False):
    """Angle whose surface point lies at this x (front half, or back half)."""
    s = np.linspace(-math.pi / 2, 0, 200) if not back else np.linspace(math.pi / 2, 0, 200); X = np.cos(s) * trunk(s, np.full(200, z)); i = np.argmax(X >= abs(x)) if (X >= abs(x)).any() else 199; a = s[i]; return a if x >= 0 else (-math.pi - a if not back else math.pi - a)
WAIST = 1.10
