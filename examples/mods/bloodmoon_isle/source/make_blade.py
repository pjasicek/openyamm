#!/usr/bin/env python3
"""The Moonsilver Blade's art, made from the game's Iron Longsword (item001), whose shape, paperdoll offsets and
ground model size the blade keeps:

- the inventory icon: the shipped assets_dev/engine/icons_x2/item001.png retouched into
  <mod>/assets/icons_x2/bloodmoon_isle_moonsilver.png: the rusty blade turned pale moon silver with a cold blue
  cast, the copper guard and pommel ring polished silver, the grip wrapped in crimson leather and a faint crimson
  gem set into the pommel;
- the ground model: assets_source/engine/world_items/models/item_item001.glb with its base colour recoloured the same
  way (blade silver-blue, brass fittings silver, leather grip crimson), written to <out.glb> for
  tools/install_model.py --mod ... --world-items.

    python3 make_blade.py <out.glb> [--icon <png>] [--preview <png>]

--icon defaults to the mod's assets/icons_x2/bloodmoon_isle_moonsilver.png; --preview writes the shipped icon and
the new one side by side at 1x and 4x.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import glb

ICON_NAME = 'bloodmoon_isle_moonsilver'
# Ramps as (dark, light) sRGB hues; brightness comes from the original pixels (glb.tone_colors).
SILVER_BLADE = ((92, 110, 150), (240, 246, 255))
SILVER_FITTING = ((70, 76, 96), (238, 242, 250))
CRIMSON_LEATHER = ((30, 4, 8), (130, 34, 40))


def recolor(pixels, weight, ramp, gain=1.0, lift=0.0):
    """Recolour sRGB pixels inside a weight (0..1) to a hue ramp, keeping each pixel's luminance (times gain, plus a
    lift that pales dark pixels)."""
    linear = glb.srgb_to_linear(pixels[..., :3])
    luminance = linear @ glb.LUMA
    t = np.clip(luminance / max(float(np.percentile(luminance[weight > 0.5], 99)), 1e-3), 0, 1) \
        if (weight > 0.5).any() else luminance
    dark = glb.srgb_to_linear(np.array(ramp[0]) / 255)
    light = glb.srgb_to_linear(np.array(ramp[1]) / 255)
    hue = dark * (1 - t[..., None]) + light * t[..., None]
    target = luminance * gain + lift
    color = np.clip(hue * (target / np.maximum(hue @ glb.LUMA, 1e-6))[..., None], 0, 1)
    out = linear * (1 - weight[..., None]) + color * weight[..., None]
    result = pixels.copy()
    result[..., :3] = glb.linear_to_srgb(out)
    return result


def polish(pixels, mask, rows=21, keep=0.3):
    """Smooth out rust and nicks along a blade: each pixel's luminance moves towards the average of its column over
    `rows` rows inside the mask, keeping `keep` of its own detail; the bevel's shading across the blade stays."""
    linear = glb.srgb_to_linear(pixels[..., :3])
    luminance = linear @ glb.LUMA
    weight = mask.astype(float)
    kernel = np.ones(rows) / rows
    blur = lambda image: np.apply_along_axis(lambda column: np.convolve(column, kernel, mode='same'), 0, image)
    average = blur(luminance * weight) / np.maximum(blur(weight), 1e-6)
    target = average * (1 - keep) + luminance * keep
    scaled = np.clip(linear * (target / np.maximum(luminance, 1e-6))[..., None], 0, 1)
    result = pixels.copy()
    result[..., :3] = np.where(mask[..., None], glb.linear_to_srgb(scaled), pixels[..., :3])
    return result


