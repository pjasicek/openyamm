#!/usr/bin/env python3
"""Draw the party HUD's minimap-cluster art (Final 3, issue #94) as Obsidian UI sources.

The mockup (../final_3_minimap/index.html) drew these in CSS; this script paints the same gradients at 4x and
downsamples, into assets_source/engine/icons_x2 (then tools/cook_ui_textures.py cooks them into assets_dev):

| File | What | Canvas |
| obsidian_hud_stud.png | a command stud: dark disc, thin brass ring | stud x StudCanvas |
| obsidian_hud_stud_hover.png | the same, ring lit, a soft warm glow | stud x StudCanvas |
| obsidian_hud_medallion.png | a buff medallion's brass ring and dark well (under the panel layers) | medallion x MedallionCanvas |
| obsidian_hud_medallion_rim.png | the ring alone and the well's shine (over the panel layers) | medallion x MedallionCanvas |
| obsidian_hud_medallion_rim_warn.png | the ring in amber with a glow: a buff ends within ten minutes | medallion x MedallionCanvas |
| obsidian_hud_ledger_plate.png | the gold · time · food plate, a pill with a soft shadow | plate + LedgerMargin |

Each canvas is larger than the drawn shape by the factor or margin the game uses
(game/ui/MinimapClusterLayout.h), so shadows and glows fit.

  python3 make_art.py [--out DIR]
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SS = 4  # supersampling

# Keep in step with game/ui/MinimapClusterLayout.h.
STUD_CANVAS = 1.25        # canvas side / stud diameter
MEDALLION_CANVAS = 1.25   # canvas side / medallion diameter
MEDALLION_RING = 0.05     # ring width / medallion diameter
LEDGER_W, LEDGER_H, LEDGER_MARGIN = 150.0, 14.0, 2.0  # plate units, margin on each side


def hex_rgb(value):
    value = value.lstrip('#')
    return np.array([int(value[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64) / 255.0


def conic(stops, from_degrees, angle):
    """CSS conic-gradient: `angle` in degrees clockwise from 12 o'clock; stops [(colour, fraction)]."""
    t = ((angle - from_degrees) % 360.0) / 360.0
    out = np.zeros(angle.shape + (3,))
    positions = [p for _, p in stops]
    colours = [hex_rgb(c) for c, _ in stops]
    for i in range(len(stops) - 1):
        a, b = positions[i], positions[i + 1]
        mask = (t >= a) & (t <= b)
        f = ((t - a) / max(b - a, 1e-6))[..., None]
        out[mask] = (colours[i] * (1 - f) + colours[i + 1] * f)[mask]
    return out


def even(colours):
    return [(c, i / (len(colours) - 1)) for i, c in enumerate(colours)]


def radial(stops, distance):
    """Colour along `distance` (0 centre .. 1 edge) through stops [(colour, fraction)]."""
    out = np.zeros(distance.shape + (3,))
    d = np.clip(distance, 0, 1)
    for i in range(len(stops) - 1):
        (ca, a), (cb, b) = stops[i], stops[i + 1]
        mask = (d >= a) & (d <= b)
        f = ((d - a) / max(b - a, 1e-6))[..., None]
        out[mask] = (hex_rgb(ca) * (1 - f) + hex_rgb(cb) * f)[mask]
    return out


def over(dst_rgb, dst_a, src_rgb, src_a):
    """Composite src over dst (straight alpha)."""
    a = src_a + dst_a * (1 - src_a)
    rgb = np.where(a[..., None] > 0,
                   (src_rgb * src_a[..., None] + dst_rgb * (dst_a * (1 - src_a))[..., None])
                   / np.maximum(a, 1e-6)[..., None], 0)
    return rgb, a


def coverage(distance, edge, soft):
    """1 inside `edge`, 0 outside, a `soft`-wide antialiased step."""
    return np.clip((edge - distance) / soft + 0.5, 0, 1)


