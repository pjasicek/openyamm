"""elbow.py: the inside of his left elbow (panel 3, W1). The arm is bent 66 degrees in the bind pose and its inside met there in one line of points: a lip across the arm on plain grey, whatever is painted.
relax(v, F) moves the points of the crease outward until the bend is round; light(...) lays one smooth field of normals over it, stretched along the arm. Outside of the elbow, the right arm and every point further than END from the bend stay bit for bit."""
import numpy as np
END = .115      # metres along the arm
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def frame(x, r):
    """(metres along the bent arm, 1 inside of the bend .. -1 at the point of the elbow, metres from the joint's line)"""
    nm = [str(i) for i in r['names']]; U, E, H = (np.asarray(r['pos'][nm.index(f'B_L_{b}')], float) for b in ('UpperArm', 'Forearm', 'Hand')); u = (E - U) / np.linalg.norm(E - U); f = (H - E) / np.linalg.norm(H - E); q = x - E
    t = f + u; t /= np.linalg.norm(t); hand = q @ t > 0; pr = np.where(hand, q @ f, q @ u); d = q - np.where(hand[:, None], np.outer(q @ f, f), np.outer(q @ u, u)); R = np.linalg.norm(d, axis=1)      # beside the forearm's or the upper arm's line
    ref = np.where(hand[:, None], -u + f * (u @ f), f - u * (u @ f)); ref /= np.linalg.norm(ref, axis=1)[:, None]; ins = (d * ref).sum(1); tn = np.linalg.norm(f - u) / np.linalg.norm(f + u)      # the two halves meet in the plane that halves the angle: from there it is counted
    return np.where(hand, pr - ins * tn, pr + ins * tn), ins / np.maximum(R, 1e-9), R
def share(x, r, full, end, lo=-.25, hi=.45): s, c, R = frame(x, r); return ss(end, full, np.abs(s)) * ss(lo, hi, c) * (R < .11)
def relax(v, F, r, steps=80, lam=.5, most=.007, full=.035, end=.080):
    """v with the crease filled; F = triangles of the arms"""
    o = v.copy(); a = np.unique(F); a = a[a_near(v[a], r)]; g = np.zeros(len(v)); g[a] = share(v[a], r, full, end); e = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); k = np.flatnonzero(g > 0); e = e[np.isin(e, k).any(1)]
    for _ in range(steps):
        l = 1 / np.maximum(np.linalg.norm(o[e[:, 0]] - o[e[:, 1]], axis=1), 2e-3); S = np.zeros_like(o); W = np.zeros(len(o)); np.add.at(S, e[:, 0], o[e[:, 1]] * l[:, None]); np.add.at(S, e[:, 1], o[e[:, 0]] * l[:, None]); np.add.at(W, e[:, 0], l); np.add.at(W, e[:, 1], l)
        n = point_normals(o, F); d = S[k] / W[k][:, None] - o[k]; h = (d * n[k]).sum(1); h = np.where(h > 0, h, h * .25); o[k] += n[k] * (h * g[k] * lam)[:, None]; m = o[k] - v[k]; l_ = np.linalg.norm(m, axis=1); o[k] = v[k] + m * np.minimum(1, most / np.maximum(l_, 1e-9))[:, None]
    return o
def a_near(x, r): s, c, R = frame(x, r); return (np.abs(s) < END) & (x[:, 0] > 0) & (R < .11)
def point_normals(x, F): a = np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]]); n = np.zeros_like(x); [np.add.at(n, F[:, c], a) for c in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def light(n, f, v, F, r, sig=.021, along=.30, full=.060, end=END):
    """n (faces, 3, 3) of the arm's corners f: over the bend a mean of the surface round about, wide along the arm, narrow around it"""
    c = f.ravel(); x = v[c]; m = n.reshape(-1, 3).astype(float); k = np.flatnonzero(a_near(x, r)); g = share(x[k], r, full, end); k = k[g > 0]; g = g[g > 0]
    s, co, R = frame(v, r); a = np.unique(F); a = a[(np.abs(s[a]) < .19) & (R[a] < .13) & (v[a, 0] > 0)]; pn = point_normals(v, F)[a]; ar = np.zeros(len(v)); T = v[F]; A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); [np.add.at(ar, F[:, j], A) for j in range(3)]
    U_, inv = np.unique(c[k], return_inverse=True); out = np.zeros((len(U_), 3))
    for i, u in enumerate(U_):
        ds = s[a] - s[u]; d2 = np.maximum(((v[a] - v[u]) ** 2).sum(1) - ds ** 2, 0) + (ds * along) ** 2; z = np.exp(-d2 / (2 * sig ** 2)) * ar[a]; out[i] = z @ pn
    out /= np.linalg.norm(out, axis=1)[:, None]; b = m[k] * (1 - g[:, None]) + out[inv] * g[:, None]; m[k] = b / np.linalg.norm(b, axis=1)[:, None]; q = n.reshape(-1, 3).copy(); q[k] = m[k]; return q.reshape(n.shape)
