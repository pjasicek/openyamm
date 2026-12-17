"""Reviewer 2: alpha, outline and part-layout measurements, masters vs input renders."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r2'
VIEWS = ['01_front', '00_three_quarter', '03_left', '02_back', '04_right']


def load(p):
    im = Image.open(p)
    return im.mode, im.size, np.asarray(im.convert('RGBA')).astype(np.int32)


def boundary(mask):
    er = ndimage.binary_erosion(mask, structure=np.ones((3, 3), bool), border_value=0)
    return mask & ~er


def boundary_offsets(a, b):
    """Directed max distance of a's boundary to b's boundary and vice versa; p99 too."""
    ba = boundary(a)
    bb = boundary(b)
    dt_b = ndimage.distance_transform_edt(~bb)
    dt_a = ndimage.distance_transform_edt(~ba)
    da = dt_b[ba]
    db = dt_a[bb]
    return float(da.max()), float(db.max()), float(np.percentile(da, 99)), float(np.percentile(db, 99))


def classes(rgba):
    r, g, b, a = rgba[..., 0], rgba[..., 1], rgba[..., 2], rgba[..., 3]
    inside = a > 127
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1)
    # ivory horn: light, low saturation, R>=G>=B roughly
    horn = inside & (mx > 110) & (sat < 0.42) & (r >= b) & ~((r > 150) & (g < 0.62 * r))
    # red skin
    red = inside & (r > 60) & (g < 0.55 * r) & (b < 0.6 * r) & ~((r > 200) & (g > 70))
    # flame / eye (orange-yellow, bright)
    flame = inside & (r > 200) & (g > 60) & (b < 0.55 * g) & (g < 0.9 * r)
    # dark hair / beard
    dark = inside & (mx < 75) & ~red
    return {'horn': horn, 'red': red, 'flame': flame, 'dark': dark}


def iou(a, b):
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 1.0


lines = []
for v in VIEWS:
    mm, ms, m = load(HEAD / f'{v}.png')
    rm, rs, r = load(HEAD / 'input_renders' / f'{v}.png')
    am = m[..., 3]
    ar = r[..., 3]
    partial = int(((am > 0) & (am < 255)).sum())
    rgb_under0 = int(((am == 0) & (m[..., :3].sum(-1) > 0)).sum())
    mk = am > 127
    rk = ar > 127
    lab_m, n_m = ndimage.label(mk, structure=np.ones((3, 3), bool))
    lab_r, n_r = ndimage.label(rk, structure=np.ones((3, 3), bool))
    sizes_m = sorted(np.bincount(lab_m.ravel())[1:].tolist(), reverse=True)
    sizes_r = sorted(np.bincount(lab_r.ravel())[1:].tolist(), reverse=True)
    xor = int((mk ^ rk).sum())
    d1, d2, p1, p2 = boundary_offsets(mk, rk)
    ys, xs = np.nonzero(mk)
    edge_touch = bool(mk[0].any() or mk[-1].any() or mk[:, 0].any() or mk[:, -1].any())
    lines.append(f'== {v}: master {mm} {ms}, input {rm} {rs}')
    lines.append(f'  alpha values partial(1..254)={partial}  rgb!=0 under alpha0={rgb_under0}  '
                 f'input partial={int(((ar > 0) & (ar < 255)).sum())}')
    lines.append(f'  IoU={iou(mk, rk):.4f}  xor px={xor}  max offset m->r={d1:.1f} r->m={d2:.1f}  '
                 f'p99 {p1:.1f}/{p2:.1f}  bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}  edge touch={edge_touch}')
    lines.append(f'  components master={n_m} {sizes_m[:6]}  input={n_r} {sizes_r[:6]}')
    cm = classes(m)
    cr = classes(r)
    for k in ('horn', 'red', 'dark', 'flame'):
        a_ = cm[k]
        b_ = cr[k]
        extra = a_ & ~b_
        lines.append(f'  {k:5s}: master {int(a_.sum()):6d} input {int(b_.sum()):6d} IoU {iou(a_, b_):.3f} '
                     f'master-only {int(extra.sum())}')
    # Save class diff maps for horn and red
    vis = np.zeros(m.shape[:2] + (3,), np.uint8)
    vis[mk] = (60, 60, 60)
    vis[cr['horn'] & cm['horn']] = (200, 200, 200)
    vis[cm['horn'] & ~cr['horn']] = (0, 255, 0)      # horn painted where input has no horn
    vis[cr['horn'] & ~cm['horn']] = (255, 0, 255)    # input horn lost
    vis[cm['red'] & cr['dark']] = (255, 0, 0)        # red painted where input is hair
    vis[cm['dark'] & cr['red']] = (0, 120, 255)      # dark painted where input is red skin (beard ok)
    Image.fromarray(vis).save(OUT / f'classdiff_{v}.png')
    # outline overlay
    ov = np.zeros(m.shape[:2] + (3,), np.uint8)
    ov[mk & rk] = (90, 90, 90)
    ov[mk & ~rk] = (255, 0, 0)
    ov[rk & ~mk] = (0, 200, 255)
    Image.fromarray(ov).save(OUT / f'outline_{v}.png')

# Red over input hair in the back view, by side
_, _, m = load(HEAD / '02_back.png')
_, _, r = load(HEAD / 'input_renders' / '02_back.png')
cm = classes(m)
cr = classes(r)
bad = cm['red'] & cr['dark']
ys, xs = np.nonzero(bad)
lines.append(f'== 02_back red over input hair: {int(bad.sum())} px')
for lo, hi in ((0, 512), (512, 1024)):
    sel = (xs >= lo) & (xs < hi)
    if sel.any():
        lines.append(f'  x{lo}-{hi}: {int(sel.sum())} px, box x{xs[sel].min()}-{xs[sel].max()} '
                     f'y{ys[sel].min()}-{ys[sel].max()}')
# row-wise width of red over hair at a few rows
for y in (600, 625, 650, 675, 700):
    row = bad[y]
    xl = np.nonzero(row[:512])[0]
    xr = np.nonzero(row[512:])[0] + 512
    lines.append(f'  y{y}: left {xl.min() if xl.size else "-"}-{xl.max() if xl.size else "-"} '
                 f'right {xr.min() if xr.size else "-"}-{xr.max() if xr.size else "-"}  '
                 f'input hair left edge {np.nonzero(r[y, :, 3] > 127)[0].min()}')

# Mirror check: 03_left vs flipped 04_right (master and input)
for tag, base in (('master', HEAD), ('input', HEAD / 'input_renders')):
    _, _, a = load(base / '03_left.png')
    _, _, b = load(base / '04_right.png')
    bf = b[:, ::-1]
    ka = a[..., 3] > 127
    kb = bf[..., 3] > 127
    both = ka & kb
    diff = np.abs(a[..., :3] - bf[..., :3]).sum(-1)[both].mean()
    lines.append(f'== mirror {tag}: alpha IoU 03 vs flip(04) {iou(ka, kb):.4f}, mean RGB diff on overlap {diff:.1f}')

# Eye and flame colours in the front master
_, _, m = load(HEAD / '01_front.png')
cm = classes(m)
fl = cm['flame']
lines.append(f'== 01_front flame px {int(fl.sum())}; mean RGB {m[..., :3][fl].mean(0).round(0).tolist()}')
for name, box in (('his right eye', (440, 640, 500, 690)), ('his left eye', (530, 640, 590, 690))):
    x0, y0, x1, y1 = box
    sub = m[y0:y1, x0:x1, :3].reshape(-1, 3)
    lum = sub.sum(1)
    top = sub[np.argsort(lum)[-40:]]
    lines.append(f'  {name} brightest-40 mean {top.mean(0).round(0).tolist()}')
fy, fx = np.nonzero(fl)
lines.append(f'  flame box x{fx.min()}-{fx.max()} y{fy.min()}-{fy.max()}')

# Halo: orange-tinted skin ring around flames (pixels within 6 px of flame, not flame, with G elevated)
near = ndimage.binary_dilation(fl, iterations=6) & ~fl & (m[..., 3] > 127)
rr, gg, bb = m[..., 0][near], m[..., 1][near], m[..., 2][near]
lines.append(f'  ring 6px around flame: n={int(near.sum())}, mean RGB {[int(rr.mean()), int(gg.mean()), int(bb.mean())]}, '
             f'share with G>0.45R and R>150: {float(((gg > 0.45 * rr) & (rr > 150)).mean()):.3f}')

text = '\n'.join(lines)
print(text)
(OUT / 'measure.txt').write_text(text + '\n')
