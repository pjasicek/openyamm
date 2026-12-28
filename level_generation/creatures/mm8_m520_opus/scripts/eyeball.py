"""The eyeball: a fine front cap with a clear bulge over the iris; colours only for the previews."""
from geo import *
EY = json.loads((P / 'work/eye.json').read_text()); EC, RE, IR = np.array(EY['c']), EY['r'], EY['iris']
def ball(rings=26, S=48, gaze=(0., 0.), far=88):
    a = np.radians(np.linspace(0, far, rings)); s = np.linspace(0, 2 * math.pi, S, endpoint=False); rows = np.array([[(np.sin(x) * np.cos(q), -np.cos(x), np.sin(x) * np.sin(q)) for q in s] for x in a[1:]]); r = RE + .0014 * ss(IR * 1.05, IR * .4, RE * np.sin(a[1:]))[:, None, None]
    v, f = grid(rows * r); v = np.vstack([v, [[0, -RE - .0014, 0]]]); c = len(v) - 1; f += [[c, (i + 1) % S, i] for i in range(S)]; t = tri(f); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); f = f if (n * v[t].mean(1)).sum() > 0 else [q[::-1] for q in f]; return v + EC, f
def paint(p):
    q = p - EC; r = np.hypot(q[:, 0], q[:, 2] + .001); c = np.tile([.86, .83, .76], (len(p), 1)); c[r < IR] = (.24, .36, .15); c[(r > IR * .90) & (r < IR)] = (.08, .12, .05); c[r < IR * .36] = (.02, .02, .02); return c
