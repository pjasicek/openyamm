"""Numpy clay rasteriser (no GPU). render(co y-up, tri, lab, yaw, ...) -> PIL image. Camera looks along +z (front -z)."""
import numpy as np
from PIL import Image

PALETTE = np.array([[200, 200, 200], [230, 160, 120], [120, 170, 230], [230, 220, 120], [150, 220, 150], [220, 130, 200],
                    [120, 220, 220], [240, 120, 120], [170, 140, 240], [250, 190, 90], [140, 140, 140], [90, 200, 160],
                    [220, 220, 255], [255, 160, 200], [160, 120, 80], [100, 120, 200]], float)


def view_matrix(yaw, pitch=0.0):
    a = np.radians(yaw); c, s = np.cos(a), np.sin(a)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    p = np.radians(pitch); cp, sp = np.cos(p), np.sin(p)
    Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return Rp @ R


def render(co, tri, lab=None, yaw=0.0, size=600, pitch=0.0, frame=None, colors=None, bg=60.0):
    """frame: (cx, cy, span) in view units; None fits the mesh."""
    S = size
    V = co @ view_matrix(yaw, pitch).T
    if frame is None:
        lo, hi = V.min(0), V.max(0); span = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.04; cx, cy = (lo + hi)[:2] / 2
    else:
        cx, cy, span = frame
    px = (V[:, 0] - cx) / span * S + S / 2
    py = S / 2 - (V[:, 1] - cy) / span * S
    z = V[:, 2]
    zb = np.full((S, S), np.inf); img = np.full((S, S, 3), bg)
    t0, t1, t2 = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    nrm = np.cross(t1 - t0, t2 - t0); nl = np.linalg.norm(nrm, axis=1) + 1e-12; nrm /= nl[:, None]
    L = np.array([-0.4, 0.6, -0.7]); L /= np.linalg.norm(L)
    shade = 0.25 + 0.75 * np.abs(nrm @ L)
    back = nrm[:, 2] > 0
    if colors is not None:
        col = np.asarray(colors, float)
    elif lab is not None and lab.max() > 0:
        col = PALETTE[lab % len(PALETTE)]
    else:
        col = np.tile([200.0, 200, 200], (len(tri), 1))
    X = np.stack([px[tri], py[tri]], 2)
    for i in range(len(tri)):
        (ax, ay), (bx, by), (cx_, cy_) = X[i]
        x0, x1 = int(max(min(ax, bx, cx_), 0)), int(min(max(ax, bx, cx_) + 1, S))
        y0, y1 = int(max(min(ay, by, cy_), 0)), int(min(max(ay, by, cy_) + 1, S))
        if x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(d) < 1e-12: continue
        w0 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / d
        w1 = ((cy_ - ay) * (gx - cx_) + (ax - cx_) * (gy - cy_)) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        zz = w0 * z[tri[i, 0]] + w1 * z[tri[i, 1]] + w2 * z[tri[i, 2]]
        sub = zb[y0:y1, x0:x1]; m &= zz < sub
        if not m.any(): continue
        sub[m] = zz[m]
        img[y0:y1, x0:x1][m] = col[i] * shade[i] * (0.8 if back[i] else 1.0)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def fit_frame(co_list, yaw, pitch=0.0):
    V = np.vstack([c @ view_matrix(yaw, pitch).T for c in co_list])
    lo, hi = V.min(0), V.max(0)
    return ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1]) * 1.04)
