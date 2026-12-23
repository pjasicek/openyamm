"""Put a cuff on an arm layer square to the arm's own axis, straightened from a source cuff.

usage: python girld_mm6/band_wrap.py <layer.png> <source.png> <out.png> --lines "x:y,...;x:y,...;x:y,...;x:y,..."
       --axis a0,a1 --at t0,t1 --base b0,b1 [--levels 0,0.16,0.865,1] [--span 0.03,0.955]

The user marked girld's cuffs as crooked ("schief am Arm"): Qwen's cuff on the hanging arm (lhu, lhd) has rims that
rise to the right and are not parallel, and band_copy.py put it row by row onto the tilted hip arm (lho), so there
its rims ran level instead of across the arm; its bright rim ends reached the hip arm's dark-shaded outline, which
read as a corner, and the pale skin line under the lower rim came along.

The source cuff is given by four lines across the source arm (--lines, each a polyline x:y in source pixels, x
increasing): top of the upper rim, bottom of the upper rim, top of the lower rim, bottom of the lower rim. They map to
the band's own height fractions --levels, so the straightened rims keep one thickness. Across the arm u runs from the
source arm's left outline (0) to its right one (1), row by row; the band itself only spans --span of that (Qwen left
a skin pixel beside it), and the target's outline maps onto the band's own edges.

On the target the arm's axis is a line fitted to the midline of its outline over rows a0..a1. Positions along it are
given as rows where the axis crosses them: the band runs from the perpendicular through axis row t0 to the one
through t1, its rims square to the axis. Across the arm u is measured along each perpendicular between the arm's
outline. Between the perpendiculars through b0 and b1 (which must enclose the old cuff) the arm first gets bare skin:
at each u the colours on b0's and b1's perpendiculars, blended. The band takes on the target arm's shading across
it: each u is scaled by the target skin's brightness there (on b0's and b1's perpendiculars) over the source skin's
just above and below its cuff, both relative to their middle. Pixels are supersampled 4x4, so the rims are
anti-aliased; the alpha stays.
"""
import argparse

import numpy as np
from PIL import Image

SUB = 4


def polyline(text):
    points = np.array([[float(v) for v in p.split(':')] for p in text.split(',')])
    return lambda x: np.interp(x, points[:, 0], points[:, 1])


def premultiplied(image):
    return np.concatenate([image[..., :3] * image[..., 3:] / 255, image[..., 3:]], axis=-1)


