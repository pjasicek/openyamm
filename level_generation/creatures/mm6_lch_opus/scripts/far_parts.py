"""Hand-laid far shapes for build_far.py, where the collapse left holes: a strip of teeth above and below with a dark closed face behind them, the crown band, and closed bars for the neck
and (LOD3) the thigh and shin bones. Every corner is a vertex of LOD0 (glTF axes: x left, y up, z forward). The dark triangles are written to work/lod/dark.npy (centres)
for transfer_far.py, which paints them black-brown."""
import numpy as np
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12)
def clean(F): F = np.array(F).reshape(-1, 3); return F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
def outward(p, F, mid):                                    # one winding for a whole piece: away from mid
    T = p[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return F if (n * (T.mean(1) - mid)).sum() > 0 else F[:, ::-1]
def strip(a, b): return [t for i in range(len(a) - 1) for t in ((a[i], b[i], b[i + 1]), (a[i], b[i + 1], a[i + 1]))]
def teeth(p, u, cols):
    """(front strip, back row): columns along the tooth arch; the row lies behind the strip and carries the dark face."""
    v = p[u]; c = np.array([0, v[:, 1].mean(), v[:, 2].min()]); a = np.arctan2(v[:, 0], v[:, 2] - c[2] + .012); r = np.hypot(v[:, 0], v[:, 2] - c[2] + .012); top, bot, back = [], [], []; w = (a.max() - a.min()) / cols * .75
    for x in np.linspace(a.min() + .02, a.max() - .02, cols):
        k = np.abs(a - x) < w; h = v[:, 1]; hi, lo = h[k].max(), h[k].min(); pen = 4 * np.abs(a - x) * .02; top.append(u[np.argmin(np.where(k, (hi - h) - .6 * r + pen, 9))]); bot.append(u[np.argmin(np.where(k, (h - lo) - .6 * r + pen, 9))]); back.append((u[np.argmin(np.where(k, (hi - h) + 1.2 * r + pen, 9))], u[np.argmin(np.where(k, (h - lo) + 1.2 * r + pen, 9))]))
    return outward(p, clean(strip(top, bot)), c - [0, 0, .02]), np.array(back)
def mouth(p, up, low, skull, jaw, cols):
    F1, B1 = teeth(p, up, cols); F2, B2 = teeth(p, low, cols); near = lambda u, q: u[np.argmin(np.linalg.norm(p[u] - q, axis=1))]
    A = [near(skull, (-.063, 1.667, -.007))] + B1[:, 0].tolist() + [near(skull, (.063, 1.667, -.007))]; B = [near(jaw, (-.071, 1.597, .005))] + B2[:, 1].tolist() + [near(jaw, (.071, 1.597, .005))]; D = clean(strip(A, B)); D = outward(p, D, p[low].mean(0) - [0, 0, .08]); return np.vstack([F1, F2]), D      # line.py adds the other side
def bar(p, u, levels, sides, band=.03, cap=True, thick=1.):
    """A closed bar through the levels (heights), its corners the outermost vertices of LOD0 in each direction."""
    v = p[u]; R = []
    for y in levels:
        near = np.abs(v[:, 1] - y) < band; q = v[near]; m = (q.min(0) + q.max(0)) / 2; d = v - m; R.append([u[np.argmax(np.where(near, d[:, 2] * np.cos(b) + d[:, 0] * np.sin(b) - .35 * np.abs(v[:, 1] - y), -9))] for b in 2 * np.pi * (np.arange(sides) + .5) / sides])
    F = [t for A, B in zip(R[:-1], R[1:]) for t in strip(A + A[:1], B + B[:1])]; F = outward(p, clean(F), v.mean(0)); out = [F]
    if cap:
        for r, s in ((R[0], -1), (R[-1], 1)):
            c = clean([(r[0], r[i], r[i + 1]) for i in range(1, sides - 1)]); n = np.cross(p[c[:, 1]] - p[c[:, 0]], p[c[:, 2]] - p[c[:, 0]]).sum(0) if len(c) else np.zeros(3); s *= np.sign(levels[-1] - levels[0]); out.append(c if n[1] * s > 0 else c[:, ::-1])
    return np.vstack(out)
def band(p, u, sides):
    v = p[u]; c = (v.min(0) + v.max(0)) / 2; a = np.arctan2(v[:, 0], v[:, 2] - c[2]); r = np.hypot(v[:, 0], v[:, 2] - c[2]); R = [[], []]      # the band leans: its edges per direction, not at one height
    for b in 2 * np.pi * (np.arange(sides) + .5) / sides:
        t = np.abs((a - b + np.pi) % (2 * np.pi) - np.pi); k = t < 1.1 * np.pi / sides; k &= r > r[k].max() - .006; y = np.where(k, v[:, 1] - .01 * t, np.nan); R[1].append(u[np.nanargmax(y)]); R[0].append(u[np.nanargmin(np.where(k, v[:, 1] + .01 * t, np.nan))])
    F = clean(strip(R[0] + R[0][:1], R[1] + R[1][:1])); return outward(p, F, c)

def fingers(p, faces, part, side, sides=3, every=1):
    """The fingers of one hand as thin closed cones: a ring of outermost LOD0 vertices at the root of the first and of every following (or every second) phalanx, then the tip."""
    out = []; names = sorted({x for x in part if x.startswith('Hand.f') and x.endswith('.' + side)}); palm = p[np.unique(faces[part == 'Hand.carpus.' + side])].mean(0)
    for f in sorted({x[:7] for x in names}):
        seg = [x for x in names if x.startswith(f)]; us = [np.unique(faces[part == x]) for x in seg]; c = [p[u].mean(0) for u in us]; way = unit(c[-1] - c[0]); ref = unit(np.cross(way, unit(c[0] - palm) + [.31, .17, .52])); R = []
        for k in range(0, len(seg), every):
            v = p[us[k]]; d = unit((c[k + 1] - c[k]) if k + 1 < len(c) else c[k] - c[k - 1]); s = (v - c[k]) @ d; near = s < s.min() + .35 * np.ptp(s); m = v[near].mean(0); e = unit(ref - d * (ref @ d)); g = np.cross(d, e); R.append([us[k][np.argmax(np.where(near, (v - m) @ (e * np.cos(b) + g * np.sin(b)), -9))] for b in 2 * np.pi * np.arange(sides) / sides])
        d = unit(c[-1] - c[-2]); tip = us[-1][np.argmax((p[us[-1]] - c[-1]) @ d)]; F = [t for A, B in zip(R[:-1], R[1:]) for t in strip(A + A[:1], B + B[:1])] + [(R[-1][i], tip, R[-1][(i + 1) % sides]) for i in range(sides)]
        F = clean(F); T = p[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); C = np.array(c); mid = C[np.linalg.norm(T.mean(1)[:, None] - C[None], axis=2).argmin(1)]; out.append(F if (n * (T.mean(1) - mid)).sum() > 0 else F[:, ::-1])
    return np.vstack(out)
