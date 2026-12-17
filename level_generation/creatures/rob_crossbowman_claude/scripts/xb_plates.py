"""Crossbowman (lane L6b): C's shoulder plates (Maestro xm1006: broad, flat, flared silver pauldrons whose pointed outer
edge sweeps out and slightly up), used by xb_parts.py.

Per shoulder one part pltop_<s>, rigid on B_<s>_Clavicle, of two overlapping lames: a sheet over an axis that runs
from the base of the neck out and a little down over the shoulder (A0 + u D), its section an arc round that axis
from the back (v < 0) over the top to the front (v > 0). At each (u, v) the radius is the body's farthest point near
that direction (all body pieces but the removed / quiver / head ones) plus GAP; per v the radii along u are replaced
by their least straight line above them (so the plate runs flat and straight out instead of following the shoulder's
round), smoothed round v. The sheet reaches out to U_BODY at its front and back edges and TIP further at the top,
so the outer edge comes to a point (V_TIP), which lifts LIFT along the up-normal; the front and back rims flare FLARE
outwards; towards the neck the arc narrows to TAPER of its reach (the far plate's high back corner stood out behind
the neck in side views). The inner lame (s in 0 .. S1) rides STEP over the outer one (S0 .. 1), like a roof tile.

build(sample_fn, pid_all, out_dir, fit) writes <out_dir>/pltop_<l|r>.npz (pos, tri, grp, joint) and fit entries
(centre on the axis inside the shoulder: the part gate casts its rays from there)."""
import numpy as np
from scipy.optimize import linprog

GAP, THK, STEP, FLARE, LIFT = 0.010, 0.004, 0.007, 0.010, 0.022
X0, Y0, Z0, SLOPE = 0.088, 1.180, -0.012, 0.10     # axis start (x mirrored per side), its drop per metre out
U_BODY, TIP, V_TIP = 0.170, 0.070, 8.0             # m along the axis; the point's direction (deg, + front)
V_BACK, V_FRONT = 24.0, 33.0                       # the section's reach round the axis (deg); short at the
#                                                    back: the ready stance lifts the right plate's back edge
TAPER = 0.55                                       # the arc's share at the neck end
S0, S1 = 0.46, 0.60                                # the lames: inner 0 .. S1, outer S0 .. 1
NI, NJ = 14, 25
SKIP_PIECES = {7, 5, 18, 14, 1, 6, 11, 16, 17, 19, 20, 21, 22, 23, 9, 10}


def sheet_solid(m, G, N, thk, group, rim_group):
    """A closed solid from an open inner sheet G[ni, nj] with outward normals N: outer = G + N thk, four side strips."""
    ni, nj, _ = G.shape
    O = G + N * thk
    idx = lambda i, j: i * nj + j  # noqa: E731
    t_out, t_in = [], []
    for i in range(ni - 1):
        for j in range(nj - 1):
            a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            t_out += [[a, b, c], [a, c, d]]
            t_in += [[a, c, b], [a, d, c]]
    off = ni * nj
    border = [idx(0, j) for j in range(nj)] + [idx(i, nj - 1) for i in range(1, ni)] + \
             [idx(ni - 1, j) for j in range(nj - 2, -1, -1)] + [idx(i, 0) for i in range(ni - 2, 0, -1)]
    rim = []
    for k in range(len(border)):   # the outer sheet runs each border edge q -> p: the rim runs it p -> q
        p, q = border[k], border[(k + 1) % len(border)]
        rim += [[p, q, off + p], [q, off + q, off + p]]
    V = np.concatenate([O.reshape(-1, 3), G.reshape(-1, 3)])
    T = np.concatenate([np.array(t_out), np.array(t_in) + off, np.array(rim)])
    vol = np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum() / 6
    if vol < 0:   # the normals were turned: the outer sheet lies on the other side of the grid's own orientation
        T = T[:, ::-1]
    m.add(V, T[:len(t_out) + len(t_in)], group)
    m.tri.append(T[len(t_out) + len(t_in):] + m.n - len(V))
    m.grp += [rim_group] * len(rim)


def least_line_above(u, r):
    """alpha + beta u >= r at every sample, with the least mean over u in [0, 1]."""
    ok = np.isfinite(r)
    if ok.sum() < 2:
        return None
    A = np.c_[-np.ones(ok.sum()), -u[ok]]
    res = linprog(c=[1.0, 0.5], A_ub=A, b_ub=-r[ok], bounds=[(None, None), (None, None)], method='highs')
    return res.x if res.success else None


