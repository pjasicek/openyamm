"""Feathers and fur of the game mesh. vane: a lancet feather. lock: a lock of fur with split ends. (tuft: the older broad clump, not used.)
Upper and lower side have their own points, so that the edge does not shade like a fold. Both return (v, f, section number of every point)."""
from geo import *
def frame(path, up, xs, tw=0.):
    p = spline(np.asarray(path, float), 0, list(xs)); up = np.broadcast_to(np.asarray(up, float), (len(path), 3)); u_ = np.linspace(0, 1, len(path))
    U = np.stack([np.interp(xs, u_, up[:, j]) for j in range(3)], 1); g = un(np.gradient(p, axis=0)); U = un(U - g * (U * g).sum(1)[:, None]); S = np.cross(g, U); a = tw * np.asarray(xs)[:, None]
    return p, S * np.cos(a) + U * np.sin(a), U * np.cos(a) - S * np.sin(a)
def turned(v, f, want):
    """the piece is wound evenly by construction; turned as a whole when its upper side (the first triangles) looks inward"""
    f = np.asarray(f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return f if (n[:len(want)] * want).sum() > 0 else f[:, ::-1]
def back(t): return [q[::-1] for q in t]
def strip(a, b):
    """triangles between two rows of indices of equal length"""
    return [t for i in range(len(a) - 1) for t in ([a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]])]
# Flat outlines, x in half widths, t along the piece. The pictures of single feathers and locks (plume_sheets.py) have these same outlines,
# and every point of the mesh knows its place on them: colour comes from there, never through a gap between two pieces.
FEATHER = ((0, .40, .78), (.50, 1., .80))
LOCKS = [((0, .40, .70), (.80, 1., .80), ((-.42, .93), (.34, 1.))), ((0, .36, .62), (.72, 1., .88), ((-.30, 1.), (.52, .86))), ((0, .44, .74), (.86, 1., .72), ((-.36, .94), (.24, 1.))), ((0, .38, .66), (.76, 1., .86), ((-.55, .88), (.12, 1.)))]
def outline(kind):
    xs, wide, tips = (*FEATHER, ((0., 1.),)) if kind < 0 else LOCKS[kind]; L = [(-w, x) for x, w in zip(xs, wide)]; R = [(w, x) for x, w in zip(xs, wide)]
    mid = [tips[0]] if len(tips) == 1 else [tips[0], (0., xs[-1]), tips[1]]; return np.array(L + mid + R[::-1])
def vane(path, up, w, rise=.10, curl=.24, lean=0., tw=0., root=False):
    """a lancet feather of three sections and a point; the underside spans from the second (widest) to the third section; the root lies under the next row. Returns v, f, section, place (x, t, side, kind)"""
    xs, wide = FEATHER; p, S, U = frame(path, up, (*xs, 1.), tw); v, f, sec, at, row, low = [], [], [], [], [], []
    for i in range(3):
        r = w * wide[i]; row.append([len(v), len(v) + 1, len(v) + 2]); v += [p[i] - S[i] * r - U[i] * r * curl, p[i] + U[i] * w * rise, p[i] + S[i] * r - U[i] * r * curl]; sec += [i] * 3; at += [(-wide[i], xs[i], 0, -1), (0, xs[i], 0, -1), (wide[i], xs[i], 0, -1)]
    tip = p[3] + S[3] * w * lean; t0 = len(v); v.append(tip); sec.append(3); at.append((0, 1., 0, -1))
    for i in (1, 2): low.append([len(v), len(v) + 1]); v += [v[row[i][0]], v[row[i][2]]]; sec += [i] * 2; at += [(-wide[i], xs[i], 1, -1), (wide[i], xs[i], 1, -1)]
    t1 = len(v); v.append(tip); sec.append(3); at.append((0, 1., 1, -1)); v = np.array(v); look = []
    for i in range(2): q = strip(row[i], row[i + 1]); f += q; look += [U[i]] * len(q)
    f += [[row[2][0], row[2][1], t0], [row[2][1], row[2][2], t0]]; look += [U[2]] * 2
    f += back(strip(low[0], low[1])) + [[low[1][1], low[1][0], t1]]
    if root: f += [[row[0][2], row[0][1], row[0][0]]]
    return v, turned(v, f, np.array(look)), np.array(sec), np.array(at, float)
