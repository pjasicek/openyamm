"""The two emblems re-framed as round fields without their own rims, for the HUD's own ring: disc('lone'|'solo')."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
N = 640  # the disc's canvas; the disc fills it


def emblem(kind):
    return Image.open(ROOT / 'assets' / f'emblem_{kind}.png').convert('RGBA')


def wolf_layer():
    """The silver head alone, cut from the crimson field by its lack of colour."""
    image = emblem('lone').resize((1280, 1280), Image.LANCZOS)
    a = np.asarray(image, float) / 255
    rgb = a[..., :3]
    high, low = rgb.max(2), rgb.min(2)
    grey = 1 - (high - low) / np.maximum(high, 1e-3)
    inner = ndimage.binary_erosion(a[..., 3] > 0.9, iterations=66)
    seed = (grey > 0.55) & (high > 0.13) & inner
    seed[:215, 560:725] = False  # the star
    labels, _ = ndimage.label(ndimage.binary_closing(seed, iterations=5))
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    mask = ndimage.binary_fill_holes(labels == sizes.argmax())
    mask = ndimage.gaussian_filter(ndimage.binary_erosion(mask, iterations=2).astype(float), 1.6)
    return np.dstack([rgb, mask])


def gauntlet_layer():
    """The gauntlet and sword alone, cut from the teal field and from the medal's own rim."""
    a = np.asarray(emblem('solo').resize((1280, 1280), Image.LANCZOS), float) / 255
    rgb = a[..., :3]
    y, x = np.mgrid[0:1280, 0:1280]
    warm = rgb[..., 0] > rgb[..., 2] * 1.12 + 0.02
    blade = (abs(x - 641) < 90) & (y > 34) & (y < 500)
    # Above the rim's inner edge only the blade's point goes on.
    point = blade & (abs(x - 641) < (y - 34) * 0.85 + 2)
    inside = np.hypot(x - 640, y - 640) < 553
    seed = warm & np.where(y < 130, point, inside)
    labels, _ = ndimage.label(ndimage.binary_closing(seed, iterations=4))
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    mask = ndimage.binary_fill_holes(labels == sizes.argmax())
    mask = ndimage.gaussian_filter(ndimage.binary_erosion(mask, iterations=2).astype(float), 1.6)
    return np.dstack([rgb ** 0.8 * 1.05, mask])


def star(size):
    points = []
    for i in range(10):
        r = size * (1 if i % 2 == 0 else 0.42)
        t = -np.pi / 2 + i * np.pi / 5
        points.append((size + r * np.cos(t), size + r * np.sin(t)))
    from PIL import ImageDraw
    layer = Image.new('RGBA', (int(2 * size) + 2,) * 2)
    draw = ImageDraw.Draw(layer)
    c = (size, size)
    for i in range(10):
        tone = (246, 214, 120, 255) if i in (7, 8, 9, 5) else (190, 143, 58, 255)
        draw.polygon([c, points[i], points[(i + 1) % 10]], fill=tone)
    return layer


def paste(base, layer, x, y, shadow=0):
    if shadow:
        dark = Image.new('RGBA', base.size)
        dark.paste((0, 0, 0, 200), (int(x + shadow * 0.6), int(y + shadow)), layer.getchannel('A'))
        base.alpha_composite(dark.filter(ImageFilter.GaussianBlur(shadow * 0.8)))
    full = Image.new('RGBA', base.size)
    full.paste(layer, (int(x), int(y)))
    base.alpha_composite(full)


def field(inner, outer):
    y, x = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
    r = np.clip(np.hypot(x * 1.0 + 0.12, y + 0.2) / 1.25, 0, 1)[..., None]
    rng = np.random.default_rng(5)
    noise = ndimage.gaussian_filter(rng.standard_normal((N, N)), (5, 14))
    noise = (noise / noise.std() * 0.05)[..., None]
    rgb = (np.array(inner) * (1 - r) + np.array(outer) * r) * (1 + noise)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.full((N, N), 255)]).astype('uint8'), 'RGBA')


def figure(kind):
    """The wolf's head or the gauntlet alone, cropped to its outline."""
    layer = wolf_layer() if kind == 'lone' else gauntlet_layer()
    if kind == 'lone':
        layer[..., :3] = layer[..., :3] ** 0.82 * 1.06
    image = Image.fromarray((np.clip(layer, 0, 1) * 255).astype('uint8'), 'RGBA')
    return image.crop(image.getchannel('A').getbbox())


def disc(kind):
    """A full square N x N; the caller clips it to its round well."""
    if kind == 'solo':
        base = field((22, 104, 92), (4, 40, 40))
        hand = figure('solo')
        scale = N * 0.86 / hand.height
        hand = hand.resize((int(hand.width * scale), int(hand.height * scale)), Image.LANCZOS)
        paste(base, hand, N * 0.565 - hand.width * 0.60, N * 0.07, 10)
        return base
    base = field((186, 26, 34), (84, 6, 14))
    head = figure('lone')
    scale = N * 0.80 / head.height
    head = head.resize((int(head.width * scale), int(head.height * scale)), Image.LANCZOS)
    paste(base, head, (N - head.width) / 2 + N * 0.005, N * 0.165, 10)
    paste(base, star(46), N * 0.30, N * 0.06, 5)
    return base


if __name__ == '__main__':
    sheet = Image.new('RGBA', (1300, 640), (60, 70, 50, 255))
    sheet.paste(disc('lone'), (0, 0))
    sheet.paste(disc('solo'), (660, 0))
    sheet.save('/tmp/claude-1000/s/089683140036/scratchpad/discs.png')
