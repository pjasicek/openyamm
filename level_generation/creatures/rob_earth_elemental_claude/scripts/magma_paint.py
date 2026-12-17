#!/usr/bin/env python3
"""rob_earth_elemental T2R (lane B3): the Magma tier's lava, from C's own paint. Meshy's C retexture
(retexture_body_c_v1) came back as dark basalt plates with their crack network but none of the masters' glowing veins
(0 % lava-coloured texels against 24-27 % in the masters' views), so the veins are drawn into the paint's crack
network here, as the T version did on the base (scripts/magma_mask.py's rule, on C's paint instead):
- crack strength: covered texels dark against their local mean (Gaussian radius --radius) by more than --lo, scaled to
  1 at --hi; kept in connected pieces of at least --min-px texels (pits are small dots), grown by --grow, blurred;
- colour: the lava ramp of the masters (deep orange-red at the vein edge, #ff6d35 orange, yellow-white #ffd060 at the
  core) mixed over the paint by the strength;
- the heat controls the emission mask (claude_shared/emission.py, magma_c.sh). The core band also
  sharpens the two glowing eyes against muted forehead seams.
Reads textures/rob_c_raw_graded.png (kept once as rob_c_raw_graded_prelava.png and read from there), writes
textures/rob_c_raw_graded.png, textures/rob_c_lava_mask.png (2K grey), textures/rob_c_veins.png (unramped areas)
and review/paint/c_lava.png (before | after | mask).
Usage: magma_paint.py [--radius 6] [--lo 0.08] [--hi 0.28] [--min-px 80] [--grow 2] [--blur 1.5] [--open N]
       [--density D] [--core-y lo,hi --core-grow N] [--halo R] [--stops 4 colours]"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = HERE / 'textures'
ap = argparse.ArgumentParser()
ap.add_argument('--radius', type=float, default=6)
ap.add_argument('--lo', type=float, default=0.08)
ap.add_argument('--hi', type=float, default=0.28)
ap.add_argument('--min-px', type=int, default=80)
ap.add_argument('--grow', type=int, default=2)
ap.add_argument('--blur', type=float, default=1.5)
ap.add_argument('--open', type=int, default=0)
ap.add_argument('--density', type=float, default=1.0)
ap.add_argument('--core-y', default=None, help='lo,hi: the molten core band (bind-pose height, m): veins grow wider there')
ap.add_argument('--core-grow', type=int, default=0, help='extra growth (texels) inside the core band')
ap.add_argument('--halo', type=float, default=0, help='glow halo radius (texels) of deep red onto the plate edges')
ap.add_argument('--stops', default='#8a1e06,#e0400e,#ff6d35,#ffd060', help='lava ramp edge..core (4 colours)')
a = ap.parse_args()
src, keep = T / 'rob_c_raw_graded.png', T / 'rob_c_raw_graded_prelava.png'
if not keep.exists():
    shutil.copyfile(src, keep)
img = Image.open(keep).convert('RGB')
S = img.size[0]
cov = np.load(HERE / 'work' / f'raster{S}.npz')['tri_id'] >= 0
col = np.asarray(img, np.float64) / 255
lum_img = img.convert('L')
lum = np.asarray(lum_img, np.float64) / 255
local = np.asarray(lum_img.filter(ImageFilter.GaussianBlur(a.radius)), np.float64) / 255
crack = np.clip(((local - lum) / np.maximum(local, 0.05) - a.lo) / (a.hi - a.lo), 0, 1) * cov
core = crack > 0.4
if a.open:      # thin pit lines (1-2 texels) drop out, the plate cracks are wider
    core = ndimage.binary_opening(core, iterations=a.open)
if a.density < 1:   # patches where most texels are "crack" are a pitted surface, not veins
    dens = ndimage.uniform_filter(core.astype(np.float64), 41)
    core &= dens < a.density
labels, n = ndimage.label(core, structure=np.ones((3, 3)))
sizes = ndimage.sum(core, labels, np.arange(1, n + 1))
kept = np.isin(labels, np.nonzero(sizes >= a.min_px)[0] + 1)
grown = ndimage.binary_dilation(kept, iterations=a.grow) if a.grow else kept
if a.core_y and a.core_grow:   # the masters' molten core: chest, belly, hips and thighs burn in wide seams
    lay = np.load(HERE / 'work' / 'uv_rob1.npz')
    r = np.load(HERE / 'work' / f'raster{S}.npz')
    tid, bary = r['tri_id'], r['bary']
    xyz = np.zeros((*cov.shape, 3), dtype=np.float32)
    xyz[cov] = (lay['xyz'][tid[cov]] * bary[cov, :, None]).sum(1)
    x, y, z = xyz.transpose(2, 0, 1)
    lo_y, hi_y = map(float, a.core_y.split(','))
    core_weight = np.clip((0.42 - abs(x)) / 0.14, 0, 1) * np.clip(
        np.minimum(y - lo_y, hi_y - y) / 0.14, 0, 1)
    grown |= ndimage.distance_transform_edt(~kept) <= core_weight * a.core_grow
strength = np.where(grown, np.maximum(crack, 0.6), 0.0)
strength = ndimage.gaussian_filter(strength, a.blur) * cov
# the vein core (far from the vein's edge) burns hotter
dist = ndimage.distance_transform_edt(grown)
heat = np.clip(strength * (0.55 + 0.45 * np.clip(dist / max(a.grow + 1, 1), 0, 1)), 0, 1)
if a.core_y and a.core_grow:
    # Keep the hottest fissures inside the torso. Subdue the head seams so the eyes stand out.
    brow = np.clip((y - 1.68) / 0.13, 0, 1)
    heat *= (0.64 + 0.36 * core_weight) * (1 - 0.80 * brow)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float64) / 255


stops = [(x, hexc(c)) for x, c in zip((0.0, 0.45, 0.7, 1.0), a.stops.split(','))]
xs = np.array([s[0] for s in stops])
lava = np.stack([np.interp(heat, xs, [s[1][c] for s in stops]) for c in range(3)], -1)
w = np.clip(strength * 1.4, 0, 1)[..., None]
out = col * (1 - w) + lava * w
veins = strength
if a.halo:   # the glow spills onto the plate edges as a deep red rim (the masters' lit crack walls)
    edge = ndimage.distance_transform_edt(~grown)
    rim = np.clip(1 - edge / a.halo, 0, 1) * (~grown) * cov
    rim = (rim ** 1.5 * 0.8)[..., None]
    veins = np.maximum(veins, rim[..., 0])
    out = out * (1 - rim) + hexc(a.stops.split(',')[0]) * rim
if a.core_y and a.core_grow:
    # A shallow V under the brow, in bind space to keep both sockets aligned across UV seams.
    face = np.clip((z - 0.04) / 0.045, 0, 1) * cov
    dx = (abs(x) - 0.063) / 0.036
    dy = (y - 1.873 - 0.008 * dx) / 0.013
    eye = np.hypot(dx, dy)
    socket = np.clip((2.2 - np.hypot(dx, dy * 0.54)) / 0.9, 0, 1) * face
    out *= 1 - 0.88 * socket[..., None]
    fire = np.clip((1.12 - eye) / 0.32, 0, 1) * face
    glow = np.clip((1.65 - eye) / 1.55, 0, 1) * face
    out += glow[..., None] * [0.82, 0.065, 0.006]
    out += fire[..., None] * [1.0, 0.58, 0.04]
    heat = heat ** 2 * (1 - socket) + fire
    # Preserve the deep red rim and eye sockets when the remaining stone is ramped to charcoal.
    veins = np.maximum(veins, socket)
Image.fromarray((veins * 255).round().astype(np.uint8)).save(T / 'rob_c_veins.png')
Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(src)
mask = Image.fromarray((np.clip(heat, 0, 1) * 255 + 0.5).astype(np.uint8), 'L')
mask.save(T / 'rob_c_lava_mask.png')
share = (strength[cov] > 0.5).mean() * 100
(HERE / 'review' / 'paint').mkdir(parents=True, exist_ok=True)
sheet = Image.new('RGB', (3 * 1024, 1024))
sheet.paste(img.resize((1024, 1024)), (0, 0))
sheet.paste(Image.open(src).resize((1024, 1024)), (1024, 0))
sheet.paste(mask.convert('RGB').resize((1024, 1024)), (2048, 0))
sheet.save(HERE / 'review' / 'paint' / 'c_lava.png')
print(f'LAVA {share:.1f} % of covered texels above half, {n} crack pieces, {int((sizes >= a.min_px).sum())} kept; '
      f'wrote {src.name}, rob_c_lava_mask.png, review/paint/c_lava.png')
