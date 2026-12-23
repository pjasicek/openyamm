"""red_dagger.py <out dir> <LOD1 kind> <LOD2 kind> <LOD3 kind>: scripts/dagger.py with other far levels (kinds 0-3 = its own levels, m = 90 triangles, s = 34, t = 22); LOD0 and pictures as they are. Writes only <out dir>/mm8_m424_dagger_opus.glb."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); kinds = ['0', *sys.argv[2:5]]; s = (P / 'scripts/dagger.py').read_text()
def sub(a, b):
    global s
    assert a in s, a; s = s.replace(a, b)
sub('Path(__file__)', f"Path({str(P / 'scripts/dagger.py')!r})"); sub("o = P / 'export/mm8_m424_dagger_opus.glb'", f"o = Path({str(out / 'mm8_m424_dagger_opus.glb')!r})"); sub("save(P / 'work/dagger_base.png')", f"save({str(out / 'base.png')!r})")
sub('    m = build(l); v, n, t', '    m = MAKE(l); v, n, t')
sub('# ---------------------------------------------------------------- texture', '''KINDS = %r
def MAKE(l):
    k = KINDS[l]
    if k in '0123': return build(int(k))
    m = Mesh(); X, Y, Z = np.eye(3); ys = [.052, .245, .345, TIP] if k == 'm' else [.052, .30, TIP] if k == 's' else [.052, TIP]; hw, th = (np.interp(ys, BLADE[0], b) for b in BLADE[1:])
    if k == 't': hw, th = np.array([.0143, 0]), np.array([.0042, 0])
    for f, sz in ((0, 1), (1, -1)):
        for sx in (1, -1):
            for i in range(len(ys) - 1):
                P4 = [(0, ys[i], sz * th[i]), (sx * hw[i], ys[i], 0), (sx * hw[i + 1], ys[i + 1], 0), (0, ys[i + 1], sz * th[i + 1])]; v = [1 - (y - ys[0]) / (TIP - ys[0]) for y in (ys[i], ys[i], ys[i + 1], ys[i + 1])]; uv = [uvr(f'blade{f}', .5 + .5 * sx * a / .0155, b) for a, b in zip([0, hw[i], hw[i + 1], 0], v)]
                for t in ((0, 1, 2), (0, 2, 3)): p = np.array([P4[x] for x in t]); o = t if np.cross(p[1] - p[0], p[2] - p[0])[2] * sz > 0 else t[::-1]; m.tri([P4[x] for x in o], [uv[x] for x in o])
    if k == 'm':
        for s in (1, -1):
            c = np.array([[s * a, b, 0] for a, b in [(0, .051), (.030, .0525), (.049, .0665)]]); r = np.array([.0088, .0050, .0052]); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; lathe(m, 'guard', np.array([ring(c[i], np.cross(Z, t[i]) * s, Z, r[i] * .92, r[i] * 1.12, 3) for i in range(3)]), False, False)
            u = t[-1]; w = np.cross(Z, u) * s; lathe(m, 'knob', np.array([ring(c[-1] + u * a, w, Z, b, b, 3) for a, b in [(-.002, .0075), (.0115, .0070)]]), False, True)
        lathe(m, 'grip', np.array([ring((0, y, 0), X, Z, r, r * .87, 5) for y, r in [(-.052, .0122), (.050, .0126)]]), False, False); lathe(m, 'pommel', np.array([ring((0, y, 0), X, Z, r, r * .92, 5) for y, r in [(-.050, .0135), (-.070, .0125)][::-1]]), True, False)
    else:      # guard: one straight three-sided bar; grip and pommel: one piece
        lathe(m, 'guard', np.array([ring((a, .0565, 0), -Y, Z, .0062, .0075, 3) for a in (-.050, .050)]), True, True); lathe(m, 'grip', np.array([ring((0, y, 0), X, Z, .0126, .0112, 4 if k == 's' else 3) for y in (-.070, .050)]), True, False)
    return m
# ---------------------------------------------------------------- texture''' % (kinds,))
exec(compile(s, 'dagger.py', 'exec'), dict(__name__='__main__'))
