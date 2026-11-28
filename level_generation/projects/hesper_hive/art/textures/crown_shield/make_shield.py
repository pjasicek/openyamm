#!/usr/bin/env python3
"""hh_shield: the Crown Shield's red energy texture (H-71, H-85), 512x512 RGBA, seamless on all four edges, graded
alpha. Lane V-L/crown made the first version; lane V-T reworked it (bright soft nodes where three cells meet, a
faint vein shimmer along the cell walls, periodic noise so every channel wraps). V-L's
maps/vharakesh/landmarks/models/crown_shield_deco.py reads hh_shield.png into the dome and curtain GLBs (glTF BLEND,
alpha scaled x0.38 there, emissive, `openyamm_uv_scroll`), so this picture keeps its name, size and alpha range:
cell interiors 0.16-0.3, walls up to 0.85, nodes up to 0.95.

    python3 make_shield.py      writes hh_shield.png and hh_shield_2x2.jpg beside it
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
N = 512
COLS, ROWS = 7, 4                      # 7 hexes across, 2-row period 4 times: near-regular hexes, seamless
WX = N / COLS                          # hex width (pointy top), centre spacing in x
PY = N / ROWS                          # 2 rows per PY: rows every PY/2
y, x = np.mgrid[0:N, 0:N].astype(float) + 0.5


def nearest_three(x, y):
    """Distances to the nearest, second and third cell centres (in hex widths), over a lattice that repeats in N."""
    found = []
    for r in range(-1, 2 * ROWS + 2):
        cy = r * PY / 2
        off = (WX / 2) if r % 2 else 0.0
        for c in range(-1, COLS + 2):
            found.append(np.hypot(x - (c * WX + off), y - cy) / WX)
    stack = np.sort(np.stack(found), axis=0)
    return stack[0], stack[1], stack[2]


def periodic_noise(seed, wavelength):
    """Smooth noise that repeats exactly in N (filtered in the frequency domain)."""
    rng = np.random.default_rng(seed)
    spectrum = np.fft.fft2(rng.standard_normal((N, N)))
    f = np.fft.fftfreq(N)
    radius = np.hypot(*np.meshgrid(f, f))
    field = np.real(np.fft.ifft2(spectrum * np.exp(-(radius * wavelength) ** 2)))
    return (field - field.min()) / np.ptp(field)


best, second, third = nearest_three(x, y)
edge = second - best                   # 0 on the cell walls
vertex = third - best                  # 0 where three cells meet
line = np.clip(1.0 - edge / 0.07, 0, 1) ** 1.3
halo = np.clip(1.0 - edge / 0.22, 0, 1) ** 2
node = np.clip(1.0 - vertex / 0.16, 0, 1) ** 2.2
node_halo = np.clip(1.0 - vertex / 0.42, 0, 1) ** 2
cloud = periodic_noise(7, 48)          # broad brightness drift across the dome
vein = periodic_noise(11, 10)          # fine shimmer that the walls carry
inner = np.clip(1.0 - best / 0.62, 0, 1)
wall = line * (0.7 + 0.6 * vein)

r = np.clip(0.50 + 0.35 * wall + 0.12 * halo + 0.22 * node_halo + 0.15 * cloud + 0.3 * node, 0, 1)
g = np.clip(0.05 + 0.30 * wall ** 2 + 0.06 * halo + 0.25 * node_halo ** 2 + 0.55 * node + 0.04 * cloud, 0, 1)
b = np.clip(0.04 + 0.10 * wall ** 3 + 0.08 * node_halo ** 3 + 0.35 * node, 0, 1)
a = np.clip(0.19 + 0.09 * cloud - 0.05 * inner + 0.06 * halo + 0.55 * wall + 0.25 * node_halo + 0.4 * node,
            0.16, 0.95)
img = np.dstack([r, g, b, a]) * 255
Image.fromarray(np.rint(img).astype(np.uint8), 'RGBA').save(HERE / 'hh_shield.png')
tile = Image.open(HERE / 'hh_shield.png')
sheet = Image.new('RGBA', (N * 2, N * 2), (20, 10, 20, 255))
for i in range(2):
    for j in range(2):
        sheet.alpha_composite(tile, (i * N, j * N))
sheet.convert('RGB').save(HERE / 'hh_shield_2x2.jpg', quality=85)
print('ok')
