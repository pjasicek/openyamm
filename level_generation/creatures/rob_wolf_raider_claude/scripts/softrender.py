"""Tiny offline z-buffer renderer (numpy + PIL) for quick looks while iterating, not for review: orthographic view,
flat Lambert shading per triangle, back faces tinted red, optional per-triangle colours.
render(V, T, direction, up, out_png, colours=None, size=700, frame_pts=None, margin=1.1)"""
import numpy as np
from PIL import Image


def _frame(direction, up):
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    u = np.asarray(up, float)
    right = -np.cross(d, u)
    right /= np.linalg.norm(right)
    cu = np.cross(right, -d)
    return d, right, cu


def render(V, T, direction, up, out_png, colours=None, size=700, frame_pts=None, margin=1.1, light=None,
           smooth=False, ids=False):
    """ids: also return the triangle seen at each pixel (-1 none) and the facing flags: (png, ids, facing)."""
    d, right, cu = _frame(direction, up)
    if smooth:
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        vn = np.zeros_like(V)
        for c in range(3):
            np.add.at(vn, T[:, c], fn)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-15)
    F = V if frame_pts is None else frame_pts
    x, y = F @ right, F @ cu
    cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
    span = max(x.max() - x.min(), y.max() - y.min()) * margin
    sc = size / span
    X = (V @ right - cx) * sc + size / 2
    Y = size / 2 - (V @ cu - cy) * sc
    Z = V @ d                          # larger = nearer the camera
    img = np.full((size, size, 3), 50, np.float64)
    zb = np.full((size, size), -np.inf)
    idb = np.full((size, size), -1, np.int64)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(B - A, C - A)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15)
    facing = n @ d > 0
    L = np.asarray(light if light is not None else d + cu * 0.5 + right * 0.3, float)
    L /= np.linalg.norm(L)
    shade = np.abs(n @ L) * 0.75 + 0.25
    base = np.tile([0.72, 0.72, 0.74], (len(T), 1)) if colours is None else np.asarray(colours, float)
    col = base * shade[:, None]
    col[~facing] = col[~facing] * 0.5 + np.array([0.6, 0.05, 0.05]) * 0.5
    for k in range(len(T)):
        i0, i1, i2 = T[k]
        xs = np.array([X[i0], X[i1], X[i2]])
        ys = np.array([Y[i0], Y[i1], Y[i2]])
        x0, x1 = max(int(np.floor(xs.min())), 0), min(int(np.ceil(xs.max())), size - 1)
        y0, y1 = max(int(np.floor(ys.min())), 0), min(int(np.ceil(ys.max())), size - 1)
        if x0 > x1 or y0 > y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12:
            continue
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any():
            continue
        z = w0 * Z[i0] + w1 * Z[i1] + w2 * Z[i2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        upd = m & (z > sub)
        sub[upd] = z[upd]
        idb[y0:y1 + 1, x0:x1 + 1][upd] = k
        if smooth:
            nn = w0[..., None] * vn[i0] + w1[..., None] * vn[i1] + w2[..., None] * vn[i2]
            nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-15)
            sh = np.abs(nn @ L) * 0.75 + 0.25
            c = base[k] * sh[..., None]
            if not facing[k]:
                c = c * 0.5 + np.array([0.6, 0.05, 0.05]) * 0.5
            img[y0:y1 + 1, x0:x1 + 1][upd] = c[upd] * 255
        else:
            img[y0:y1 + 1, x0:x1 + 1][upd] = col[k] * 255
    if out_png is not None:
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out_png)
    if ids:
        return out_png, idb, facing
    return out_png
