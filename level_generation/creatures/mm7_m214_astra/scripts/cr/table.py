"""Limb table against the NATIVE bitmap (mm7_m214/native, 256 x 256, untouched; 206 rows = her height, 1 px = 8.48 mm).
Legs and neck: same rows, same view, Standing, mean over a band of rows (one row is only good to 1 px). Arms: the sprite's raised bare arm across its axis, three views, against the mean width of the mesh cut."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from arms import *
M2 = Model(face=False); c = np.load(P / 'work/cr/clips.npz'); v, n = M2.pose(c['Standing|R'][0], c['Standing|p'][0], 1.); keep = ~np.isin(M2.p[M2.f[:, 0]], ['Bow', 'String', 'Arrow.live', 'Quiver', 'Arrows', 'Fletching', 'Feather'])
def runs(r, lo): d = np.diff(np.r_[0, r.astype(int), 0]); return [(a, b) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a >= lo]
def masks(nm, az):
    a = np.array(Image.open(N / f'm214{nm}.png').convert('RGBA'))[..., 3] > 0; im = M2.draw(v, n, az, 0, np.array([0, 0, 206 * S / 2]), 206 * S, 1648, 1, ('Arrow.live',), 0, only=keep); return a[50:256], np.abs(im - im[0, 0]).max(-1) > .02
BAND = [('thigh, low', 112, 120), ('knee', 130, 142), ('calf', 146, 156), ('calf, low', 160, 166), ('shin', 178, 183), ('ankle, thinnest', 184, 189), ('ankle, at the joint', 190, 194)]
print(f'{"part":22s}{"view":7s}{"sprite mm":>10s}{"model mm":>10s}{"diff %":>8s}')
for view, nm, az in (('front', 'aa0', 0), ('side', 'aa2', -90)):
    a, m = masks(nm, az)
    for part, y0, y1 in BAND:
        sp, mo = [], []
        for y in range(y0, y1 + 1):
            r = sorted(runs(a[y], 5), key=lambda q: q[0] - q[1])[:2]; g = [sorted(runs(m[y * 8 + k], 40), key=lambda q: q[0] - q[1])[:2] for k in (2, 6)]
            if len(r) == 2 and all(len(q) == 2 for q in g): sp += [b - e for e, b in r]; mo += [(b - e) / 8 for q in g for e, b in q]
        if sp: q, w = np.mean(sp) * S * 1000, np.mean(mo) * S * 1000; print(f'{part:22s}{view:7s}{q:10.0f}{w:10.0f}{100 * (w / q - 1):8.0f}   rows with both legs apart {len(sp) // 2}')
        else: print(f'{part:22s}{view:7s}   legs overlap in this view')
def meshcut(p, q, t):
    ds = []
    for o in (-.03, 0, .03): ds.append([float(x) for x in limbs.cut(p, q, t + o, ['Arm.L', 'Mail.L', 'Hand.L']).split()])
    return np.mean(ds, 0)
with contextlib.redirect_stdout(io.StringIO()): import limbs
# raised bare arm, across the axis, only views where nothing else lies in the cut; place on the sprite's line, place on the bone (the sprite's line ends in the palm)
for part, t, i, vs, p, q, tb in (('upper arm, middle', .56, 0, ('aa0', 'aa1'), 'UpperArm', 'Forearm', .62), ('above the elbow', .84, 0, ('aa0', 'aa1'), 'UpperArm', 'Forearm', .86), ('forearm, high', .28, 1, ('aa0', 'aa1', 'aa3'), 'Forearm', 'Hand', .15), ('forearm, low', .64, 1, ('aa0', 'aa1', 'aa3'), 'Forearm', 'Hand', .68), ('wrist, narrowest', .74, 1, ('aa0', 'aa1', 'aa3'), 'Forearm', 'Hand', .93)):
    s_ = [1000 * S * np.mean([across(k, pts[k][i], pts[k][i + 1], t + e) for e in (-.03, 0, .03)]) for k in vs]; b = meshcut('B_L_' + p, 'B_L_' + q, tb); print(f'{part:22s}{"raised":7s}{np.mean(s_):10.0f}{np.mean(b):10.0f}{100 * (np.mean(b) / np.mean(s_) - 1):8.0f}   sprite views {[round(x) for x in s_]}  mesh cut narrow/broad {[round(x) for x in b]}')
# hanging bare arm, by skin colour plus the shaded outline pixel, rows of the native bitmap (lit pixels counted over the rows given): front aa0 left arm, side ah2 / ne2 right arm
lit = lambda nm, x0, x1, ys: np.mean([(lambda g: ((g[y, x0:x1, 3] > 0) & (g[y, x0:x1, 0] > g[y, x0:x1, 1] * 1.12) & (g[y, x0:x1, 0] > 50)).sum())(np.array(Image.open(N / f'm214{nm}.png').convert('RGBA')).astype(int)) for y in ys])
for part, view, nm, x0, x1, ys, p, q, tb, col in (('upper arm, middle', 'front', 'aa0', 143, 158, range(96, 109), 'UpperArm', 'Forearm', .62, 1), ('upper arm, middle', 'side', 'ne2', 124, 138, range(102, 114), 'UpperArm', 'Forearm', .62, 0), ('above the elbow', 'front', 'aa0', 146, 158, range(110, 118), 'UpperArm', 'Forearm', .86, 1), ('above the elbow', 'side', 'ne2', 126, 138, range(114, 122), 'UpperArm', 'Forearm', .86, 0)):
    w = (lit(nm, x0, x1, ys) + 1) * S * 1000; b = np.mean(meshcut('B_L_' + p, 'B_L_' + q, tb)); print(f'{part:22s}{view:7s}{w:10.0f}{b:10.0f}{100 * (b / w - 1):8.0f}   hanging arm, {nm}')
# neck
g = limbs.cut('B_Neck', 'B_Head', .5, ['Neck', 'Head', 'Chest']).split(); print('neck, mesh cut narrow/broad', g, ' sprite 93 to 100 (aa0, aa2)')
