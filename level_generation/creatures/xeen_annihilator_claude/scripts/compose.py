#!/usr/bin/env python3
"""Annihilator texture set from the Meshy retexture (meshy/retexture_v1: 4K paint on our uv_atlas layout from the four
Codex HD masters). Run after scripts/dump_uv3d.py and scripts/bake_ao.py; grade, the kept procedural texels, ramps
and gutter fill follow in scripts/build_runtime.sh.

The Meshy parts (0 torso, 1 pelvis, 2 gun housings) keep the paint, except the two chest lights, which the paint made
purple where D2 and the masters show TEAL. The hand-built parts get clean, crisp colours from their part labels
(clean.py): barrel tubes (10) dark gunmetal with the paint's own light pattern, the muzzle plate (13) near black,
the bores (14) a lit lime green (bright floor, darker walls), the hip caps (20) the armour red; the leg tubes and joints (21, 22)
the paint brightened 1.4x (the masters' light silver; Meshy painted them mid grey); the clamp ring (11), the red band
(12), the blue cable (23) and the blades (24) keep the paint (it is right there). Hand-built parts get a flat normal (their geometry carries the hard edges).

Writes into textures/:
  annihilator_basecolor.png        2K base colour (4K Meshy paint downsampled once, Lanczos)
  annihilator_normal_1k.png        Meshy normal (+y down; tools/prepare_actor_glb.py converts it), flat on hand-built parts
  annihilator_mr_1k.png            ORM: R baked AO, G roughness (red armour 0.32-0.5, metal 0.3-0.55, lights 0.2), B 0
  annihilator_region_mask.png      1K RGBA: R red armour, G metal (silver, steel, gunmetal), B accents (purple fins,
                                   magenta lines, blue cables, purple back discs), A lights (bores, chest orb, teal chest
                                   lights, lime gun lights, yellow brow lights); padded into the gutters
  annihilator_emission_rgb.png     1K RGB emission colours of the lights (sRGB)
  annihilator_material_classes.png 1K labels: 9 metal, 4 armour (red paint), 11 accent, 6 light"""
import sys, json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as C   # noqa: E402  (rasterise: 2048 part/xyz maps)

SRC = ROOT / 'meshy/retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'
N = 2048
data = np.load(ROOT / 'work/uv3d.npz')
tri_map, xyz = C.rasterise(data, values=np.arange(len(data['part'])))
valid = tri_map >= 0
part = np.where(valid, data['part'][np.maximum(tri_map, 0)], -1)
nrm = data['normal'][np.maximum(tri_map, 0)]
LW = np.array([0.2126, 0.7152, 0.0722], np.float32)


def save(array, path, size=None, mode=None):
    image = Image.fromarray(np.clip(array * 255 + 0.5, 0, 255).astype(np.uint8), mode)
    if size:
        image = image.resize((size, size), Image.LANCZOS)
    image.save(path, optimize=True)


def hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1); c = mx - mn
    s = np.where(mx > 1e-3, c / np.maximum(mx, 1e-3), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(mx); m = c > 1e-4
    hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
    h[hr] = ((g - b)[hr] / c[hr]) % 6; h[hg] = (b - r)[hg] / c[hg] + 2; h[hb] = (r - g)[hb] / c[hb] + 4
    return h * 60, s, mx


base = np.asarray(Image.open(f'{SRC}_base_color.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
h, s, v = hsv(base)
lum = base @ LW
meshy = valid & (part <= 2)


def near(p, r):
    return np.linalg.norm(xyz - np.array(p, np.float32), axis=-1) < r


# --- lights found in the paint (Meshy parts)
purple = (s > 0.35) & (h > 250) & (h < 335) & (v > 0.3)
side_lights = (part == 0) & purple & (near((0.22, -0.15, 0.975), 0.065) | near((-0.22, -0.15, 0.975), 0.065))
side_lights = ndimage.binary_dilation(side_lights, iterations=1) & (part == 0) & (s > 0.2)
orb = (part == 0) & purple & near((0.0, -0.215, 0.835), 0.06)
yline = (part == 0) & (s > 0.4) & (h > 290) & (h < 340) & (v > 0.55) & (xyz[..., 1] < -0.05) \
    & (xyz[..., 2] > 0.85) & (xyz[..., 2] < 1.2) & ~side_lights & ~orb
lime = (part == 2) & (s > 0.35) & (h > 55) & (h < 150) & (v > 0.4)
brow = (part == 0) & (s > 0.45) & (h > 30) & (h < 70) & (v > 0.55) & (xyz[..., 2] > 1.12)
print('LIGHTS texels side', int(side_lights.sum()), 'orb', int(orb.sum()), 'yline', int(yline.sum()),
      'lime', int(lime.sum()), 'brow', int(brow.sum()))
# teal chest lights: the paint's own disc shading, the hue of D2's teal (sRGB ~ 40,200,200 at the bright centre)
teal = np.array([0.12, 0.80, 0.80], np.float32)
k = np.clip(v / np.maximum(np.percentile(v[side_lights], 90), 1e-3), 0.25, 1.15)[..., None]
base = np.where(side_lights[..., None], np.clip(teal * k, 0, 1), base)

# --- hand-built parts
red_ref = np.median(base[(part == 0) & (s > 0.6) & ((h < 15) | (h > 345)) & (v > 0.5)], 0)
print('RED reference (paint, sRGB)', (red_ref * 255).astype(int).tolist())


def relum(sel, mean, colour=None, contrast=1.0):
    """The paint's own light pattern on `sel`, as grey (or `colour`) with the given mean luminance."""
    m = float(lum[sel].mean()) if sel.any() else 1.0
    ratio = np.clip(lum / max(m, 1e-4), 0, 3) ** contrast
    col = np.ones(3, np.float32) if colour is None else np.asarray(colour, np.float32) / max(float(colour @ LW), 1e-4)
    return np.clip(col[None, None, :] * (mean * ratio)[..., None], 0, 1)


for leg_part in (21, 22):                                # leg tubes and joints: the masters' light silver steel
    sel = part == leg_part
    base = np.where(sel[..., None], np.clip(base * 1.4, 0, 0.92), base)
barrels = part == 10
base = np.where(barrels[..., None], relum(barrels, 0.17, np.array([0.92, 0.95, 1.0], np.float32), 0.8), base)
plate = part == 13
base = np.where(plate[..., None], relum(plate, 0.07, None, 0.6), base)
caps = part == 20
base = np.where(caps[..., None], relum(caps, float(red_ref @ LW), red_ref, 0.9), base)
bores = part == 14
facing = np.clip(-nrm[..., 1], 0, 1)                    # the bore floors face forward (-Y)
lime_hi = np.array([0.62, 1.0, 0.18], np.float32); lime_lo = np.array([0.08, 0.22, 0.03], np.float32)
borecol = lime_lo + (lime_hi - lime_lo) * (facing ** 2)[..., None]
base = np.where(bores[..., None], borecol, base)
save(base, OUT / 'annihilator_basecolor.png')
h, s, v = hsv(base)

# --- normal: Meshy's, flat on hand-built parts
normal = np.asarray(Image.open(f'{SRC}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
handmade = valid & (part >= 10)
normal = np.where(handmade[..., None], np.array([0.5, 0.5, 1.0], np.float32), normal)
save(normal, OUT / 'annihilator_normal_1k.png', 1024)

# --- classes and regions
lights = bores | orb | side_lights | lime | brow
red = valid & ~lights & (s > 0.45) & ((h < 22) | (h > 340))
accent = valid & ~lights & ~red & (s > 0.3) & (h > 180) & (h < 340)
metal = valid & ~lights & ~red & ~accent
print('CLASSES', {'red': int(red.sum()), 'metal': int(metal.sum()), 'accent': int(accent.sum()),
                  'lights': int(lights.sum()), 'valid': int(valid.sum())})

rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((N, N), Image.LANCZOS), np.float32) / 255
print('ROUGHNESS p10/p50/p90', np.round(np.percentile(rough[valid], [10, 50, 90]), 3).tolist())
rough = np.where(red, np.clip(rough, 0.32, 0.5), np.clip(rough, 0.3, 0.55))
rough = np.where(part == 24, np.clip(rough, 0.25, 0.4), rough)
rough = np.where(lights, 0.2, rough)
ao = np.asarray(Image.open(OUT / 'annihilator_ao_2k.png').convert('L'), np.float32) / 255
ao = np.where(lights, 1.0, ao)
save(np.stack([ao, rough, np.zeros_like(ao)], -1), OUT / 'annihilator_mr_1k.png', 1024)

chan = np.zeros((N, N, 4), np.float32)
for c, sel in enumerate((red, metal, accent, lights)):
    chan[..., c] = sel
_, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
padded = chan[iy, ix]; padded[valid] = chan[valid]
for c in range(4):
    padded[..., c] = np.where(valid, ndimage.gaussian_filter(padded[..., c], 0.6), padded[..., c])
total = padded.sum(-1, keepdims=True)
padded = np.where(total > 1e-6, padded / np.maximum(total, 1e-6), padded)
chans = [Image.fromarray((padded[..., c] * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for c in range(4)]
Image.merge('RGBA', chans).save(OUT / 'annihilator_region_mask.png')

# --- emission colours (sRGB): the lights glow in their own colour, the magenta chest line dimmer
emis = np.zeros((N, N, 3), np.float32)
emis = np.where(bores[..., None], np.array([0.55, 1.0, 0.15]) * (0.35 + 0.65 * facing ** 2)[..., None], emis)
emis = np.where(orb[..., None], np.array([1.0, 0.15, 0.85]) * np.clip(v / 0.8, 0.4, 1)[..., None], emis)
emis = np.where(side_lights[..., None], teal * np.clip(v / 0.8, 0.4, 1)[..., None], emis)
emis = np.where(yline[..., None], np.array([0.85, 0.1, 0.75]) * 0.6, emis)
emis = np.where(lime[..., None], np.array([0.6, 1.0, 0.1]) * np.clip(v, 0.4, 1)[..., None], emis)
emis = np.where(brow[..., None], np.array([1.0, 0.8, 0.1]) * np.clip(v, 0.4, 1)[..., None], emis)
emis_p = emis[iy, ix]; emis_p[valid] = emis[valid]
save(emis_p, OUT / 'annihilator_emission_rgb.png', 1024)

classes = np.zeros((N, N), np.uint8)
classes[metal] = 9; classes[red] = 4; classes[accent] = 11; classes[lights] = 6
Image.fromarray(classes, 'L').resize((1024, 1024), Image.NEAREST).save(OUT / 'annihilator_material_classes.png')
pv = np.full((N, N, 3), 255, np.uint8)
for sel, col in ((red, (220, 30, 30)), (metal, (150, 150, 160)), (accent, (130, 40, 220)), (lights, (60, 255, 60))):
    pv[sel] = col
Image.fromarray(pv).resize((1024, 1024), Image.NEAREST).save(ROOT / 'review' / 'region_classes.png')
np.save(ROOT / 'work/part_map_2k.npy', part.astype(np.int8))
np.save(ROOT / 'work/keep_map_2k.npy', (bores | side_lights).astype(np.uint8))
print('COMPOSED')
