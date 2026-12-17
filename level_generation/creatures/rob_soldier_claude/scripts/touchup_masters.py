"""Paint touch-ups on the round-3 A/B masters before the retexture (orchestrator 2026-12-10, from the round-3 reviews
references_hd/reviews/round3/r1-r3.md). Reads the untouched round-3 files from raw/round3_pre_touchup/ (copied there
first, so a rerun starts from them) and writes the live masters. The alpha (outline) is never changed.

- One boot-top height per tier (r1's table; the median of the four views: A 1128, B 1166). Per leg the column content
  between the trouser top (Y_HI) and the boot shaft (Y_LO) is warped vertically, piecewise linear, so the boot top
  moves from its measured row to the tier's row; trousers stretch or shrink above it, the boot below it.
- Missing turned-down cuffs (A 02, B 01): the cuff band of a view of the same tier that has one (A 01, B 02) is
  resampled into the boot top, row by row from leg edge to leg edge, and faded into the boot below.
- B 02: the left-leg stripe (image left) is straightened over y 950-1108 (the conform smear's doubled S loop and blue
  holes): the leg's outer edge strip (cloth, stripe, edge shading, 34 px) of the clean rows 870-940 is copied row by
  row at the same distance from the smoothed leg edge, feathered into the cloth inside; the boots are moved
  from crimson to B 01's brown-red (per-channel mean/std match over the leather).
- A: the grey ring round each upper arm of 01 (y 449-517, the gambeson sleeve's edge) is kept and painted onto the
  arms of 02-04 at the same row (ring_band.py; orchestrator's option b: removing it from 01 left a patched sleeve).
Usage: touchup_masters.py <references_hd dir>"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import ring_band

REF = Path(sys.argv[1])
Y_HI, Y_LO = 860, 1400
TOP = {'a': 1128, 'b': 1166}
CUFF_H = {'a': 66, 'b': 58}
RING_ARMS = {'02_back': (278, 745), '03_left': (556,), '04_right': (478,)}   # arm x near the ring row


def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(np.float64)


def save(img, p):
    Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8), 'RGBA').save(p)


def leather(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (r - b > 15) & (r > g) & ~(b < 0.6 * g)


def leg_runs(a, y=1250):
    row = a[y] > 128
    runs, x = [], 0
    while x < len(row):
        if row[x]:
            x0 = x
            while x < len(row) and row[x]:
                x += 1
            if x - x0 > 40:
                runs.append((x0, x - 1))
        x += 1
    return runs


def boot_top(img, run):
    L = leather(img[..., :3])
    cx = (run[0] + run[1]) // 2
    y = 950
    while y < 1400 and L[y, cx - 6:cx + 7].mean() <= 0.6:
        y += 1
    return y


def fill_from_inside(img, need, valid):
    """pixels in `need` take the colour of the nearest `valid` pixel"""
    if not need.any():
        return
    _, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
    img[need, :3] = img[iy[need], ix[need], :3]


def warp_top(img, run, t_old, t_new):
    """columns of one leg: [Y_HI, t_new] <- [Y_HI, t_old], [t_new, Y_LO] <- [t_old, Y_LO]"""
    if t_old == t_new:
        return
    src = img.copy()
    x0, x1 = max(run[0] - 14, 0), min(run[1] + 14, img.shape[1] - 1)
    ys = np.arange(Y_HI, Y_LO + 1, dtype=float)
    sy = np.where(ys <= t_new, Y_HI + (ys - Y_HI) * (t_old - Y_HI) / (t_new - Y_HI),
                  t_old + (ys - t_new) * (Y_LO - t_old) / (Y_LO - t_new))
    y0 = np.floor(sy).astype(int); fy = (sy - y0)[:, None]
    for c in range(3):
        col = src[:, x0:x1 + 1, c]
        img[Y_HI:Y_LO + 1, x0:x1 + 1, c] = col[y0] * (1 - fy) + col[np.minimum(y0 + 1, col.shape[0] - 1)] * fy
    sa = src[:, x0:x1 + 1, 3]
    a_from = sa[y0] * (1 - fy) + sa[np.minimum(y0 + 1, sa.shape[0] - 1)] * fy
    region = np.zeros(img.shape[:2], bool); region[Y_HI:Y_LO + 1, x0:x1 + 1] = True
    need = np.zeros_like(region); need[Y_HI:Y_LO + 1, x0:x1 + 1] = (a_from < 128) & (src[Y_HI:Y_LO + 1, x0:x1 + 1, 3] >= 128)
    valid = (src[..., 3] >= 128) & ~need
    fill_from_inside(img, need, valid)


def span(a, y, cx):
    row = a[y] > 128
    if not row[cx]:
        return None
    l = cx
    while l > 0 and row[l - 1]:
        l -= 1
    r = cx
    while r < len(row) - 1 and row[r + 1]:
        r += 1
    return l, r


def transplant_cuff(dst, drun, d_top, src, srun, s_top, s_h, d_h, fade=10):
    dcx, scx = (drun[0] + drun[1]) // 2, (srun[0] + srun[1]) // 2
    for k in range(d_h + fade):
        yd = d_top + k
        ys = s_top + min(k, d_h + fade - 1) * (s_h + fade) / (d_h + fade)
        y0 = int(np.floor(ys)); f = ys - y0
        ds, ss = span(dst[..., 3], yd, dcx), span(src[..., 3], y0, scx)
        if ds is None or ss is None:
            continue
        xs_d = np.arange(ds[0], ds[1] + 1)
        u = (xs_d - ds[0]) / max(ds[1] - ds[0], 1)
        xs_s = ss[0] + u * (ss[1] - ss[0])
        xi = np.floor(xs_s).astype(int); fx = (xs_s - xi)[:, None]
        xj = np.minimum(xi + 1, src.shape[1] - 1)
        rows = []
        for yy in (y0, min(y0 + 1, src.shape[0] - 1)):
            rows.append(src[yy, xi, :3] * (1 - fx) + src[yy, xj, :3] * fx)
        val = rows[0] * (1 - f) + rows[1] * f
        w = 1.0 if k < d_h else 1.0 - (k - d_h + 1) / (fade + 1)
        if k < 2:
            w = 0.6 + 0.2 * k
        dst[yd, xs_d, :3] = dst[yd, xs_d, :3] * (1 - w) + val * w


def match_colour(img, mask, ref, ref_mask):
    for c in range(3):
        a, b = img[..., c][mask], ref[..., c][ref_mask]
        img[..., c][mask] = (a - a.mean()) / max(a.std(), 1e-6) * b.std() + b.mean()


def boot_mask(img, run, top):
    m = np.zeros(img.shape[:2], bool)
    m[top:, max(run[0] - 14, 0):run[1] + 15] = True
    return m & leather(img[..., :3]) & (img[..., 3] >= 128)


def straighten_stripe(img, y_from=950, y_to=1108, src_rows=(870, 940), strip=34, feather=8):
    """the leg's outer edge strip (cloth, stripe and edge shading) of the clean rows, copied row by row at the same
    distance from the (smoothed) leg edge, ping-pong through the clean rows, feathered into the cloth on its inner side"""
    a = img[..., 3]
    edge = {y: np.flatnonzero(a[y, 250:520] > 128)[0] + 250 for y in range(src_rows[0], y_to + 1)}
    ys = np.arange(y_from, y_to + 1)
    e = ndimage.median_filter(np.array([edge[y] for y in ys], float), size=9, mode='nearest')
    e = ndimage.gaussian_filter1d(e, 3, mode='nearest')
    se = ndimage.gaussian_filter1d(np.array([edge[y] for y in range(*src_rows)], float), 3, mode='nearest')
    n = src_rows[1] - src_rows[0]
    src = img.copy()
    for i, y in enumerate(ys):
        k = (y - y_from) % (2 * n); k = k if k < n else 2 * n - 1 - k
        sy = src_rows[0] + k
        soft = np.flatnonzero(a[y, 250:520] > 0)[0] + 250              # semi-transparent edge pixels too
        start = min(-2, int(np.floor(soft - e[i])) - 1)
        d = np.arange(start, strip + feather + 1, dtype=float)
        xs_d = np.round(e[i]).astype(int) + d.astype(int)
        xs_s = np.maximum(se[k] + (xs_d - e[i]), se[k] + 0.5)        # left of the source edge: its edge colour
        x0 = np.floor(xs_s).astype(int); f = (xs_s - x0)[:, None]
        val = src[sy, x0, :3] * (1 - f) + src[sy, x0 + 1, :3] * f
        w = np.clip((strip + feather - d) / feather, 0, 1)[:, None] * min(1.0, (i + 1) / 12)   # eased in over 12 rows
        keep = src[y, xs_d, 3] > 0
        img[y, xs_d[keep], :3] = img[y, xs_d[keep], :3] * (1 - w[keep]) + val[keep] * w[keep]


def main():
    log = []
    for tier, folder in (('a', REF), ('b', REF / 'tier_b')):
        raw = folder / 'raw' / 'round3_pre_touchup'
        raw.mkdir(parents=True, exist_ok=True)
        imgs = {}
        for v in ('01_front', '02_back', '03_left', '04_right'):
            if not (raw / f'{v}.png').exists():
                shutil.copy2(folder / f'{v}.png', raw / f'{v}.png')
            imgs[v] = load(raw / f'{v}.png')
        if tier == 'b':
            straighten_stripe(imgs['02_back'])
            r01, r02 = leg_runs(imgs['01_front'][..., 3]), leg_runs(imgs['02_back'][..., 3])
            m01 = np.zeros(imgs['01_front'].shape[:2], bool); m02 = np.zeros_like(m01)
            for run in r01:
                m01 |= boot_mask(imgs['01_front'], run, boot_top(imgs['01_front'], run))
            for run in r02:
                m02 |= boot_mask(imgs['02_back'], run, boot_top(imgs['02_back'], run))
            match_colour(imgs['02_back'], m02, imgs['01_front'], m01)
            log.append('b 02: stripe straightened, boots matched to 01')
        if tier == 'a':
            donors = [ring_band.donor_ring(imgs['01_front'], box, dr) for box, dr in ring_band.DONORS]
            for v, xs in RING_ARMS.items():
                for gx in xs:
                    log.append(f'a {v}: ring painted {ring_band.paint_ring(imgs[v], donors, gx)}')
        # cuff donors before their own warps
        donor = {'a': '01_front', 'b': '02_back'}[tier]
        donor_img = imgs[donor].copy()
        donor_runs = leg_runs(donor_img[..., 3])
        donor_tops = [boot_top(donor_img, r) for r in donor_runs]
        donor_h = {'a': 71, 'b': 64}[tier]                              # boot_probe.py: crease - top
        for v, img in imgs.items():
            for run in leg_runs(img[..., 3]):
                t = boot_top(img, run)
                warp_top(img, run, t, TOP[tier])
                log.append(f'{tier} {v} leg {run}: boot top {t} -> {TOP[tier]}')
        for v in {'a': ['02_back'], 'b': ['01_front']}[tier]:
            img = imgs[v]
            for run in leg_runs(img[..., 3]):
                cx = (run[0] + run[1]) / 2
                j = int(np.argmin([abs((r[0] + r[1]) / 2 - cx) for r in donor_runs]))
                transplant_cuff(img, run, TOP[tier], donor_img, donor_runs[j], donor_tops[j], donor_h, CUFF_H[tier])
                log.append(f'{tier} {v} leg {run}: cuff from {donor} leg {donor_runs[j]}')
        for v, img in imgs.items():
            orig = load(raw / f'{v}.png')
            assert np.array_equal(img[..., 3], orig[..., 3]), 'alpha changed'
            save(img, folder / f'{v}.png')
    print('\n'.join(log))


main()
