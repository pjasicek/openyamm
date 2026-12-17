"""Head turnaround masters -> projection sources (reviewers r1/r3 of references_hd/head, 2026-12-10):
- alpha below 16 -> 0, 240 and above -> 255 (the figure was 252-253: ~1 % see-through); RGB zeroed under alpha 0;
- enclosed see-through gaps inside the silhouette (1,410 px between the front's outer curls) filled by edge growth
  (each gap pixel takes the colour of the nearest opaque pixel), alpha 255;
- 04's mole on her RIGHT cheek painted out, and 03's just behind the nostril (2026-12-11: r1 found it sits elsewhere than
  the front's, on her left outer cheek near the jaw, so the two would paint two moles): one mole only, the front's; a
  disc filled from a ring around it with the ring's own texture (the ring shifted in);
- gentle de-specular on skin: luminance above a local mean (Gaussian 8 px) is cut by 60 % (the oily sheen on the nose,
  forehead and shoulders must not bake into the texture);
- the whole set graded 12 % darker in sRGB (same hue) to match the body paint at the neck seam (r3: skin red 164 against
  145); the white eyes keep their value.
Writes references_hd/head/clean/<name>.png. Args: none (paths fixed)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
H = Path(__file__).resolve().parents[1] / 'references_hd' / 'head'
OUT = H / 'clean'; OUT.mkdir(exist_ok=True)
MOLES = {'04_right': [(930, 501, 6)], '03_left': [(348, 517, 6)]}
GRADE = 0.88


def demole(rgb, x, y, r):
    """fill a disc from the ring r..2r around it: each disc pixel takes the pixel 2r away along its own direction,
    blended toward the ring mean so no copy seam shows"""
    yy, xx = np.mgrid[-2 * r:2 * r + 1, -2 * r:2 * r + 1]
    d = np.hypot(xx, yy)
    for oy, ox in zip(*np.nonzero(d <= r)):
        dy, dx = yy[oy, ox], xx[oy, ox]
        n = max(np.hypot(dx, dy), 1e-6); sx, sy = int(round(x + dx / n * 1.8 * r)), int(round(y + dy / n * 1.8 * r))
        if n < 1e-3: sx, sy = x + int(1.8 * r), y
        rgb[y + dy, x + dx] = rgb[sy, sx]
    sub = rgb[y - r - 1:y + r + 2, x - r - 1:x + r + 2]
    rgb[y - r - 1:y + r + 2, x - r - 1:x + r + 2] = ndimage.gaussian_filter(sub, (0.8, 0.8, 0))
    return rgb


for f in sorted(H.glob('0[1-4]_*.png')):
    im = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255
    rgb, a = im[..., :3].copy(), im[..., 3].copy()
    a[a < 16 / 255] = 0; a[a >= 240 / 255] = 1
    solid = a >= 0.5                                   # r1 counted the gaps as alpha < 128 enclosed by the figure
    holes = ndimage.binary_fill_holes(solid) & ~solid
    if holes.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
        rgb[holes] = rgb[iy[holes], ix[holes]]; a[holes] = 1
    for x, y, r in MOLES.get(f.stem, []):
        rgb = demole(rgb, x, y, r)
    # skin by hue: 15-22 deg (forehead, cheek, neck, shoulder p10-p90), the blonde hair 25-31 deg; boundary at 23.5
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue = np.degrees(np.arctan2(np.sqrt(3) * (rgb[..., 1] - rgb[..., 2]), 2 * rgb[..., 0] - rgb[..., 1] - rgb[..., 2])) % 360
    skin = (a > 0.5) & (hue > 8) & (hue < 23.5) & (sat > 0.3) & (mx < 0.95)
    skin = ndimage.binary_opening(skin, iterations=2)
    L = rgb @ np.array([0.299, 0.587, 0.114])
    base = ndimage.gaussian_filter(L, 8)
    excess = np.clip(L - base - 0.015, 0, None) * ndimage.gaussian_filter(skin.astype(np.float32), 1.5)
    L2 = L - 0.6 * excess
    rgb *= (L2 / np.maximum(L, 1e-6))[..., None]
    eye = (mx > 0.9) & (sat < 0.12) & (a > 0.5)
    g = np.where(eye, 1.0, GRADE)
    rgb = np.clip(rgb * g[..., None], 0, 1); rgb[a == 0] = 0
    Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8)).save(OUT / f.name)
    print('CLEAN', f.name, 'holes filled', int(holes.sum()), 'skin px', int(skin.sum()), 'eye px', int(eye.sum()),
          'sheen cut max', round(float((0.6 * excess).max()), 3))