def save(rgb, alpha, size, path):
    image = np.dstack([np.clip(rgb, 0, 1) * 255, np.clip(alpha, 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(image, 'RGBA').resize((size, size) if isinstance(size, int) else size, Image.LANCZOS).save(path)
    print(path)


def grid(width, height):
    y, x = np.mgrid[0:height, 0:width].astype(np.float64) + 0.5
    return x, y


def stud(out, size, hover):
    n = size * SS
    x, y = grid(n, n)
    r_canvas = n / 2
    r = r_canvas / STUD_CANVAS                  # the stud's radius in canvas pixels
    dx, dy = x - r_canvas, y - r_canvas
    d = np.hypot(dx, dy)
    angle = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360
    soft = SS * 1.2
    rgb = np.zeros((n, n, 3))
    a = np.zeros((n, n))
    # Drop shadow (0 2px 5px at 1440p: 0.67 and 1.67 units of a 16-unit stud).
    unit = r / 8
    shadow = np.clip(1 - (np.hypot(dx, dy - 0.67 * unit) - r) / (1.9 * unit), 0, 1) ** 2 * 0.6
    rgb, a = over(rgb, a, np.zeros((n, n, 3)), shadow * (d > r - 2 * soft))
    if hover:
        glow = np.clip(1 - (d - r) / (1.6 * unit), 0, 1) ** 1.5 * 0.55 * (d > r - soft)
        rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#ffe296'), (n, n, 3)), glow)
    # Disc: radial-gradient(circle at 45% 35%, #2b353a, #12181b 70%).
    disc_d = np.hypot(x - (r_canvas - r + 0.9 * r), y - (r_canvas - r + 0.7 * r)) / (r * 1.45)
    disc = radial([('#323e44' if hover else '#2b353a', 0), ('#12181b', 0.7), ('#12181b', 1)], disc_d)
    rgb, a = over(rgb, a, disc, coverage(d, r, soft))
    # Brass ring, 0.95 units of 16 (hover: lit).
    ring_w = r * 0.95 / 8
    colours = ['#fff1c2', '#ffe39a', '#f6d27a', '#fff1c2'] if hover else \
        ['#6e5530', '#e0c27a', '#8c6a35', '#d9b96c', '#6e5530']
    ring = conic(even(colours), 200, angle)
    ring_a = coverage(d, r, soft) * np.clip((d - (r - ring_w)) / soft + 0.5, 0, 1)
    rgb, a = over(rgb, a, ring, ring_a)
    # Hairline outside (0 0 0 1px #2a2415) and inside (inset 0 0 0 1px rgba(0,0,0,.6)).
    line = SS * 1.0
    rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#2a2415'), (n, n, 3)),
                  np.clip(1 - np.abs(d - (r + line * 0.5)) / line, 0, 1))
    rgb, a = over(rgb, a, np.zeros((n, n, 3)), 0.6 * np.clip(1 - np.abs(d - (r - ring_w - line * 0.5)) / line, 0, 1))
    save(rgb, a, size, out / ('obsidian_hud_stud_hover.png' if hover else 'obsidian_hud_stud.png'))


def medallion(out, size, part):
    """part: 'base' (ring and well), 'rim' (ring and shine), 'warn' (amber ring, glow and shine)."""
    n = size * SS
    x, y = grid(n, n)
    c = n / 2
    r = c / MEDALLION_CANVAS
    dx, dy = x - c, y - c
    d = np.hypot(dx, dy)
    angle = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360
    soft = SS * 1.2
    ring_w = 2 * r * MEDALLION_RING
    inner = r - ring_w
    unit = r / 16.5                             # one HUD unit of a 33-unit medallion
    rgb = np.zeros((n, n, 3))
    a = np.zeros((n, n))
    outside = coverage(d, r, soft)
    if part == 'base':
        # Drop shadow 0 2px 7px (0.67 and 2.3 units).
        shadow = np.clip(1 - (np.hypot(dx, dy - 0.67 * unit) - r) / (2.4 * unit), 0, 1) ** 2 * 0.75
        rgb, a = over(rgb, a, np.zeros((n, n, 3)), shadow * (d > r - 2 * soft))
        # Well: radial-gradient(circle at 50% 42%, #2a3a32, #15201b 55%, #090d0b), inset shadow 0 2px 6px.
        well_d = np.hypot(dx, dy + 0.08 * inner) / inner
        well = radial([('#2a3a32', 0), ('#15201b', 0.55), ('#090d0b', 1)], well_d)
        shade = np.clip(1 - (inner - np.hypot(dx, dy - 0.67 * unit)) / (2 * unit), 0, 1) * 0.8
        well = well * (1 - shade[..., None])
        rgb, a = over(rgb, a, well, coverage(d, inner + soft, soft))
    if part == 'warn':
        glow = np.clip(1 - (d - r) / (3.3 * unit), 0, 1) ** 1.5 * 0.6 * (d > r - soft)
        rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#ffa03c'), (n, n, 3)), glow)
    colours = ([('#ffd27a', 0), ('#b8641c', .18), ('#ffbf5a', .34), ('#8a3f10', .52), ('#ffc768', .68),
                ('#a2521a', .84), ('#ffd27a', 1)] if part == 'warn' else
               [('#f3dea0', 0), ('#8b6a33', .18), ('#e3c27c', .34), ('#5e4522', .52), ('#d8b56e', .68),
                ('#7b5a2b', .84), ('#f3dea0', 1)])
    ring = conic(colours, 200, angle)
    # A little relief: the ring's inner and outer edges darker.
    across = np.clip((d - inner) / ring_w, 0, 1)
    ring = ring * (0.78 + 0.22 * np.sin(across * math.pi))[..., None]
    ring_a = outside * np.clip((d - inner) / soft + 0.5, 0, 1)
    rgb, a = over(rgb, a, ring, ring_a)
    line = SS * 1.0
    rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#20170a'), (n, n, 3)),
                  np.clip(1 - np.abs(d - (r + line * 0.5)) / line, 0, 1))
    rgb, a = over(rgb, a, np.zeros((n, n, 3)), np.clip(1 - np.abs(d - (inner - line * 0.5)) / line, 0, 1))
    if part != 'base':
        # Shine over the well: radial-gradient(ellipse at 35% 18%, rgba(255,245,220,.16), transparent 45%).
        sx = (x - (c - inner + 0.7 * inner)) / inner
        sy = (y - (c - inner + 0.36 * inner)) / (inner * 0.75)
        shine = np.clip(1 - np.hypot(sx, sy) / 0.9, 0, 1) * 0.16 * coverage(d, inner, soft)
        rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#fff5dc'), (n, n, 3)), shine)
    name = {'base': 'obsidian_hud_medallion.png', 'rim': 'obsidian_hud_medallion_rim.png',
            'warn': 'obsidian_hud_medallion_rim_warn.png'}[part]
    save(rgb, a, size, out / name)


def ledger(out, units_px):
    w = round((LEDGER_W + 2 * LEDGER_MARGIN) * units_px)
    h = round((LEDGER_H + 2 * LEDGER_MARGIN) * units_px)
    W, H = w * SS, h * SS
    x, y = grid(W, H)
    u = units_px * SS
    left, top = LEDGER_MARGIN * u, LEDGER_MARGIN * u
    pw, ph = LEDGER_W * u, LEDGER_H * u
    radius = ph / 2

    def pill_distance(oy=0.0):
        # Signed distance outside a horizontal pill (negative inside).
        cx = np.clip(x, left + radius, left + pw - radius)
        return np.hypot(x - cx, y - (top + radius + oy)) - radius

    soft = SS * 1.2
    rgb = np.zeros((H, W, 3))
    a = np.zeros((H, W))
    # Shadow 0 2px 4px rgba(0,0,0,.55): 0.67 and 1.33 units.
    sd = pill_distance(0.67 * u)
    rgb, a = over(rgb, a, np.zeros((H, W, 3)), np.clip(1 - sd / (1.4 * u), 0, 1) ** 2 * 0.55 * (sd > -soft))
    d = pill_distance()
    # Body: linear-gradient(#262f34, #161c20 55%, #11161a).
    t = np.clip((y - top) / ph, 0, 1)
    body = radial([('#262f34', 0), ('#161c20', 0.55), ('#11161a', 1)], t)
    rgb, a = over(rgb, a, body, np.clip(-d / soft + 0.5, 0, 1))
    # Inset highlight along the top (inset 0 1px 0 rgba(255,255,255,.08)) and the outline (0 0 0 1px #3a3f3f).
    line = SS * 1.0
    top_band = np.clip(1 - np.abs(pill_distance(line) - d - line * 0.0), 0, 1)
    highlight = np.clip(1 - np.abs(d + line * 0.7) / line, 0, 1) * (y < top + ph * 0.5) * 0.08
    rgb, a = over(rgb, a, np.ones((H, W, 3)), highlight * top_band)
    rgb, a = over(rgb, a, np.broadcast_to(hex_rgb('#3a3f3f'), (H, W, 3)),
                  np.clip(1 - np.abs(d - line * 0.5) / line, 0, 1))
    save(rgb, a, (w, h), out / 'obsidian_hud_ledger_plate.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=ROOT / 'assets_source/engine/icons_x2')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    # 8 px per HUD unit: sharp up to 3840 x 2160 at the largest HUD size.
    stud(args.out, round(16 * STUD_CANVAS * 8), False)
    stud(args.out, round(16 * STUD_CANVAS * 8), True)
    for part in ('base', 'rim', 'warn'):
        medallion(args.out, round(33 * MEDALLION_CANVAS * 8), part)
    ledger(args.out, 6)


if __name__ == '__main__':
    main()