ENDS = [(.84, 1.0, .89, .96, .82), (.80, .94, .87, 1.0, .85), (.84, .90, 1.0, .91, .80), (.78, 1.0, .92, .90, .80)]
def tuft(path, up, w, rng, puff=.19, curl=.18, tw=0., root=False):
    cols = np.array([-1, -.52, 0, .52, 1.]); xs = (0, .36, .70); wide = (.86, 1., .92); high = (.55, 1., .80); e = np.array(ENDS[rng.integers(4)]) + rng.uniform(-.035, .035, 5); allx = np.r_[xs, np.sort(e)]
    p, S, U = frame(path, up, xs, tw); v, f, sec, look, row = [], [], [], [], []
    for i in range(3):
        r = w * wide[i]; ridge = 1 + .22 * np.sin(np.array([0, 2.1, 4.4, 6.0, 0]) + rng.uniform(0, 6)); row.append(list(range(len(v), len(v) + 5))); sec += [i] * 5
        v += [p[i] + S[i] * r * c + U[i] * r * (puff * high[i] * (1 - c * c) * q - curl * c * c) for c, q in zip(cols, ridge)]
    pe, Se, Ue = frame(path, up, (0, .4, *np.sort(e)), tw); order = np.argsort(np.argsort(e)) + 2; row.append(list(range(len(v), len(v) + 5))); sec += [3] * 5; fan = np.array([-.82, -.46, .02, .48, .84]) + rng.uniform(-.06, .06, 5)
    v += [pe[o] + Se[o] * w * c - Ue[o] * w * .10 for o, c in zip(order, fan)]; low = []
    for i in range(3): low.append([len(v), len(v) + 1]); v += [v[row[i][0]], v[row[i][4]]]; sec += [i] * 2
    lo = list(range(len(v), len(v) + 5)); v += [v[q] for q in row[3]]; sec += [3] * 5; v = np.array(v)
    for i in range(3): q = strip(row[i], row[i + 1]); f += q; look += [U[min(i, 2)]] * len(q)
    for i in range(2): f += back(strip(low[i], low[i + 1]))
    f += [[low[2][0], lo[j], lo[j + 1]] for j in range(2)] + [[low[2][0], lo[2], low[2][1]]] + [[low[2][1], lo[j], lo[j + 1]] for j in (2, 3)]
    if root: f += [[row[0][4], row[0][3], row[0][2]], [row[0][4], row[0][2], row[0][1]], [row[0][4], row[0][1], row[0][0]]]
    return v, turned(v, f, np.array(look)), np.array(sec)
def lock(path, up, w, kind=0, rise=.36, curl=.30, lean=0., tw=0.):
    """one lock of shaggy fur: a ridge that splits into two points of unequal length"""
    xs, wide, tips = LOCKS[kind]; allx = np.unique(np.r_[xs, [t for _, t in tips]]); P_, S_, U_ = frame(path, up, allx, tw); g = lambda t: int(np.flatnonzero(allx == t)[0]); v, sec, at, row, low, f, look = [], [], [], [], [], [], []
    for i, x in enumerate(xs):
        j = g(x); r = w * wide[i]; p, S, U = P_[j], S_[j], U_[j]; row.append([len(v), len(v) + 1, len(v) + 2]); sec += [i] * 3
        v += [p - S * r - U * r * curl, p + U * r * rise + S * r * lean, p + S * r - U * r * curl]; at += [(-wide[i], x, 0, kind), (lean * wide[i], x, 0, kind), (wide[i], x, 0, kind)]
    top = []
    for x, t in tips: j = g(t); top.append(len(v)); v.append(P_[j] + S_[j] * w * x - U_[j] * w * .10); sec.append(3); at.append((x, t, 0, kind))
    a, b = row[0], row[2]; low = [len(v) + i for i in range(5)]; v += [v[row[1][0]], v[row[1][2]], v[b[0]], v[b[1]], v[b[2]]]; sec += [1, 1, 2, 2, 2]; at += [(-wide[1], xs[1], 1, kind), (wide[1], xs[1], 1, kind), (-wide[2], xs[2], 1, kind), (lean * wide[2], xs[2], 1, kind), (wide[2], xs[2], 1, kind)]
    und = []
    for q in top: und.append(len(v)); v.append(v[q]); sec.append(3); at.append((*at[q][:2], 1, kind))
    v = np.array(v)
    for i in range(2): q = strip(row[i], row[i + 1]); f += q; look += [U_[g(xs[i])]] * len(q)
    f += [[b[0], b[1], top[0]], [b[1], b[2], top[1]]]; look += [U_[g(xs[2])]] * 2
    f += back(strip(low[:2], [low[2], low[4]])) + [[low[3], low[2], und[0]], [low[4], low[3], und[1]], [a[2], a[1], a[0]]]
    return v, turned(v, f, np.array(look)), np.array(sec), np.array(at, float)
