"""Eyelids of the game mesh laid by hand: the fine skin gets a round hole about each eye before it is thinned, afterwards rings of points (wall at the eyeball, edge of the lid, swelling, foot) read off the fine skin are sewn into it."""
from nb import *
import head as H
from garment import border
R = .0345; N = 14
def frame(s):
    o = H.to(H.EYE); A = np.stack([H.to(H.EYE + H.EF[i]) - o for i in range(3)]); m = np.array([s, 1, 1]); return o * m, A * m
def opening(a):                                             # distance of the slit's edge from the middle in direction a (head.py, 'alm')
    c, s = np.cos(a), np.sin(a); r = np.linspace(.002, .024, 400)[:, None]; x, y = r * c, r * s; al = H.slit_(x, y); return r[(al < 1).sum(0).clip(0, 399), 0]
def cut_open(V, T):
    c = V[T].mean(1); k = np.zeros(len(T), bool)
    for s in (1, -1): o, A = frame(s); e = (c - o) @ A.T; k |= (np.hypot(e[:, 0], e[:, 1]) < R) & (e[:, 2] > -.026) & (e[:, 2] < .05)
    T = T[~k]; b = np.unique(border(T)); V = np.array(V, float); t = Tree(V, T)                # the hole's edge is drawn onto a circle
    for s in (1, -1):
        o, A = frame(s); e = (V[b] - o) @ A.T; r = np.hypot(e[:, 0], e[:, 1]); i = b[(r < R + .008) & (np.abs(e[:, 2]) < .05)]; e = (V[i] - o) @ A.T; e[:, :2] *= (R / np.hypot(e[:, 0], e[:, 1]))[:, None]; V[i] = o + e @ A; q = t.near(V[i])[0]; V[i] = q
    return V, T
def loop(be, near):
    e = {int(a): int(b) for a, b in be if near[a] and near[b]}; a = next(iter(e)); L = [a]
    while e[L[-1]] != a: L.append(e[L[-1]])
    assert len(L) == len(e), 'eyelid: more than one loop'; return np.array(L)
def sew(vv, tt, V, T):
    """vv, tt: thinned mesh with the holes; V, T: fine skin."""
    vv = np.asarray(vv, float); tt = np.asarray(tt); t = Tree(V, T); be = border(tt); new, tris_ = [], []; n0 = len(vv)
    for s in (1, -1):
        o, A = frame(s); e = (vv - o) @ A.T; near = (np.hypot(e[:, 0], e[:, 1]) < R + .012) & (np.abs(e[:, 2]) < .05); lp = loop(be, near); an = np.unwrap(np.arctan2(e[lp, 1], e[lp, 0])); lp, an = (lp[::-1], an[::-1]) if an[-1] < an[0] else (lp, an); q = int(np.argmin(np.angle(np.exp(1j * an)))); lp = np.roll(lp, -q); an = np.arctan2(e[lp, 1], e[lp, 0]); an = np.unwrap(an)
        a = -np.pi + (np.arange(N) + .5) * 2 * np.pi / N; r0 = opening(a); u = np.c_[np.cos(a), np.sin(a)]; P0 = u * (r0 * .97)[:, None]; z0 = np.sqrt(np.maximum((H.ER - .0018) ** 2 - (P0 ** 2).sum(1), 0)); L = [o + np.c_[P0, np.minimum(z0, .017)] @ A]
        for r in (r0 + .0012, r0 * .35 + .0165, np.full(N, R - .0055)):
            p = o + np.c_[u * r[:, None], np.full(N, .045)] @ A; d, i, _ = t.rays(p, -A[2], .09); assert (i >= 0).all(), 'eyelid: ray missed'; d = np.median([np.roll(d, 1), d, np.roll(d, -1)], axis=0) if len(L) < 3 else d; L.append(p - A[2] * d[:, None])
        new += L; f = []; idx = lambda k, j: n0 + k * N + j % N
        for k in range(3):
            for j in range(N): f += [(idx(k, j), idx(k + 1, j), idx(k + 1, j + 1)), (idx(k, j), idx(k + 1, j + 1), idx(k, j + 1))]
        i = 0; j = 0; M = len(lp); j0 = int(np.argmin(np.abs(np.angle(np.exp(1j * (an - a[0])))))); ang = lambda k: an[(j0 + k) % M] + 2 * np.pi * ((j0 + k) // M) - (2 * np.pi if an[j0] - a[0] > np.pi else 0)      # zip the foot ring to the hole, always the nearer step first
        while i < N or j < M:
            go = j >= M or (i < N and a[0] + (i + 1) * 2 * np.pi / N <= ang(j + 1))
            if go: f.append((idx(3, i), lp[(j0 + j) % M], idx(3, i + 1))); i += 1
            else: f.append((idx(3, i), lp[(j0 + j) % M], lp[(j0 + j + 1) % M])); j += 1
        f = np.array(f); X = np.vstack([vv] + new); g = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]) @ A[2]; tris_.append(f if g[2 * N:].sum() > 0 else f[:, ::-1]); n0 += 4 * N; print('eyelid', s, 'hole', M, 'triangles', len(f))
    vv = np.vstack([vv] + new); tt = np.vstack([tt] + tris_); return vv, tt
if __name__ == '__main__': print(opening(np.linspace(-3, 3, 9)))
