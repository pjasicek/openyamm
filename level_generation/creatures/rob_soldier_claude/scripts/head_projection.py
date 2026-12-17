"""Orthographic projection of a tier's four head masters onto the base head (Guard #1, bind pose, work/head_before.npz),
for the seam test the head reviewers asked for (C's plate lines differ between views) and for later decal fixes.

Mapping: view direction d(theta) = FACE * (sin theta, 0, cos theta) (theta 0 front, 90 the character's left = 03_left,
180 back, 270 right), screen right r = up x d, image y down. Each master view is fitted to the head's silhouette in
that direction by its alpha box (height -> scale, box centres -> offset); fit() reports the silhouette IoU.
A surface point takes each view where that view's own depth buffer sees it, weighted max(0, n.d)^POWER; POWER 1 is a
cosine blend, larger narrows the seams. `only` limits the views that paint (e.g. plates from front/left only).

Usage (test renders): head_projection.py <masters dir> <out png> [power] [views, e.g. front,left,back,right]
  renders the projected head at 0, 45, ..., 315 degrees (the four diagonals between the cardinals) into one sheet."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
VIEWS = {'front': (0, '01_front'), 'left': (90, '03_left'), 'back': (180, '02_back'), 'right': (270, '04_right')}
UP = np.array([0.0, 1.0, 0.0])
HELM_SHARE = 0.45   # helmet = the top 45 % of the head mesh (brim included)
FACE = 1.0          # the head faces +z: the nose guard hangs at the front (review/head/proj_fit_overlay.png)


def head():
    d = np.load(HERE / 'work' / 'head_before.npz')
    pos, tri, nrm = d['pos'], d['tri'], d['nrm']
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    return pos, tri, nrm


def direction(theta, face):
    t = np.radians(theta)
    d = face * np.array([np.sin(t), 0.0, np.cos(t)])
    return d, np.cross(UP, d)


def front_faces(pos, tri, d):
    """triangles whose winding faces direction d (the engine culls the rest: the coif's outer sheet faces inward)"""
    fn = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    return fn @ d > 0


def raster(px, py, depth, tri, W, H, keep=None):
    """screen triangles -> (tri_id, bary, z) per pixel, nearest to the camera (larger depth = nearer); keep: the
    triangles drawn (back faces culled)"""
    tri_id = np.full((H, W), -1, np.int32)
    bary = np.zeros((H, W, 3), np.float32)
    zbuf = np.full((H, W), -np.inf)
    for t, (a, b, c) in enumerate(tri):
        if keep is not None and not keep[t]:
            continue
        xs_, ys_ = np.array([px[a], px[b], px[c]]), np.array([py[a], py[b], py[c]])
        x0, x1 = max(int(np.floor(xs_.min())), 0), min(int(np.ceil(xs_.max())) + 1, W)
        y0, y1 = max(int(np.floor(ys_.min())), 0), min(int(np.ceil(ys_.max())) + 1, H)
        if x1 <= x0 or y1 <= y0:
            continue
        den = (ys_[1] - ys_[2]) * (xs_[0] - xs_[2]) + (xs_[2] - xs_[1]) * (ys_[0] - ys_[2])
        if abs(den) < 1e-12:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        l0 = ((ys_[1] - ys_[2]) * (X - xs_[2]) + (xs_[2] - xs_[1]) * (Y - ys_[2])) / den
        l1 = ((ys_[2] - ys_[0]) * (X - xs_[2]) + (xs_[0] - xs_[2]) * (Y - ys_[2])) / den
        l2 = 1 - l0 - l1
        inside = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        z = l0 * depth[a] + l1 * depth[b] + l2 * depth[c]
        sub = zbuf[y0:y1, x0:x1]
        win = inside & (z > sub)
        sub[win] = z[win]
        tri_id[y0:y1, x0:x1][win] = t
        bary[y0:y1, x0:x1][win] = np.stack([l0, l1, l2], -1)[win]
    return tri_id, bary, zbuf


class Master:
    """one master view fitted to the head silhouette in its direction"""

    def __init__(self, path, theta, face, pos, tri, mirror=False):
        pic = Image.open(path).convert('RGBA')
        if mirror:                       # the head is symmetric: a side view flipped stands in for the other side
            pic = pic.transpose(Image.FLIP_LEFT_RIGHT)
        im = np.asarray(pic).astype(np.float64) / 255
        self.rgb, self.alpha = im[..., :3], im[..., 3]
        self.d, self.r = direction(theta, face)
        h, y = pos @ self.r, pos[:, 1]
        # two vertical anchors and one width: the helmet top and the brim (the widest row of the helmet) in the image
        # against the mesh's top and its widest helmet height in this direction; the brim width sets the horizontal
        # scale (the side masters are not drawn at the front's scale, review/head/proj_fit_overlay.png)
        al = self.alpha > 0.5
        rows = np.flatnonzero(al.any(1))
        y0, y1 = rows.min(), rows.max()
        upper = np.arange(y0, int(y0 + 0.62 * (y1 - y0)))
        width = np.array([np.ptp(np.flatnonzero(al[r])) if al[r].any() else 0 for r in upper])
        brim_row = upper[int(np.argmax(width))]
        cols = np.flatnonzero(al[max(brim_row - 6, 0):brim_row + 7].any(0))
        helm = y > y.max() - HELM_SHARE * (y.max() - y.min())
        edges = np.linspace(y.max() - HELM_SHARE * (y.max() - y.min()), y.max(), 41)
        best = (-1.0, None)
        for a, b in zip(edges[:-1], edges[1:]):
            sel = (y >= a) & (y < b)
            if sel.sum() > 3 and np.ptp(h[sel]) > best[0]:
                best = (np.ptp(h[sel]), (a + b) / 2, h[sel].min())
        brim_w, brim_y, brim_h0 = best
        self.sx = (cols.max() - cols.min()) / brim_w
        self.sy = (brim_row - y0) / (y.max() - brim_y)
        self.s = self.sx
        self.cy = y0 + self.sy * y.max()
        self.cx = cols.min() - self.sx * brim_h0
        H, W = self.alpha.shape
        px, py = self.pixel(pos)
        self.tri_id, _, self.zbuf = raster(px, py, pos @ self.d, tri, W, H, front_faces(pos, tri, self.d))
        sil = self.tri_id >= 0
        mask = self.alpha > 0.5
        self.iou = (sil & mask).sum() / (sil | mask).sum()

    def pixel(self, P):
        return self.cx + self.sx * (P @ self.r), self.cy - self.sy * P[..., 1]

    def sample(self, P, N, power, tol=0.004):
        """colour (n, 3) and weight (n,) of points P with normals N"""
        px, py = self.pixel(P)
        H, W = self.alpha.shape
        xi, yi = np.clip(px.astype(int), 0, W - 1), np.clip(py.astype(int), 0, H - 1)
        seen = (P @ self.d) >= self.zbuf[yi, xi] - tol
        w = np.maximum(N @ self.d, 0) ** power * seen * (self.alpha[yi, xi] > 0.5)
        x0, y0 = np.clip(np.floor(px - 0.5).astype(int), 0, W - 2), np.clip(np.floor(py - 0.5).astype(int), 0, H - 2)
        fx, fy = np.clip(px - 0.5 - x0, 0, 1)[:, None], np.clip(py - 0.5 - y0, 0, 1)[:, None]
        c = (self.rgb[y0, x0] * (1 - fx) * (1 - fy) + self.rgb[y0, x0 + 1] * fx * (1 - fy)
             + self.rgb[y0 + 1, x0] * (1 - fx) * fy + self.rgb[y0 + 1, x0 + 1] * fx * fy)
        return c, w


def facing(D, pos, tri):
    """+1 or -1: the sign whose side-view fit has the better silhouette IoU"""
    best = None
    for face in (1.0, -1.0):
        m = Master(D / '03_left.png', 90, face, pos, tri)
        if best is None or m.iou > best[1]:
            best = (face, m.iou)
    return best[0]


def masters(D, pos, tri, face, only=None):
    """only: view names that paint; 'right=left' / 'left=right' paints that side from the other side's master flipped"""
    out = {}
    for name, (theta, stem) in VIEWS.items():
        alias = [o.split('=')[1] for o in (only or []) if o.startswith(name + '=')]
        if alias:
            out[name] = Master(D / f'{VIEWS[alias[0]][1]}.png', theta, face, pos, tri, mirror=True)
        elif not only or name in only:
            out[name] = Master(D / f'{stem}.png', theta, face, pos, tri)
    return out


def blend(ms, P, N, power):
    acc, wsum = np.zeros((len(P), 3)), np.zeros(len(P))
    for m in ms.values():
        c, w = m.sample(P, N, power)
        acc += c * w[:, None]
        wsum += w
    return acc / np.maximum(wsum, 1e-9)[:, None], wsum


def render(ms, pos, tri, nrm, theta, face, power, size=520):
    d, r = direction(theta, face)
    h, y = pos @ r, pos[:, 1]
    s = size * 0.9 / max(y.max() - y.min(), h.max() - h.min())
    px = size / 2 + s * (h - (h.min() + h.max()) / 2)
    py = size / 2 - s * (y - (y.min() + y.max()) / 2)
    tri_id, bary, _ = raster(px, py, pos @ d, tri, size, size, front_faces(pos, tri, d))
    cov = tri_id >= 0
    P = (pos[tri[tri_id[cov]]] * bary[cov][:, :, None]).sum(1)
    N = (nrm[tri[tri_id[cov]]] * bary[cov][:, :, None]).sum(1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    col, wsum = blend(ms, P, N, power)
    col[wsum <= 0] = [1.0, 0.0, 1.0]                     # no view sees it: magenta
    img = np.full((size, size, 3), 0.35)
    img[cov] = col
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    D, OUT = Path(sys.argv[1]), sys.argv[2]
    power = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
    pos, tri, nrm = head()
    face = FACE
    ms = masters(D, pos, tri, face, only)
    for name, m in ms.items():
        print(f'{name}: facing {face:+.0f} scale x {m.sx:.1f} y {m.sy:.1f} px/m silhouette IoU {m.iou:.3f}')
    tiles = []
    for theta in range(0, 360, 45):
        im = render(ms, pos, tri, nrm, theta, face, power)
        ImageDraw.Draw(im).text((6, 6), f'{theta} deg  power {power:g}  {",".join(only or ["all"])}', fill=(255, 255, 0))
        tiles.append(im)
    w, h = tiles[0].size
    sheet = Image.new('RGB', (4 * w, 2 * h))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 4) * w, (i // 4) * h))
    sheet.save(OUT)
    print('WROTE', OUT)
