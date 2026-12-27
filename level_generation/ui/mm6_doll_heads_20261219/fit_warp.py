"""Bend a free Qwen painting of a composed pose onto the original silhouette, so no detail is cut off or smeared.

usage: python fit_warp.py <qwen.png> <target mask.png> <out.png> [--sigma 60,30,16] [--debug d.png]
       [--rigid x,y,rx,ry ...] [--grey] [--free-out free.png] [--no-shadow]

Both pictures show the same frame; the target is the pose's alpha (white on black), the painting stands on flat
magenta (prompts/backdrop_magenta.txt), or with --grey on Qwen's own grey backdrop (the magenta pass repaints the whole
picture and squeezed girld by 6 % in height, so --grey fits the painting itself). First a scale and shift, then a smooth displacement field that
moves the painting's outline onto the target's (demons on the two signed distance fields, coarse to fine). Where the
painting still ends inside the target the nearest painted colour is taken; outside the target it is grey 128.
--rigid keeps an ellipse of the target (the face) free of bending: there the field is its best scale, turn and shift,
eased in over the ellipse's rim. --rigid can be given more than once (girld: the face and the bust, whose round outline
the bending had kinked; the men: face, hands and feet, which the bending smeared). --free-out writes the moved painting
with its own silhouette as alpha (not cut to the target), so a hand kept rigid can be shown in its own shape.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage, optimize


def painted_mask(rgb):
    """The figure on a flat magenta backdrop (prompts/backdrop_magenta.txt)."""
    r, g, b = (rgb[..., c] for c in range(3))
    mask = ~((r - g > 70) & (b - g > 70) & (np.abs(r - b) < 90))
    mask = ndimage.binary_opening(mask, iterations=2)
    labels, _ = ndimage.label(mask)
    mask = labels == np.bincount(labels.ravel())[1:].argmax() + 1
    return mask


def floor_shadow(rgb, goal, reach=14):
    """Qwen's floor under the feet, which is no figure (its shadow and lighter patches; the men's prompts ask for none,
    Qwen paints them anyway): in the lowest 30 % everything farther than reach px outside the target, and inside that
    band the blue-grey shadow colour (blue above green above red, little colour for its brightness, not black). Colour
    alone took black and teal shoes and light blue stockings for shadow."""
    r, g, b = (rgb[..., c] for c in range(3))
    lum = rgb.mean(2)
    chroma = rgb.max(2) - rgb.min(2)
    low = np.zeros(lum.shape, bool)
    low[int(0.7 * lum.shape[0]):] = True
    near = ndimage.binary_dilation(goal, iterations=reach)
    shade = (b - g > 8) & (g - r > 4) & (chroma < 0.8 * lum) & (lum > 55) & (lum < 130) & ~goal
    return low & (~near | shade)


def grey_mask(rgb, goal=None):
    """The figure on Qwen's flat grey backdrop: colour away from the border's grey, or saturated. With the target
    (goal) it drops floor_shadow() pixels (the men's paintings, whose shadow was fitted into the standing shin)."""
    ring = np.concatenate([rgb[:8].reshape(-1, 3), rgb[-8:].reshape(-1, 3), rgb[:, :8].reshape(-1, 3),
                           rgb[:, -8:].reshape(-1, 3)])
    backdrop = np.median(ring, 0)
    saturation = rgb.max(2) - rgb.min(2)
    mask = (np.abs(rgb - backdrop).max(2) > 18) | (saturation > 18)
    if goal is not None:
        mask &= ~floor_shadow(rgb, goal)
    mask = ndimage.binary_opening(mask, iterations=2)
    labels, _ = ndimage.label(mask)
    mask = labels == np.bincount(labels.ravel())[1:].argmax() + 1
    holes = ndimage.binary_fill_holes(mask) & ~mask
    labels, count = ndimage.label(holes)
    sizes = ndimage.sum(holes, labels, range(1, count + 1))
    small = np.isin(labels, 1 + np.flatnonzero(sizes < 150))
    return mask | small


def solid_head(mask):
    """A gap between hair and neck is no outline to fit: solid rows from the crown down to the shoulders."""
    mask = mask.copy()
    top = np.flatnonzero(mask.any(1))[0]
    for y in range(top, int(top + 0.165 * mask.shape[0])):
        xs = np.flatnonzero(mask[y])
        mask[y, xs[0]:xs[-1] + 1] = True
    return mask


def distance(mask, reach):
    inside, outside = ndimage.distance_transform_edt(mask), ndimage.distance_transform_edt(~mask)
    return np.clip(inside - outside, -reach, reach)


def fit(source, target, sigmas):
    """Displacement (dy, dx): out(y, x) = painting(y + dy, x + dx), at half size."""
    s, t = source[::2, ::2], target[::2, ::2]
    yy, xx = np.mgrid[0:t.shape[0], 0:t.shape[1]].astype(float)
    a, b = (ndimage.gaussian_filter(v.astype(float), 4) for v in (s, t))

    def sample(p):
        return [yy * p[1] + p[3], xx * p[0] + p[2]]

    def cost(p):
        return np.abs(ndimage.map_coordinates(a, [c[::3, ::3] for c in sample(p)], order=1) - b[::3, ::3]).sum()
    start = [1, 1, 0, 0]
    simplex = [start, [1.04, 1, 0, 0], [1, 1.04, 0, 0], [1, 1, 12, 0], [1, 1, 0, 12]]
    best = optimize.minimize(cost, start, method='Nelder-Mead', options=dict(initial_simplex=simplex, maxiter=400))
    print('scale %.3f %.3f shift %.1f %.1f' % tuple(best.x))
    at = sample(best.x)
    dy, dx = at[0] - yy, at[1] - xx
    for sigma in sigmas:
        reach = max(10, sigma * 0.8)
        ds, dt = distance(s, reach), distance(t, reach)
        gy, gx = np.gradient(ndimage.gaussian_filter(ds, 1.5))
        for _ in range(60):
            where = [yy + dy, xx + dx]
            diff = ndimage.map_coordinates(ds, where, order=1, mode='nearest') - dt
            sy, sx = (ndimage.map_coordinates(g, where, order=1, mode='nearest') for g in (gy, gx))
            near = np.abs(dt) < reach
            norm = sy * sy + sx * sx + 0.15
            uy, ux = (ndimage.gaussian_filter(-diff * g / norm * near, sigma / 2) for g in (sy, sx))
            share = ndimage.gaussian_filter(near.astype(float), sigma / 2) + 0.15
            dy, dx = dy + 0.8 * uy / share, dx + 0.8 * ux / share
    return dy, dx


def stiffen(dy, dx, ellipse):
    x, y, rx, ry = (v / 2 for v in ellipse)
    yy, xx = np.mgrid[0:dy.shape[0], 0:dy.shape[1]].astype(float)
    away = np.hypot((xx - x) / rx, (yy - y) / ry)
    inside = away < 1
    u, v = xx[inside] - x, yy[inside] - y
    # one scale and turn for both axes: X + dx = a X - b Y + c, Y + dy = b X + a Y + d
    ones, none = np.ones_like(u), np.zeros_like(u)
    rows = np.vstack([np.stack([u, -v, ones, none], 1), np.stack([v, u, none, ones], 1)])
    a, b, c, d = np.linalg.lstsq(rows, np.concatenate([u + dx[inside], v + dy[inside]]), rcond=None)[0]
    print('face scale %.3f turn %.1f degrees' % (np.hypot(a, b), np.degrees(np.arctan2(b, a))))
    share = np.clip((1.45 - away) / 0.45, 0, 1)
    share = share * share * (3 - 2 * share)
    flat_x = a * (xx - x) - b * (yy - y) + c - (xx - x)
    flat_y = b * (xx - x) + a * (yy - y) + d - (yy - y)
    return dy * (1 - share) + flat_y * share, dx * (1 - share) + flat_x * share


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('qwen')
    parser.add_argument('target')
    parser.add_argument('out')
    parser.add_argument('--sigma', default='60,30,16')
    parser.add_argument('--debug')
    parser.add_argument('--rigid', action='append', default=[])
    parser.add_argument('--grey', action='store_true')
    parser.add_argument('--free-out')
    parser.add_argument('--no-shadow', action='store_true')
    args = parser.parse_args()
    goal = np.asarray(Image.open(args.target).convert('L')) > 127
    shape = goal.shape
    picture = Image.open(args.qwen).convert('RGB').resize(shape[::-1], Image.LANCZOS)
    rgb = np.asarray(picture).astype(float)
    source = grey_mask(rgb, goal if args.no_shadow else None) if args.grey else painted_mask(rgb)
    source, goal = solid_head(source), solid_head(goal)
    dy, dx = fit(source, goal, [float(v) for v in args.sigma.split(',')])
    for ellipse in args.rigid:
        dy, dx = stiffen(dy, dx, [float(v) for v in ellipse.split(',')])
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(float)
    big = [ndimage.zoom(d, (shape[0] / d.shape[0], shape[1] / d.shape[1]), order=1) * 2 for d in (dy, dx)]
    where = [yy + big[0], xx + big[1]]
    magenta = (rgb[..., 0] - rgb[..., 1] > 40) & (rgb[..., 2] - rgb[..., 1] > 40)
    core = ndimage.binary_erosion(source & ~magenta, iterations=3)
    nearest = ndimage.distance_transform_edt(~core, return_distances=False, return_indices=True)
    solid = rgb[nearest[0], nearest[1]]
    moved = np.stack([ndimage.map_coordinates(solid[..., c], where, order=1, mode='nearest') for c in range(3)], 2)
    covered = ndimage.map_coordinates(source.astype(float), where, order=1) > 0.5
    print('overlap before %.4f after %.4f' % tuple((goal & m).sum() / (goal | m).sum() for m in (source, covered)))
    soft = np.clip(ndimage.gaussian_filter(goal.astype(float), 2.5) * 3 - 1, 0, 1)[..., None]
    Image.fromarray((moved * soft + 128 * (1 - soft)).round().clip(0, 255).astype(np.uint8)).save(args.out)
    if args.free_out:
        alpha = ndimage.map_coordinates(ndimage.gaussian_filter(source.astype(float), 1), where, order=1)
        free = np.dstack([moved, alpha * 255]).round().clip(0, 255).astype(np.uint8)
        Image.fromarray(free, 'RGBA').save(args.free_out)
    if args.debug:
        show = moved.copy()
        show[~covered & goal] = (255, 0, 0)
        show[covered & ~goal] = (0, 0, 255)
        show[~covered & ~goal] = 128
        raw = rgb.copy()
        raw[~source] = (255, 0, 255)
        Image.fromarray(np.hstack([raw, show]).clip(0, 255).astype(np.uint8)).save(args.debug)


if __name__ == '__main__':
    main()
