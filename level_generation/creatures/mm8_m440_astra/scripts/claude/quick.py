"""Draw a bare mesh (npz with v in mm, f) in the bind pose, or a sprite beside it. quick.py <npz> <out.png> [az,az,...] [cx,cy,cz,width]"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; sys.path.append(str(P / 'scripts'))
from PIL import Image
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)
def normals(v, f):
    if f.shape[1] == 4: f = np.vstack([f[:, [0, 1, 2]], f[:, [2, 3, 0]]])
    a, b, c = v[f].transpose(1, 0, 2); n = np.cross(b - a, c - a); r = np.zeros_like(v)
    for k in range(3): np.add.at(r, f[:, k], n)
    return unit(r), f
def draw(v, f, az, center, width, size=(700, 800), rgb=None, elev=0, ss=2, persp=0, cull=True, frgb=None, nrm=None):
    """Orthographic, millimetres; grey clay under one key light, a sky fill and cavity shading."""
    n, f = normals(v, f); n = n if nrm is None else nrm; w, h = size[0] * ss, size[1] * ss; a, e = np.radians([az, elev])
    hx = A([np.cos(a), 0, np.sin(a)]); d = A([-np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); M = np.stack([hx, np.cross(d, hx), d], 1)
    q = (v - center) @ M; 
    if persp: q[:, :2] *= (persp / np.maximum(50, persp - q[:, 2]))[:, None]
    px = q.copy(); px[:, 0] = q[:, 0] * w / width + w / 2; px[:, 1] = -q[:, 1] * w / width + h / 2
    a_, b_, c_ = px[f].transpose(1, 0, 2); u = b_ - a_; t = c_ - a_; det = u[:, 0] * t[:, 1] - u[:, 1] * t[:, 0]
    lo = np.maximum(0, np.ceil(np.minimum(np.minimum(a_, b_), c_)[:, :2])).astype(int); hi = np.minimum([w, h], np.maximum(np.maximum(a_, b_), c_)[:, :2] + 1).astype(int); dim = (hi - lo).clip(0)
    cnt = dim.prod(1) * ((det < -1e-6) if cull else (abs(det) > 1e-6)); idx = np.repeat(np.arange(len(f)), cnt); sb = np.arange(len(idx)) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    py, pxx = np.divmod(sb, dim[idx, 0]); pxx += lo[idx, 0]; py += lo[idx, 1]; x = pxx - a_[idx, 0]; y = py - a_[idx, 1]
    s = (x * t[idx, 1] - y * t[idx, 0]) / det[idx]; r = (y * u[idx, 0] - x * u[idx, 1]) / det[idx]; ok = (s >= -1e-7) & (r >= -1e-7) & (s + r <= 1 + 1e-7)
    k = idx[ok]; s = s[ok]; r = r[ok]; pix = py[ok] * w + pxx[ok]; z = a_[k, 2] + s * u[k, 2] + r * t[k, 2]; D = np.full(w * h, -1e9); np.maximum.at(D, pix, z); hit = D[pix] == z
    pix, k, s, r = pix[hit], k[hit], s[hit], r[hit]; nn = unit(np.einsum('ij,ijk->ik', np.c_[1 - s - r, s, r], n[f[k]] @ M)); 
    if not cull: nn *= np.sign(nn[:, 2:3])
    col = np.full((len(pix), 3), 176.) if rgb is None else np.einsum('ij,ijk->ik', np.c_[1 - s - r, s, r], rgb[f[k]].astype(float))
    if frgb is not None: col = frgb[k] * 255.
    L = .34 + .62 * np.maximum(nn @ unit(A([-.55, .62, .56])), 0) + .16 * np.maximum(nn @ unit(A([.9, .1, .3])), 0) + .10 * nn[:, 1].clip(0)
    img = np.empty((h * w, 3)); img[:] = np.repeat(np.linspace([146, 160, 177], [204, 210, 212], h), w, 0); G = np.zeros(w * h); D2 = D.reshape(h, w); mm = width / w
    ao = np.zeros((h, w))
    for rad in (3, 8, 20, 45):
        k_ = max(1, int(rad / mm))
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            e1 = np.roll(D2, (dy * k_, dx * k_), (0, 1)) - D2; e2 = np.roll(D2, (-dy * k_, -dx * k_), (0, 1)) - D2; l = k_ * mm; ao += (e1.clip(-l, 2 * l) + e2.clip(-l, 2 * l)).clip(0) / l
    img[pix] = np.clip(col * L[:, None] * (1 - .028 * ao.ravel()[pix, None]).clip(.35), 0, 255)
    im = Image.fromarray(img.reshape(h, w, 3).astype(np.uint8)); return im.resize(size, Image.LANCZOS)
A = np.array
if __name__ == '__main__':
    d = np.load(sys.argv[1]); v, f = d['v'], d['f']; azs = [float(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '0,45,90,135,180').split(',')]
    c = [float(q) for q in (sys.argv[4] if len(sys.argv) > 4 else '0,800,60,1700').split(',')]; ims = [draw(v, f, a, A(c[:3]), c[3], (620, 640)) for a in azs]
    n = min(3, len(ims)); s = Image.new('RGB', (622 * n, 642 * ((len(ims) + n - 1) // n)))
    for i, im in enumerate(ims): s.paste(im, (622 * (i % n), 642 * (i // n)))
    s.save(sys.argv[2])