def make_icon(core, out_path, preview_path):
    source = core / 'assets_dev' / 'engine' / 'icons_x2' / 'item001.png'
    icon = np.asarray(Image.open(source).convert('RGBA'), np.float64) / 255
    height, width = icon.shape[:2]
    alpha = icon[..., 3]
    opaque_width = (alpha > 0.5).sum(1)
    # The parts by row: the blade down to the guard, the guard (the wide rows below the blade), the grip, the pommel
    # ring (the rows that widen again at the bottom). Measured on item001's x2 icon (56 x 300).
    rows = np.arange(height)
    guard_top = int(np.argmax((rows > height * 0.7) & (opaque_width >= 20)))
    guard_bottom = guard_top + int(np.argmax(opaque_width[guard_top:] < 20)) - 1
    widening = np.where((rows > guard_bottom + 20) & (opaque_width >= 14))[0]
    pommel_top = int(widening.min()) if len(widening) else height
    part = np.zeros((height, width), int)                 # 0 blade, 1 fittings, 2 grip
    part[guard_top:guard_bottom + 1] = 1
    part[guard_bottom + 1:pommel_top] = 2
    part[pommel_top:] = 1
    _hue, saturation, value = glb.hsv(icon[..., :3])
    blade = (part == 0) * (alpha > 0)
    fittings = (part == 1) * (alpha > 0)
    # The grip's copper bands are fittings too: the brighter, less red pixels of the grip rows.
    grip = (part == 2) * (alpha > 0)
    result = recolor(polish(icon, blade > 0), blade.astype(float), SILVER_BLADE, gain=1.7, lift=0.04)
    result = recolor(result, fittings.astype(float), SILVER_FITTING, gain=1.6, lift=0.02)
    result = recolor(result, grip.astype(float), CRIMSON_LEATHER, gain=0.3)

    # The gem: the dark hollow inside the pommel ring, filled with a crimson stone lit from the upper left.
    ring = (rows[:, None] >= pommel_top) & (alpha > 0.5)
    ys, xs = np.nonzero(ring)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    radius = min(ys.max() - ys.min(), xs.max() - xs.min()) * 0.26
    yy, xx = np.mgrid[0:height, 0:width]
    distance = np.hypot(yy - cy, xx - cx) / radius
    gem = np.clip(1.4 - distance, 0, 1) * ring * (value < 0.55)
    gem = np.clip(gem * 1.6, 0, 1)
    shine = np.clip(1 - np.hypot(yy - (cy - radius * 0.35), xx - (cx - radius * 0.35)) / (radius * 0.45), 0, 1)
    stone = np.zeros((height, width, 3))
    stone[...] = np.array([150, 14, 24]) / 255
    glint = np.array([1, 0.75, 0.75]) * shine[..., None] * 0.7
    stone = stone * (0.55 + 0.45 * np.clip(1 - distance, 0, 1))[..., None] + glint
    result[..., :3] = result[..., :3] * (1 - gem[..., None]) + np.clip(stone, 0, 1) * gem[..., None]
    print(f'icon parts: guard rows {guard_top}-{guard_bottom}, pommel from row {pommel_top}, gem at '
          f'({cx:.1f}, {cy:.1f}) r {radius:.1f}')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(result, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out_path)
    print(f'wrote {out_path}')
    if preview_path:
        before = Image.open(source).convert('RGBA')
        after = Image.open(out_path).convert('RGBA')
        sheet = Image.new('RGBA', (width * 10 + 60, height * 4 + 20), (58, 48, 40, 255))
        sheet.alpha_composite(before, (10, 10))
        sheet.alpha_composite(after, (width + 20, 10))
        sheet.alpha_composite(before.resize((width * 4, height * 4), Image.NEAREST), (width * 2 + 30, 10))
        sheet.alpha_composite(after.resize((width * 4, height * 4), Image.NEAREST), (width * 6 + 40, 10))
        preview_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(preview_path)
        print(f'preview {preview_path}')


def make_ground_model(core, out_path):
    model = glb.Glb(core / 'assets_source' / 'engine' / 'world_items' / 'models' / 'item_item001.glb')
    index = model.image_index('item001_basecolor')
    base = model.read_image(index, 'RGB')
    hue, saturation, value = glb.hsv(base)
    # Brass fittings: yellow and saturated; leather grip: dark, saturated brown in one large patch (the brass's dark
    # shading is brown too, but in small pieces); the blade: the rest (greys).
    brass = ((hue > 30) & (hue < 70)) * glb.smoothstep(0.25, 0.4, saturation) * glb.smoothstep(0.35, 0.5, value)
    brown = ((hue < 45) | (hue > 340)) * glb.smoothstep(0.35, 0.5, saturation) * (1 - glb.smoothstep(0.35, 0.5, value))
    labels, count = ndimage.label(ndimage.binary_closing(brown > 0.5, iterations=3))
    sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
    patch = np.isin(labels, 1 + np.nonzero(sizes > 0.02 * labels.size)[0])
    patch = ndimage.gaussian_filter(patch.astype(float), 1.0)
    leather = brown * patch * (1 - brass)
    blade = np.clip(1 - brass - leather, 0, 1)
    result = recolor(base, blade, SILVER_BLADE, gain=0.95)
    result = recolor(result, brass, SILVER_FITTING, gain=0.9)
    result = recolor(result, leather, CRIMSON_LEATHER, gain=0.8)
    model.write_image(index, result)
    for material in model.json['materials']:
        material['name'] = 'Moonsilver Blade'
    model.save(out_path)
    print(f'wrote {out_path} (brass {(brass > 0.5).mean():.1%}, leather {(leather > 0.5).mean():.1%})')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path)
    parser.add_argument('--icon', type=Path, default=glb.MOD / 'assets' / 'icons_x2' / f'{ICON_NAME}.png')
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    core = glb.core_root()
    make_icon(core, args.icon, args.preview)
    make_ground_model(core, args.out)


if __name__ == '__main__':
    main()