def build(Mesh, sample_fn, all_pieces, out_dir, fit):
    body = sample_fn(sorted(set(all_pieces) - SKIP_PIECES), 4)
    for side, sx in (('L', 1.0), ('R', -1.0)):
        A0 = np.array([sx * X0, Y0, Z0])
        D = np.array([sx * 1.0, -SLOPE, 0.0])
        D /= np.linalg.norm(D)
        up = np.array([0.0, 1.0, 0.0])
        Nn = up - (up @ D) * D
        Nn /= np.linalg.norm(Nn)
        F = np.array([0.0, 0.0, 1.0])
        q = body - A0
        a = q @ D
        rho = q - a[:, None] * D
        rr = np.linalg.norm(rho, axis=1)
        psi = np.degrees(np.arctan2(rho @ F, rho @ Nn))
        v = np.linspace(-V_BACK, V_FRONT, NJ)
        s = np.linspace(0.0, 1.0, NI)
        reach = U_BODY + TIP * np.clip(1 - np.abs(v - V_TIP) / (0.5 * (V_BACK + V_FRONT)), 0, 1) ** 1.6
        # radii on a fine u grid per v, then the least straight line above them
        uf = np.linspace(0.0, U_BODY + TIP, 40)
        lines = []
        for vj in v:
            sel = (np.abs(psi - vj) < 10.0) & (rr < 0.20)
            raw = np.full(len(uf), np.nan)
            for k, uk in enumerate(uf):
                near = sel & (np.abs(a - uk) < 0.012)
                if near.any():
                    raw[k] = rr[near].max() + GAP
            ln = least_line_above(uf / (U_BODY + TIP), raw)
            lines.append(ln)
        lines = np.array([ln if ln is not None else [np.nan, np.nan] for ln in lines])
        bad = ~np.isfinite(lines[:, 0])
        if bad.any():
            for c in range(2):
                lines[bad, c] = np.interp(v[bad], v[~bad], lines[~bad, c])
        raw_lines = lines.copy()
        for _ in range(4):   # smooth round v; never below a line that clears the body (checked on the grid below)
            lines[1:-1] = 0.5 * lines[1:-1] + 0.25 * (lines[:-2] + lines[2:])
        G = np.zeros((NI, NJ, 3))
        R = np.zeros((NI, NJ))
        for j, vj in enumerate(v):
            for i, si in enumerate(s):
                ve = vj * (TAPER + (1 - TAPER) * min(1.0, si / 0.45))   # narrower towards the neck
                dirv = np.cos(np.radians(ve)) * Nn + np.sin(np.radians(ve)) * F
                u = si * reach[j]
                un = u / (U_BODY + TIP)
                r = max(np.interp(ve, v, lines[:, 0]) + np.interp(ve, v, lines[:, 1]) * un,
                        np.interp(ve, v, raw_lines[:, 0]) + np.interp(ve, v, raw_lines[:, 1]) * un)
                edge = max(0.0, (abs(vj - (V_FRONT - V_BACK) / 2) / (0.5 * (V_BACK + V_FRONT)) - 0.75) / 0.25)
                r += FLARE * edge ** 2 * (vj > 0)   # the front rim only (a flared back rim stood up behind the neck)
                R[i, j] = r
                lift = LIFT * max(0.0, (u - 0.75 * U_BODY) / (U_BODY + TIP - 0.75 * U_BODY)) ** 2
                G[i, j] = A0 + u * D + r * dirv + lift * Nn
        # outward normals: the grid's own, turned away from the axis
        du = np.gradient(G, axis=0)
        dv = np.gradient(G, axis=1)
        N = np.cross(du, dv)
        N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
        radial = G - (A0 + ((G - A0) @ D)[..., None] * D)
        if np.mean(np.sum(N * radial, axis=2)) < 0:
            N = -N
        m = Mesh()
        i1 = int(np.searchsorted(s, S1)) + 1
        i0 = int(np.searchsorted(s, S0)) - 1
        sheet_solid(m, G[i0:], N[i0:], THK, 'plate', 'plate_rim')                       # outer lame
        sheet_solid(m, G[:i1] + N[:i1] * STEP, N[:i1], THK, 'plate', 'plate_rim')       # inner lame, on top
        pos, t, g = m.arrays()
        if side == 'L':
            print('PLATES R cm (rows s 0, .5, 1; cols v back..front)',
                  np.round(R[[0, NI // 2, -1]][:, ::4] * 100, 1).tolist())
        key = f'pltop_{side.lower()}'
        np.savez(out_dir / f'{key}.npz', pos=pos, tri=t, grp=g, joint=f'B_{side}_Clavicle')
        fit[key] = {'centre': (A0 + 0.10 * D - 0.02 * Nn).tolist(), 'axis_start': A0.tolist(), 'axis_dir': D.tolist(),
                    'radius_min': float(R.min()), 'radius_max': float(R.max()), 'tris': len(t),
                    'joint': f'B_{side}_Clavicle', 'reach_m': [float(reach.min()), float(reach.max())]}
