"""T2R face graft: a small numpy z-buffer rasteriser (orthographic, textured or flat colour, Lambert + ambient) for
review images without a Blender slot.
render(V, T, colours or (UV, image), view yaw degrees, centre, span metres, size px) -> HxWx3 uint8"""
import numpy as np


def rot_yaw(yaw_deg, pitch_deg=0.0):
    a = np.radians(yaw_deg)
    p = np.radians(pitch_deg)
    # camera looks along -forward; the model faces +z (glTF). yaw 0 = front view, 90 = from the model's +x side
    Ry = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(p), -np.sin(p)], [0, np.sin(p), np.cos(p)]])
    return Rx @ Ry


def render(V, T, yaw, centre, span, size=512, colour=None, uv=None, image=None, bg=(70, 72, 78), pitch=0.0,
           light=(0.35, 0.55, 0.75), ambient=0.35, out=None, zbuf=None, two_sided=True, idbuf=None, id_offset=0,
           smooth=False):
    """V (n,3) model space, T (m,3). colour: (m,3) per triangle 0..1 or a single rgb; uv (n,2) + image (HxWx3 float
    0..1) textured. out/zbuf: draw into an existing image/depth (several meshes in one view)."""
    R = rot_yaw(yaw, pitch)
    P = (V - centre) @ R.T            # x right, y up, z toward camera
    H = W = size
    sc = size / span
    sx = W / 2 + P[:, 0] * sc
    sy = H / 2 - P[:, 1] * sc
    sz = P[:, 2]
    if out is None:
        out = np.zeros((H, W, 3), np.float64)
        out[:] = np.array(bg) / 255.0
        zbuf = np.full((H, W), -np.inf)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    N = np.cross(B - A, C - A)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    Nv = N @ R.T
    shade = Nv @ L
    if two_sided:
        shade = np.abs(shade)
    shade = ambient + (1 - ambient) * np.clip(shade, 0, 1)
    if smooth:
        # area-weighted vertex normals in view space, welded by position (two-sided: |n.L|)
        _, wid = np.unique(V.round(6), axis=0, return_inverse=True)
        wid = wid.ravel()
        VN = np.zeros((wid.max() + 1, 3))
        Nraw = np.cross(B - A, C - A)
        for j in range(3):
            np.add.at(VN, wid[T[:, j]], Nraw)
        VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)
        VNv = VN[wid] @ R.T
    if image is not None:
        ih, iw = image.shape[:2]
    for k in range(len(T)):
        i0, i1, i2 = T[k]
        xs = np.array([sx[i0], sx[i1], sx[i2]])
        ys = np.array([sy[i0], sy[i1], sy[i2]])
        x0, x1 = max(int(np.floor(xs.min())), 0), min(int(np.ceil(xs.max())), W - 1)
        y0, y1 = max(int(np.floor(ys.min())), 0), min(int(np.ceil(ys.max())), H - 1)
        if x0 > x1 or y0 > y1:
            continue
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any():
            continue
        z = w0 * sz[i0] + w1 * sz[i1] + w2 * sz[i2]
        zb = zbuf[y0:y1 + 1, x0:x1 + 1]
        m &= z > zb
        if not m.any():
            continue
        zb[m] = z[m]
        if idbuf is not None:
            idbuf[y0:y1 + 1, x0:x1 + 1][m] = k + id_offset
        if image is not None:
            u = w0[m] * uv[i0, 0] + w1[m] * uv[i1, 0] + w2[m] * uv[i2, 0]
            v = w0[m] * uv[i0, 1] + w1[m] * uv[i1, 1] + w2[m] * uv[i2, 1]
            px = np.clip((u % 1.0) * iw, 0, iw - 1).astype(int)
            py = np.clip((v % 1.0) * ih, 0, ih - 1).astype(int)
            col = image[py, px]
        else:
            c = np.asarray(colour, float)
            col = c[k] if c.ndim == 2 else c
        if smooth:
            n = w0[m, None] * VNv[i0] + w1[m, None] * VNv[i1] + w2[m, None] * VNv[i2]
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            s = n @ L
            s = np.abs(s) if two_sided else s
            sh = (ambient + (1 - ambient) * np.clip(s, 0, 1))[:, None]
        else:
            sh = shade[k]
        out[y0:y1 + 1, x0:x1 + 1][m] = col * sh
    return out, zbuf


def to_u8(img):
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)