def sample(pre, x, y):
    """Bilinear sample of a premultiplied image at float coords; returns straight RGB and alpha."""
    h, w = pre.shape[:2]
    x = np.clip(x - 0.5, 0, w - 1.001)
    y = np.clip(y - 0.5, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    v = (pre[y0, x0] * (1 - fx) * (1 - fy) + pre[y0, x0 + 1] * fx * (1 - fy)
         + pre[y0 + 1, x0] * (1 - fx) * fy + pre[y0 + 1, x0 + 1] * fx * fy)
    alpha = v[..., 3:]
    return v[..., :3] * 255 / np.maximum(alpha, 1e-3), alpha[..., 0]


def row_edges(alpha):
    """Left and right outline of each row to a fraction of a pixel (NaN where empty)."""
    left = np.full(alpha.shape[0], np.nan)
    right = np.full(alpha.shape[0], np.nan)
    for y, row in enumerate(alpha):
        xs = np.nonzero(row >= 128)[0]
        if len(xs):
            left[y] = xs[0] - row[:xs[0]].sum() / 255 + (1 - row[xs[0]] / 255)
            right[y] = xs[-1] + 1 + row[xs[-1] + 1:].sum() / 255 - (1 - row[xs[-1]] / 255)
    return left, right


class Frame:
    """The target arm's axis: s along it (0 at axis row a0), q across it (positive to the right)."""

    def __init__(self, alpha, a0, a1):
        left, right = row_edges(alpha)
        rows = np.arange(a0, a1 + 1)
        mid = (left[rows] + right[rows]) / 2
        k, c = np.polyfit(rows, mid, 1)
        self.k, self.c, self.a0 = k, c, a0
        norm = np.hypot(k, 1)
        self.d = np.array([k, 1]) / norm
        self.n = np.array([1, -k]) / norm
        self.origin = np.array([k * a0 + c, a0])
        self.alpha = alpha
        # the arm's outline along each perpendicular, on a grid of s
        self.s_grid = np.arange(-40, 160, 0.25)
        qs = np.arange(-40, 40, 0.05)
        self.q_left = np.full(len(self.s_grid), np.nan)
        self.q_right = np.full(len(self.s_grid), np.nan)
        h, w = alpha.shape
        for i, s in enumerate(self.s_grid):
            px = self.origin[0] + s * self.d[0] + qs * self.n[0]
            py = self.origin[1] + s * self.d[1] + qs * self.n[1]
            ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
            ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
            a = np.zeros(len(qs))
            a[ok] = alpha[iy[ok], ix[ok]]
            inside = np.nonzero(a >= 128)[0]
            if len(inside):
                self.q_left[i] = qs[inside[0]]
                self.q_right[i] = qs[inside[-1]] + 0.05

    def s_of_row(self, row):
        return (row - self.a0) * np.hypot(self.k, 1)

    def to_frame(self, x, y):
        rx, ry = x - self.origin[0], y - self.origin[1]
        return rx * self.d[0] + ry * self.d[1], rx * self.n[0] + ry * self.n[1]

    def to_image(self, s, q):
        return (self.origin[0] + s * self.d[0] + q * self.n[0], self.origin[1] + s * self.d[1] + q * self.n[1])

    def u_of(self, s, q):
        ql = np.interp(s, self.s_grid, self.q_left)
        qr = np.interp(s, self.s_grid, self.q_right)
        return (q - ql) / np.maximum(qr - ql, 1e-3)

    def q_of(self, s, u):
        ql = np.interp(s, self.s_grid, self.q_left)
        qr = np.interp(s, self.s_grid, self.q_right)
        return ql + u * (qr - ql)


def source_point(lines, levels, src_left, src_right, u, v):
    """Source pixel coords of band point (u across, v along), iterating between row edges and the rim lines."""
    seg = np.clip(np.searchsorted(levels, v, side='right') - 1, 0, len(levels) - 2)
    f = (v - levels[seg]) / (levels[seg + 1] - levels[seg])
    rows = np.arange(len(src_left))
    y = np.full(np.shape(u), 50.0)
    for _ in range(4):
        x = np.interp(y, rows, src_left) + u * (np.interp(y, rows, src_right) - np.interp(y, rows, src_left))
        top = np.choose(seg, [line(x) for line in lines[:-1]])
        bottom = np.choose(seg, [line(x) for line in lines[1:]])
        y = top + f * (bottom - top)
    return x, y


def shading(us, target_profiles, source_profiles):
    """Per-u brightness ratio of the target arm's skin to the source arm's, each relative to its middle."""
    def relative(profiles):
        light = np.mean([p.mean(axis=1) for p in profiles], axis=0)
        middle = np.median(light[(us > 0.35) & (us < 0.65)])
        return light / middle
    ratio = relative(target_profiles) / relative(source_profiles)
    return np.clip(np.convolve(np.pad(ratio, 2, mode='edge'), np.ones(5) / 5, mode='valid'), 0.5, 1.3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('layer')
    parser.add_argument('source')
    parser.add_argument('out')
    parser.add_argument('--lines', required=True)
    parser.add_argument('--levels', default='0,0.16,0.865,1')
    parser.add_argument('--axis', required=True)
    parser.add_argument('--at', required=True)
    parser.add_argument('--base', required=True)
    parser.add_argument('--span', default='0.03,0.955')
    args = parser.parse_args()
    image = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
    source = np.asarray(Image.open(args.source).convert('RGBA')).astype(float)
    lines = [polyline(t) for t in args.lines.split(';')]
    levels = np.array([float(v) for v in args.levels.split(',')])
    src_left, src_right = row_edges(source[..., 3])
    ok = ~np.isnan(src_left)
    rows = np.arange(len(src_left))
    src_left = np.interp(rows, rows[ok], src_left[ok])
    src_right = np.interp(rows, rows[ok], src_right[ok])
    a0, a1 = (int(v) for v in args.axis.split(','))
    frame = Frame(image[..., 3], a0, a1)
    t0, t1 = (frame.s_of_row(float(v)) for v in args.at.split(','))
    b0, b1 = (frame.s_of_row(float(v)) for v in args.base.split(','))
    span0, span1 = (float(v) for v in args.span.split(','))
    pre = premultiplied(image)
    src_pre = premultiplied(source)
    us = np.linspace(0, 1, 41)
    target_skin = [sample(pre, *frame.to_image(np.full(us.shape, b), frame.q_of(b, us)))[0] for b in (b0, b1)]
    top = int(np.floor(min(lines[0](np.arange(source.shape[1])))))
    bottom = int(np.ceil(max(lines[-1](np.arange(source.shape[1])))))
    source_skin = []
    for row in (top - 3, top - 2, bottom + 3, bottom + 4):
        xs = src_left[row] + us * (src_right[row] - src_left[row])
        source_skin.append(sample(src_pre, xs, np.full(us.shape, row + 0.5))[0])
    ratio = shading(us, target_skin, source_skin)
    print('shading at u = 0, 0.5, 1:', ' '.join(f'{v:.2f}' for v in ratio[[0, 20, 40]]))

    h, w = image.shape[:2]
    out = image.copy()
    offsets = (np.arange(SUB) + 0.5) / SUB
    changed = 0
    for y in range(h):
        for x in range(w):
            if image[y, x, 3] == 0:
                continue
            sx = (x + offsets[None, :]).repeat(SUB, 0).ravel()
            sy = (y + offsets[:, None]).repeat(SUB, 1).ravel()
            s, q = frame.to_frame(sx, sy)
            if s.max() < b0 or s.min() > b1:
                continue
            u = np.clip(frame.u_of(s, q), 0.02, 0.98)
            colours = np.empty((len(s), 3))
            # bare skin between the base perpendiculars, the original elsewhere
            in_base = (s >= b0) & (s <= b1)
            colours[~in_base] = image[y, x, :3]
            if in_base.any():
                ub = u[in_base]
                above, _ = sample(pre, *frame.to_image(np.full(ub.shape, b0), frame.q_of(b0, ub)))
                below, _ = sample(pre, *frame.to_image(np.full(ub.shape, b1), frame.q_of(b1, ub)))
                t = ((s[in_base] - b0) / (b1 - b0))[:, None]
                colours[in_base] = above * (1 - t) + below * t
            in_band = (s >= t0) & (s <= t1)
            if in_band.any():
                v = (s[in_band] - t0) / (t1 - t0)
                u_src = span0 + u[in_band] * (span1 - span0)
                px, py = source_point(lines, levels, src_left, src_right, u_src, v)
                band, _ = sample(src_pre, px, py)
                colours[in_band] = band * np.interp(u[in_band], us, ratio)[:, None]
            out[y, x, :3] = colours.mean(axis=0)
            changed += 1
    print(f'axis slope {frame.k:+.3f} px/row; band rows {args.at} on the axis; {changed} px changed')
    Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)


if __name__ == '__main__':
    main()
