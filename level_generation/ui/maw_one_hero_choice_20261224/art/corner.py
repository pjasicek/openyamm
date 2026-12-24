"""Draws the name frame's top right corner with a place for the badge: python3 art/corner.py

assets/corner_a.png  the frame's own outline (stone, gold line) swells round the badge, one continuous contour
assets/corner_b.png  the frame stays as it is and carries a brass socket like the level's

Both cover the box BOX of the 1600x900 captures at 4x. The badge itself is drawn by mock.js."""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
BOX = (384, 6, 464, 86)  # x0, y0, x1, y1 on the 1600x900 screen
SCALE = 4
SS = 3  # supersampling
RIGHT, TOP = 423.0, 41.6  # the frame's outer edges in the captures
CENTRE_A, RADIUS_A, FILLET = (424.0, 40.0), 25.5, 9.0
CENTRE_B, RADIUS_B = (424.0, 40.0), 21.0
PANEL = np.array([19, 28, 20], float)
STONE = np.array([70, 73, 62], float)
GOLD = np.array([122, 96, 58], float)
RIM = np.array([168, 152, 112], float)

n = SCALE * SS
w, h = (BOX[2] - BOX[0]) * n, (BOX[3] - BOX[1]) * n
x, y = np.meshgrid(BOX[0] + (np.arange(w) + 0.5) / n, BOX[1] + (np.arange(h) + 0.5) / n)


def stone_noise():
    rng = np.random.default_rng(218)
    total = np.zeros((h, w))
    for cell, weight in ((3.0, 0.6), (1.2, 0.4)):
        size = (int((BOX[2] - BOX[0]) / cell) + 1, int((BOX[3] - BOX[1]) / cell) + 1)
        layer = Image.fromarray((rng.random(size[::-1]) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)
        total += weight * (np.asarray(layer, float) / 255 - 0.5)
    return total


def light(d):
    """How much a raised edge faces the light from the upper left, -1 to 1."""
    gy, gx = np.gradient(d)
    length = np.hypot(gx, gy) + 1e-9
    return (-gx * 0.6 - gy * 0.8) / length


def save(rgb, alpha, name):
    rgba = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 1) * 255]).astype('uint8')
    premul = Image.fromarray(rgba, 'RGBA').convert('RGBa')
    premul.resize((w // SS, h // SS), Image.BOX).convert('RGBA').save(HERE / 'assets' / name)


def corner_a():
    rect = np.maximum(x - RIGHT, TOP - y)
    circle = np.hypot(x - CENTRE_A[0], y - CENTRE_A[1]) - RADIUS_A
    blend = np.clip(0.5 + 0.5 * (circle - rect) / FILLET, 0, 1)
    d = circle * (1 - blend) + rect * blend - FILLET * blend * (1 - blend)
    shade = light(d)
    rgb = np.broadcast_to(PANEL, (h, w, 3)).copy()
    # A soft shadow under the border, as the panel has.
    rgb *= (1 - 0.45 * np.clip(1 - (-d - 8) / 4, 0, 1))[..., None]
    stone = STONE * (1 + 0.9 * stone_noise() + 0.16 * shade)[..., None]
    # The outer lip catches the light, and a dark groove parts the stone from the gold.
    stone = stone * (1 + 0.28 * np.exp(-((d + 1.0) / 0.7) ** 2) * (0.4 + shade))[..., None]
    rgb = np.where((d > -6.0)[..., None], stone, rgb)
    rgb = np.where(((d <= -5.6) & (d > -7.4))[..., None], GOLD * (1 + 0.28 * shade)[..., None], rgb)
    rgb = np.where(((d <= -7.4) & (d > -8.3))[..., None], np.array([40, 33, 21], float), rgb)
    inside = d < 0
    # Only the corner is redrawn: the class name and the rest of the frame stay the game's own.
    near = circle < 0
    ornament = (y < 57) | (x > 411) & (y < 76)
    # Fades into the frame's own stone at both ends.
    fade = np.where(near, 1, np.minimum(np.clip((x - BOX[0]) / 7, 0, 1), np.clip((76 - y) / 6, 0, 1)))
    save(rgb, (inside & (near | ornament)) * fade, 'corner_a.png')


def corner_b():
    d = np.hypot(x - CENTRE_B[0], y - CENTRE_B[1]) - RADIUS_B
    shade = light(d)
    rgb = np.broadcast_to(np.array([13, 18, 19], float), (h, w, 3)).copy()
    across = np.clip(-d / 2.6, 0, 1)
    rim = RIM * (0.72 + 0.4 * np.sin(across * np.pi) + 0.12 * shade)[..., None]
    rgb = np.where((d > -2.6)[..., None], rim, rgb)
    save(rgb, d < 0, 'corner_b.png')


corner_a()
corner_b()
