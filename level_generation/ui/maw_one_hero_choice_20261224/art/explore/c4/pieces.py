"""The HUD pieces, each a function that returns (image at 4x, x, y of its top left on the 1600x900 screen)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

import emblems

ROOT = Path(__file__).resolve().parents[3]
ICONS = ROOT.parents[2] / 'assets_source' / 'engine' / 'icons_x2'
K = 4   # the pieces' scale against the screen
SS = 3  # supersampling on top
PANEL = np.array([19, 28, 20], float)
STONE = np.array([70, 73, 62], float)
GOLD = np.array([122, 96, 58], float)


def roundel(kind, cx, cy, diameter, shade=True):
    """The game's own buff medallion (obsidian_hud_medallion: ring, well, shadow) with the emblem in the well."""
    side = round(diameter * 1.25 * K)
    big = side * SS
    back = Image.open(ICONS / 'obsidian_hud_medallion.png').convert('RGBA').resize((big, big), Image.LANCZOS)
    rim = Image.open(ICONS / 'obsidian_hud_medallion_rim.png').convert('RGBA').resize((big, big), Image.LANCZOS)
    well = round(diameter * K * SS * 0.95)
    art = emblems.disc(kind).resize((well, well), Image.LANCZOS)
    y, x = np.mgrid[0:well, 0:well] - (well - 1) / 2
    r = np.hypot(x, y) / (well / 2)
    a = np.asarray(art, float).copy()
    if shade:  # the ring's shadow on the field, deeper at the upper left
        dark = np.clip((r - 0.74) / 0.26, 0, 1) ** 1.6 * (0.42 - 0.22 * (x + y) / well)
        a[..., :3] *= (1 - dark)[..., None]
    a[..., 3] = np.clip((1 - r) * well / 2 + 0.5, 0, 1) * 255
    layer = Image.new('RGBA', (big, big))
    layer.paste(Image.fromarray(a.astype('uint8'), 'RGBA'), ((big - well) // 2,) * 2)
    back.alpha_composite(layer)
    back.alpha_composite(rim)
    return down(back, side, side), cx - side / K / 2, cy - side / K / 2


def down(image, w, h):
    return image.convert('RGBa').resize((w, h), Image.BOX).convert('RGBA')


def noise(shape, n, seed=218):
    rng = np.random.default_rng(seed)
    total = np.zeros(shape)
    for cell, weight in ((3.0, 0.6), (1.2, 0.4)):
        size = (int(shape[0] / n / cell) + 2, int(shape[1] / n / cell) + 2)
        layer = Image.fromarray((rng.random(size) * 255).astype('uint8')).resize(shape[::-1], Image.BICUBIC)
        total += weight * (np.asarray(layer, float) / 255 - 0.5)
    return total


def light(d):
    gy, gx = np.gradient(d)
    return (-gx * 0.6 - gy * 0.8) / (np.hypot(gx, gy) + 1e-9)


def crest(kind, cx=62.0, cy=177.6, radius=20.0, fillet=8.0, ring=31.5):
    """The action bar's top edge (y 180) swells round a roundel: one contour of stone and gold."""
    x0, y0, x1, y1 = 28, 154, 96, 206
    n = K * SS
    w, h = (x1 - x0) * n, (y1 - y0) * n
    x, y = np.meshgrid(x0 + (np.arange(w) + 0.5) / n, y0 + (np.arange(h) + 0.5) / n)
    top = 179.6 - y
    circle = np.hypot(x - cx, y - cy) - radius
    blend = np.clip(0.5 + 0.5 * (circle - top) / fillet, 0, 1)
    d = circle * (1 - blend) + top * blend - fillet * blend * (1 - blend)
    shade = light(d)
    rgb = np.broadcast_to(PANEL, (h, w, 3)).copy()
    stone = STONE * (1 + 0.9 * noise((h, w), n) + 0.16 * shade)[..., None]
    stone = stone * (1 + 0.28 * np.exp(-((d + 1) / 0.7) ** 2) * (0.4 + shade))[..., None]
    rgb = np.where((d > -5.0)[..., None], stone, rgb)
    rgb = np.where(((d <= -4.8) & (d > -6.4))[..., None], GOLD * (1 + 0.28 * shade)[..., None], rgb)
    alpha = (d < 0) & (y < 186.5)
    fade = np.where(circle < 0, 1, np.minimum(np.clip((x - x0 - 1) / 5, 0, 1), np.clip((x1 - 1 - x) / 5, 0, 1)))
    out = np.dstack([np.clip(rgb, 0, 255), alpha * fade * 255]).astype('uint8')
    base = down(Image.fromarray(out, 'RGBA'), w // SS, h // SS)
    gem, gx, gy = roundel(kind, cx, cy, ring)
    base.alpha_composite(gem, (round((gx - x0) * K), round((gy - y0) * K)))
    return base, x0, y0


def pennon(kind, cx, top, width, height, bar=True):
    """A swallow-tailed banner on a brass rod."""
    margin = 6
    n = K * SS
    w, h = round((width + 2 * margin) * n), round((height + 2 * margin) * n)
    x, y = np.meshgrid((np.arange(w) + 0.5) / n - margin - width / 2, (np.arange(h) + 0.5) / n - margin)
    half = width / 2
    foot = height - 9 * (1 - abs(x) / half)
    d = np.maximum(abs(x) - half, np.maximum(-y, (y - foot) * 0.74))
    red = kind == 'lone'
    cloth = np.array((150, 20, 28) if red else (14, 84, 76), float)
    fold = 1 + 0.13 * np.sin(x / width * 2 * np.pi * 1.6 + 0.8 + y * 0.025) - 0.22 * (y / height) ** 2
    fold = fold - 0.35 * np.exp(-y / 4)
    rgb = cloth * (fold * (1 + 0.12 * noise((h, w), n)))[..., None]
    hem = (d > -2.3) & (d < -0.7)
    rgb = np.where(hem[..., None], np.array([186, 148, 82], float) * fold[..., None], rgb)
    rgb = np.where((d >= -0.7)[..., None], rgb * 0.55, rgb)
    image = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), (d < 0) * 255]).astype('uint8'), 'RGBA')
    figure = emblems.figure(kind)
    scale = (width - 7) * n / figure.width
    if figure.height * scale > (height - 20) * n:
        scale = (height - 20) * n / figure.height
    figure = figure.resize((round(figure.width * scale), round(figure.height * scale)), Image.LANCZOS)
    emblems.paste(image, figure, (w - figure.width) / 2, (margin + 6) * n, 0.8 * n)
    shadow = Image.new('RGBA', image.size)
    shadow.paste((0, 0, 0, 150), (int(1 * n), int(1.6 * n)), image.getchannel('A'))
    shadow = shadow.filter(ImageFilter.GaussianBlur(1.5 * n))
    shadow.alpha_composite(image)
    if bar:
        rod = np.maximum(abs(x) - half - 2.5, abs(y) - 1.9)
        knob = np.minimum(np.hypot(x - half - 3, y), np.hypot(x + half + 3, y)) - 2.9
        rd = np.minimum(rod, knob)
        tone = np.array([176, 152, 104], float) * (0.75 + 0.5 * np.clip(-y / 2.4, -0.7, 1))[..., None]
        tone = np.where((rd > -0.6)[..., None], tone * 0.35, tone)
        layer = np.dstack([np.clip(tone, 0, 255), (rd < 0) * 255]).astype('uint8')
        shadow.alpha_composite(Image.fromarray(layer, 'RGBA'))
    return down(shadow, w // SS, h // SS), cx - width / 2 - margin, top - margin


def place(screen, piece):
    """The piece on a 1600x900 screen, scaled down once, at its sub-pixel place."""
    image, x, y = piece
    ix, iy = int(np.floor(x)), int(np.floor(y))
    w, h = image.width // K + 3, image.height // K + 3
    canvas = Image.new('RGBA', (w * K, h * K))
    canvas.paste(image, (round((x - ix) * K), round((y - iy) * K)))
    screen.alpha_composite(down(canvas, w, h), (max(ix, 0), max(iy, 0)), (max(-ix, 0), max(-iy, 0)))
