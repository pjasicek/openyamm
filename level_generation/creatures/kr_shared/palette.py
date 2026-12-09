#!/usr/bin/env python3
"""Kore's creature palette as ramps (lane C). Reads palette.yml beside this file; each project's
scripts/tier_ramps.py imports it so the palette is an input of the export (lanes/C.md section 6.2 step 3).

Library:
  load()                              -> the palette dict
  region_range(lum, weight)           -> (lo, hi): 2nd and 98th percentile of a region's full-weight texel luminance
  keyed_ramp(lohi, key, gain)         -> {"range": [lo, hi], "colors": 16 linear RGB}: the paint's luminance at
                                         t = i / 15 times gain, hue and chroma from the key (Hesper kc_palette method)
  skin_ramps(family, skin, ranges)    -> [ramp per region, in the family's region order]
  glow(family, skin)                  -> linear RGB of the skin's eye or glow colour, or None

CLI:
  palette.py check                    every key, gain and row resolves; each family's tiers step in value
  palette.py swatch <out.png>         one row per family: each skin's regions as ramps over a neutral gradient
"""
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
LUMA = np.array([0.2126, 0.7152, 0.0722])
STOPS = 16
MIN_VALUE_STEP = 6.0      # CIE L* between consecutive tiers of a family's first region, or a hue turn of 25 degrees


def load():
    return yaml.safe_load((HERE / 'palette.yml').read_text())


