"""A 01's grey ring round each upper arm (the gambeson sleeve's edge, y ~449-517) painted onto the arms of A 02-04
(orchestrator 2026-12-10, option b of the round-3 ring note), imported by touchup_masters.py.

Donor: the ring of A 01 (grey core, its shaded grey and 2 px of its shadow on the sleeve, feathered), described in its
arm's own frame: d along the arm (the pinstripe direction, up), n across it, centred on the ring's centroid, lengths in
units of the sleeve's width there. Target arm: its pinstripe direction (structure tensor of the sleeve near the ring
row), its centre line where it crosses the donor ring's centroid row, its width across n from the alpha edges. Every
target pixel near that centre is mapped into the donor frame (same scale in both directions) and takes the donor's
colour by the donor's ring weight. Only pixels already opaque or soft-edged in the target are painted, so the
outline stays; vest pixels are never painted. The donor arm is the one whose slant has the same sign as the target's.
"""
import numpy as np
from scipy import ndimage

DONORS = (((100, 430, 334, 560), (0.552, -0.834)), ((690, 430, 930, 560), (-0.575, -0.818)))


def sleeve_mask(img):
    rgb, a = img[..., :3], img[..., 3]
    return ((rgb[..., 2] > rgb[..., 0] + 30) | ((rgb.min(2) > 150) & (rgb[..., 2] >= rgb[..., 0]))) & (a >= 128)


def stripe_dir(img, region, guess):
    v = ndimage.gaussian_filter(img[..., :3].mean(2), 1.5)
    gy, gx = np.gradient(v)
    J = np.array([[(gx[region] ** 2).sum(), (gx[region] * gy[region]).sum()],
                  [(gx[region] * gy[region]).sum(), (gy[region] ** 2).sum()]])
    e = np.linalg.eigh(J)[1][:, 0]
    if e @ np.asarray(guess, float) < 0:
        e = -e
    return e


def width_across(a, c, n, lim=90):
    """alpha >= 128 extent along +-n from c (the run that contains c)"""
    ext = []
    for sgn in (1, -1):
        k = 0
        while k < lim:
            x, y = c + n * sgn * (k + 1)
            if a[int(round(y)), int(round(x))] < 128:
                break
            k += 1
        ext.append(k)
    return ext[0], ext[1]


def donor_ring(src, box, direction):
    x0, y0, x1, y1 = box
    rgb, a = src[..., :3], src[..., 3]
    sat = rgb.max(2) - rgb.min(2)
    inbox = np.zeros(a.shape, bool); inbox[y0:y1, x0:x1] = True
    warm = rgb[..., 2] <= rgb[..., 0] + 4                      # the ring is warm grey, the pinstripes bluish white
    grey = (sat < 40) & (rgb.mean(2) > 110) & (a > 128) & inbox & warm
    lab, n = ndimage.label(grey)
    core = lab == 1 + int(np.argmax(ndimage.sum(grey, lab, range(1, n + 1))))
    zone = ndimage.binary_dilation(core, iterations=8)
    core |= zone & inbox & (sat < 50) & (rgb.mean(2) > 60) & (a > 0) & warm
    core = ndimage.binary_opening(core, iterations=3)          # no stubs of the stripes that meet the ring
    lab, n = ndimage.label(core)
    core = lab == 1 + int(np.argmax(ndimage.sum(core, lab, range(1, n + 1))))
    ring = ndimage.binary_dilation(core, iterations=2) & (a > 0)
    w = np.clip(ndimage.distance_transform_edt(ring) / 2.5, 0, 1)
    ys, xs = np.nonzero(ring)
    c = np.array([xs.mean(), ys.mean()])
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    nn = np.array([-d[1], d[0]])
    # sleeve width just below the ring (the ring itself stands proud of the sleeve)
    T = (xs - c[0]) * d[0] + (ys - c[1]) * d[1]
    below = c + d * (T.min() - 12)
    wp, wm = width_across(a, below, nn)
    return dict(c=c, d=d, n=nn, width=wp + wm, w=w, rgb=src[..., :3].astype(float), t=(T.min(), T.max()))


def paint_ring(img, donors, guess_x):
    """paint the ring on the arm whose centre line crosses the donors' centroid row near x = guess_x"""
    a = img[..., 3]
    sl = sleeve_mask(img)
    row = int(round(np.mean([dn['c'][1] for dn in donors])))
    runs = np.flatnonzero(sl[row])
    near = runs[np.abs(runs - guess_x) < 70]
    cx = (near.min() + near.max()) / 2
    # direction from the sleeve in a window round that point
    reg = np.zeros(a.shape, bool)
    reg[row - 60:row + 60, int(cx) - 60:int(cx) + 60] = True
    reg &= sl
    d = stripe_dir(img, reg, (0, -1))
    nn = np.array([-d[1], d[0]])
    c = np.array([cx, row], float)
    slw = np.where(ndimage.binary_closing(sl, iterations=3), 255, 0)   # sleeve only: in side views the alpha runs on into the body
    wp, wm = width_across(slw, c, nn)                 # recentre across the arm
    c = c + nn * (wp - wm) / 2
    wp, wm = width_across(slw, c, nn)
    width = wp + wm
    dn = min(donors, key=lambda q: abs(np.sign(q['d'][0]) - np.sign(d[0])))
    s = dn['width'] / width
    H, W = a.shape
    yy, xx = np.mgrid[row - 90:row + 91, int(cx) - 110:int(cx) + 111]
    U = (xx - c[0]) * nn[0] + (yy - c[1]) * nn[1]; T = (xx - c[0]) * d[0] + (yy - c[1]) * d[1]
    # the donor's ring centroid sits at its own t = 0; the target ring centred on the same image row as well
    sx = dn['c'][0] + dn['d'][0] * T * s + dn['n'][0] * U * s
    sy = dn['c'][1] + dn['d'][1] * T * s + dn['n'][1] * U * s
    ix, iy = np.clip(np.floor(sx).astype(int), 0, W - 2), np.clip(np.floor(sy).astype(int), 0, H - 2)
    fx, fy = np.clip(sx - ix, 0, 1), np.clip(sy - iy, 0, 1)

    def bil(arr):
        f2 = (lambda q: q[..., None]) if arr.ndim == 3 else (lambda q: q)
        return (arr[iy, ix] * f2((1 - fx) * (1 - fy)) + arr[iy, ix + 1] * f2(fx * (1 - fy))
                + arr[iy + 1, ix] * f2((1 - fx) * fy) + arr[iy + 1, ix + 1] * f2(fx * fy))
    wr = bil(dn['w'])
    col = bil(dn['rgb'])
    # outside the donor's arm-frame across extent the weight is 0 (avoid the donor's neighbouring vest)
    wr = np.where(np.abs(U * s) <= dn['width'] / 2 + 8, wr, 0)
    paint = (a[yy, xx] > 0) & ndimage.binary_dilation(sl, iterations=3)[yy, xx] & (wr > 0)
    t = img[yy[paint], xx[paint], :3].astype(float)
    img[yy[paint], xx[paint], :3] = t * (1 - wr[paint, None]) + col[paint] * wr[paint, None]
    return dict(centre=c.round(1).tolist(), dir=d.round(3).tolist(), width=int(width), scale=round(float(s), 3),
                px=int(paint.sum()))
