"""Small orthographic shaded rasterizer for checking head geometry edits (no GPU): Lambert-shaded triangles with a
z-buffer, optional highlighted vertices; or textured (per-vertex UV and a texture, glTF convention v down), lit
softly. Used by ears_plan.py and head_renders_ex.py. render(P, T, view, highlight=None, px=600, box=None, UV=None,
tex=None, bg=None, cull=False: skip faces turned away)"""
import numpy as np
from PIL import Image

VIEWS = {  # (screen x axis, screen y axis, towards-camera axis) in Blender world (Z up, front -Y)
    'front': (np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, -1, 0.])),
    'left': (np.array([0, -1, 0.]), np.array([0, 0, 1.]), np.array([-1, 0, 0.])),   # camera on -X: the model's right side
    'right': (np.array([0, 1, 0.]), np.array([0, 0, 1.]), np.array([1, 0, 0.])),     # camera on +X: the model's left side
    'back': (np.array([-1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])),
    'top': (np.array([1, 0, 0.]), np.array([0, -1, 0.]), np.array([0, 0, 1.])),
}


def axes(view):
    """A named view or 'yaw:<deg>' (0 = front, 90 = the camera on the model's left, +X)."""
    if view in VIEWS:
        return VIEWS[view]
    t = np.radians(float(view.split(':')[1]))
    return np.array([np.cos(t), np.sin(t), 0.]), np.array([0, 0, 1.]), np.array([np.sin(t), -np.cos(t), 0.])


def render(P, T, view, highlight=None, px=600, box=None, UV=None, tex=None, bg=None, cull=False):
    ax, ay, az = axes(view)
    TX = None if tex is None else np.asarray(tex.convert('RGB'), float) / 255.0
    S = np.c_[P @ ax, P @ ay, P @ az]
    used = np.unique(T)
    lo = S[used, :2].min(0) if box is None else np.array(box[:2]); hi = S[used, :2].max(0) if box is None else np.array(box[2:])
    sc = (px - 20) / max(hi - lo)
    W = int((hi[0] - lo[0]) * sc) + 20; H = int((hi[1] - lo[1]) * sc) + 20
    Z = np.full((H, W), -1e9); C = np.zeros((H, W, 3))
    C[:] = (0.25, 0.25, 0.27) if bg is None else bg
    L = np.array([0.4, 0.5, 0.75]); L /= np.linalg.norm(L)
    hl = np.zeros(len(P), bool)
    if highlight is not None: hl[highlight] = True
    for t in T:
        a, b, c = S[t]
        n = np.cross(b - a, c - a); nl = np.linalg.norm(n)
        if nl < 1e-12: continue
        n /= nl
        if cull and n[2] < 0:                 # counter-clockwise outward faces turned away from the camera
            continue
        shade = 0.25 + 0.75 * abs(n @ L) if TX is None else 0.72 + 0.28 * abs(n @ L)
        col = np.array([0.95, 0.55, 0.45]) if hl[t].any() else np.array([0.8, 0.8, 0.8])
        q = np.array([[(v[0] - lo[0]) * sc + 10, H - 10 - (v[1] - lo[1]) * sc, v[2]] for v in (a, b, c)])
        x0, x1 = int(max(0, np.floor(q[:, 0].min()))), int(min(W - 1, np.ceil(q[:, 0].max())))
        y0, y1 = int(max(0, np.floor(q[:, 1].min()))), int(min(H - 1, np.ceil(q[:, 1].max())))
        if x1 < x0 or y1 < y0: continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-12: continue
        w0 = ((q[1, 1] - q[2, 1]) * (xs - q[2, 0]) + (q[2, 0] - q[1, 0]) * (ys - q[2, 1])) / d
        w1 = ((q[2, 1] - q[0, 1]) * (xs - q[2, 0]) + (q[0, 0] - q[2, 0]) * (ys - q[2, 1])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any(): continue
        z = w0 * q[0, 2] + w1 * q[1, 2] + w2 * q[2, 2]
        sub = Z[y0:y1 + 1, x0:x1 + 1]; csub = C[y0:y1 + 1, x0:x1 + 1]
        upd = m & (z > sub)
        sub[upd] = z[upd]
        if TX is None:
            csub[upd] = col * shade
        else:
            uv = UV[t]
            u = w0[upd] * uv[0, 0] + w1[upd] * uv[1, 0] + w2[upd] * uv[2, 0]
            v = w0[upd] * uv[0, 1] + w1[upd] * uv[1, 1] + w2[upd] * uv[2, 1]
            th, tw = TX.shape[:2]
            ti = np.clip((v * th).astype(int), 0, th - 1); tj = np.clip((u * tw).astype(int), 0, tw - 1)
            csub[upd] = TX[ti, tj] * shade
    return Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8))