def hex_linear(code):
    value = np.array([int(code[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    return np.where(value <= 0.04045, value / 12.92, ((value + 0.055) / 1.055) ** 2.4)


def linear_hex(value):
    value = np.clip(value, 0, 1)
    srgb = np.where(value <= 0.0031308, value * 12.92, 1.055 * np.power(value, 1 / 2.4) - 0.055)
    return '#' + ''.join(f'{int(round(c * 255)):02x}' for c in srgb)


def region_range(lum, weight, core=0.9):
    values = lum[weight >= core]
    if values.size < 16:
        values = lum[weight > 0.5]
    lo, hi = np.percentile(values, [2, 98])
    lo, hi = float(max(0.0, lo)), float(min(1.0, hi))
    if hi - lo < 0.02:
        hi = min(1.0, lo + 0.02)
    return lo, hi


def _key_colours(palette, key):
    if isinstance(key, str):
        return [hex_linear(code) for code in palette['keys'][key]]
    return [hex_linear(code) for code in key]


def keyed_ramp(lohi, key, gain=1.0, palette=None):
    palette = palette or load()
    lo, hi = lohi
    colours = _key_colours(palette, key)
    stops = []
    for i in range(STOPS):
        t = i / (STOPS - 1)
        u = t * (len(colours) - 1)
        k = min(int(u), len(colours) - 2)
        hue = colours[k] * (1 - (u - k)) + colours[k + 1] * (u - k)
        target = (lo + (hi - lo) * t) * gain
        current = float(hue @ LUMA)
        colour = hue * (target / current) if current > 1e-6 else np.full(3, target)
        # Keep in gamut: a bright target past white keeps its hue's ratios scaled down, then lifts towards white.
        peak = float(colour.max())
        if peak > 1.0:
            colour = colour / peak
            colour = colour + (1 - colour) * min(1.0, (target - float(colour @ LUMA)) / max(1e-6, 1 - float(colour @ LUMA)))
        stops.append([round(float(c), 5) for c in np.clip(colour, 0, 1)])
    return {'range': [round(lo, 5), round(hi, 5)], 'colors': stops}


def family(palette, name):
    entry = palette['families'][name]
    return entry


def skin_entry(palette, skin):
    for name, entry in palette['families'].items():
        if skin in (entry.get('skins') or {}):
            return name, entry, entry['skins'][skin]
    raise KeyError(f'skin {skin} is in no family of palette.yml')


def skin_ramps(family_name, skin, ranges, palette=None):
    """ranges: [(lo, hi)] per region in the family's region order."""
    palette = palette or load()
    entry = palette['families'][family_name]
    spec = entry['skins'][skin]
    out = []
    for region, lohi in zip(entry['regions'], ranges):
        key, gain = spec[region]
        out.append(keyed_ramp(lohi, key, gain, palette))
    return out


def glow(family_name, skin, palette=None):
    palette = palette or load()
    spec = palette['families'][family_name]['skins'][skin]
    name = spec.get('eye') or spec.get('glow')
    return hex_linear(palette['glows'][name]) if name else None


def _lab_l(linear):
    y = float(linear @ LUMA)
    return 116 * (y ** (1 / 3) if y > 0.008856 else 7.787 * y + 16 / 116) - 16


def _hue(linear):
    r, g, b = linear
    return float(np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360)


def mid_colour(palette, key, gain):
    return _key_colours(palette, key)[1] * gain


def check():
    palette = load()
    problems = []
    skins_seen = {}
    for name, entry in palette['families'].items():
        carrier = entry.get('carrier')       # a rigid part wears its carrier's skin names (MODEL_RENDERING.md 3)
        for skin, spec in (entry.get('skins') or {}).items():
            if skin in skins_seen and not (carrier and carrier in (skins_seen[skin], palette['families']
                                                                   .get(skins_seen[skin], {}).get('carrier'))):
                problems.append(f'{skin}: in {skins_seen[skin]} and {name}')
            skins_seen.setdefault(skin, name)
            for region in entry.get('regions') or []:
                if region not in spec:
                    problems.append(f'{name} {skin}: no {region}')
                    continue
                key, gain = spec[region]
                if key not in palette['keys']:
                    problems.append(f'{name} {skin} {region}: no key {key}')
                if not 0.3 <= float(gain) <= 2.0:
                    problems.append(f'{name} {skin} {region}: gain {gain} outside 0.3-2')
            for kind in ('eye', 'glow'):
                if kind in spec and spec[kind] not in palette['glows']:
                    problems.append(f'{name} {skin}: no glow {spec[kind]}')
    for name, entry in palette['families'].items():
        for tier, skin in (entry.get('rows') or {}).items():
            if skin not in skins_seen:
                problems.append(f'{name} {tier}: skin {skin} is defined nowhere')
        order = entry.get('value')
        if not order:
            continue
        first = entry['regions'][0]
        mids = []
        for tier in order:
            spec = entry['skins'][entry['rows'][tier]]
            key, gain = spec[first]
            mids.append((tier, mid_colour(palette, key, gain)))
        for (t1, c1), (t2, c2) in zip(mids, mids[1:]):
            step = abs(_lab_l(c1) - _lab_l(c2))
            turn = abs((_hue(c1) - _hue(c2) + 180) % 360 - 180)
            if step < MIN_VALUE_STEP and turn < 25:
                problems.append(f'{name}: {t1} -> {t2} on {first}: L* step {step:.1f}, hue turn {turn:.0f}')
    for line in problems:
        print('PROBLEM', line)
    print(f'{len(palette["families"])} families, {len(skins_seen)} skins, {len(palette["keys"])} keys: '
          f'{len(problems)} problems')
    return 1 if problems else 0


def swatch(out):
    from PIL import Image, ImageDraw
    palette = load()
    rows = [(name, entry) for name, entry in palette['families'].items() if entry.get('skins')]
    cell_w, cell_h, label_w = 150, 36, 150
    width = label_w + cell_w * max(len(entry['skins']) for _, entry in rows)
    height = sum(cell_h * len(entry['regions']) + 22 for _, entry in rows)
    image = Image.new('RGB', (width, height), (205, 200, 190))
    draw = ImageDraw.Draw(image)
    y = 0
    for name, entry in rows:
        draw.text((4, y + 4), name, fill=(20, 20, 20))
        for column, (skin, spec) in enumerate(entry['skins'].items()):
            x = label_w + column * cell_w
            draw.text((x + 2, y + 4), skin.replace('kr_', ''), fill=(20, 20, 20))
            for r, region in enumerate(entry['regions']):
                key, gain = spec[region]
                ramp = keyed_ramp((0.03, 0.75), key, gain, palette)
                for px in range(cell_w - 6):
                    t = px / (cell_w - 7) * 15
                    k = min(int(t), 14)
                    colour = np.array(ramp['colors'][k]) * (1 - (t - k)) + np.array(ramp['colors'][k + 1]) * (t - k)
                    draw.line([(x + px, y + 20 + r * cell_h), (x + px, y + 20 + (r + 1) * cell_h - 4)],
                              fill=linear_hex(colour))
                name_glow = spec.get('eye') or spec.get('glow')
                if name_glow and r == 0:
                    draw.ellipse([x + cell_w - 22, y + 22, x + cell_w - 10, y + 34], fill=palette['glows'][name_glow])
        y += cell_h * len(entry['regions']) + 22
    image.save(out)
    print(f'wrote {out}')


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == 'check':
        sys.exit(check())
    if len(sys.argv) == 3 and sys.argv[1] == 'swatch':
        swatch(sys.argv[2])
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
