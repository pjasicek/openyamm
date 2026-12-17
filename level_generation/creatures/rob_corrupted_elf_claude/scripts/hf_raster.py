"""Head-fix lane: numpy orthographic rasteriser (z-buffer, smooth normals, optional texture or per-triangle colour).
render(items, view, res, span, centre) -> HxWx3 uint8. Each item: dict(P, N (or None: computed), T, UV=None, tex=None,
tcol=None (per triangle RGB), col=(r,g,b), ds=False). Views turn about y; glTF front is +z."""
import math

import numpy as np

ANGLES = {'front': 0, 'q': 40, 'ql': -40, 'left': 90, 'right': -90, 'back': 180, 'qb': 140, 'qbl': -140}


def vertex_normals(P, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def render(items, view, res=600, span=0.3, centre=(0, 1.49, 0), bg=(88, 90, 96), light=(-0.45, 0.55, 0.8),
           pitch=0.0, alpha=False, amb=0.35, key=0.75):
    th = math.radians(ANGLES[view] if isinstance(view, str) else view)
    rot = np.array([[math.cos(th), 0, -math.sin(th)], [0, 1, 0], [math.sin(th), 0, math.cos(th)]])
    if pitch:
        ph = math.radians(pitch)
        rx = np.array([[1, 0, 0], [0, math.cos(ph), -math.sin(ph)], [0, math.sin(ph), math.cos(ph)]])
        rot = rx @ rot
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    R = res
    C = np.asarray(centre, float)
    zbuf = np.full((R, R), -1e9)
    col = np.zeros((R, R, 3)) + np.array(bg, float)
    for it in items:
        P, T = it['P'].astype(float), it['T']
        N = it.get('N')
        if N is None:
            N = vertex_normals(P, T)
        Q = (P - C) @ rot.T
        NN = N.astype(float) @ rot.T
        px = (Q[:, 0] / span + 0.5) * R
        py = (0.5 - Q[:, 1] / span) * R
        UV, tex, tcol = it.get('UV'), it.get('tex'), it.get('tcol')
        base = np.array(it.get('col', (170, 165, 160)), float)
        ds = it.get('ds', False)
        for ti, t in enumerate(T):
            x0, x1, x2 = px[t]
            y0, y1, y2 = py[t]
            nf = np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]])
            if nf[2] <= 0 and not ds:
                continue
            xmin, xmax = int(max(0, math.floor(min(x0, x1, x2)))), int(min(R - 1, math.ceil(max(x0, x1, x2))))
            ymin, ymax = int(max(0, math.floor(min(y0, y1, y2)))), int(min(R - 1, math.ceil(max(y0, y1, y2))))
            if xmin > xmax or ymin > ymax:
                continue
            xs, ys = np.meshgrid(np.arange(xmin, xmax + 1) + 0.5, np.arange(ymin, ymax + 1) + 0.5)
            den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(den) < 1e-12:
                continue
            l0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den
            l1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den
            l2 = 1 - l0 - l1
            inside = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not inside.any():
                continue
            z = l0 * Q[t[0], 2] + l1 * Q[t[1], 2] + l2 * Q[t[2], 2]
            sub = zbuf[ymin:ymax + 1, xmin:xmax + 1]
            win = inside & (z > sub)
            if not win.any():
                continue
            sub[win] = z[win]
            nrm = (l0[..., None] * NN[t[0]] + l1[..., None] * NN[t[1]] + l2[..., None] * NN[t[2]])[win]
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
            if nf[2] <= 0:
                nrm = -nrm
            shade = amb + key * np.clip(nrm @ L, 0, 1)
            if tex is not None and UV is not None:
                uv = (l0[..., None] * UV[t[0]] + l1[..., None] * UV[t[1]] + l2[..., None] * UV[t[2]])[win]
                h, w = tex.shape[:2]
                ui = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
                vi = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)
                c = tex[vi, ui, :3] * np.clip(shade, 0, 1.25)[:, None]
            elif it.get('vcol') is not None:
                vc = it['vcol']
                cc = (l0[..., None] * vc[t[0]] + l1[..., None] * vc[t[1]] + l2[..., None] * vc[t[2]])[win]
                c = cc * shade[:, None]
            elif tcol is not None:
                c = np.asarray(tcol[ti], float)[None] * shade[:, None]
            else:
                c = base[None] * shade[:, None]
            col[ymin:ymax + 1, xmin:xmax + 1][win] = c
    if alpha:
        return np.clip(col, 0, 255).astype(np.uint8), zbuf > -1e8
    return np.clip(col, 0, 255).astype(np.uint8)
