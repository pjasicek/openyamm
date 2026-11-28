"""Lava Walk HUD movement indicator: eight seamless 128 x 128 RGBA frames lavawalk01..08.png.

One HD painting (masters/hud_base.png, Codex: a pair of boots on an oval slab of cracked lava, framed like the Water
Walk disc) is shared by every frame; the boots never change. Three things move, each periodic over the eight frames so
8 flows into 1:
  - the lava cracks breathe: the glowing pixels of the slab (bright, warm, below the boots' soles) brighten and warm
    toward lava yellow in a slow wave whose phase varies across the slab;
  - flame tongues (masters/hud_flames.png, Codex, on black: alpha from brightness) stand at fixed places on the slab
    and flicker: height, width and a sway wave that travels up the tongue, each with its own phase;
  - embers rise from the cracks, fading in and out, each over one loop with its own start.
Composited at 512 px and downsampled once (Lanczos) to 128.

python3 -I build_hud.py   (writes ../out/lavawalk01..08.png)
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

STUDY = Path(__file__).resolve().parents[1]
OUT = STUDY / "out"
FRAMES = 8
HD = 128
WORK = 512
SCALE = WORK / HD
# content box of the base painting in HD pixels: the slab spans the icon's width like the Water Walk disc
BASE = "masters/hud_base_v2.png"
BASE_LEFT, BASE_RIGHT, BASE_BOTTOM, BASE_MAX_HEIGHT = 5, 123, 122, 112
LUMA = np.array([0.299, 0.587, 0.114], np.float32)
LAVA_YELLOW = np.array([255, 226, 120], np.float32)
EMBER = np.array([255, 150, 40], np.float32)

# Places are in master pixels (masters/hud_base_v2.png, 768 x 660): the three lava pools and the slab around the
# boots, never over the boots (flames are drawn over the whole painting).
# flames: (tongue 0 slim / 1 medium / 2 short, base x, base y, height in HD pixels, phase)
FLAMES = [
    (0, 100, 474, 29, 0.00),
    (2, 205, 522, 14, 0.55),
    (1, 350, 552, 17, 0.30),
    (1, 578, 362, 18, 0.80),
    (0, 632, 420, 28, 0.45),
    (2, 705, 505, 15, 0.15),
    (2, 168, 398, 11, 0.65),  # at the rear boot's heel
    (2, 598, 488, 11, 0.05),  # at the front boot's toe
]
# embers: (start x, start y in master pixels, rise in HD pixels, phase offset, radius in HD pixels)
EMBERS = [
    (110, 460, 34, 0.00, 1.2),
    (60, 430, 26, 0.50, 1.0),
    (300, 520, 24, 0.25, 1.0),
    (640, 405, 34, 0.75, 1.2),
    (700, 470, 26, 0.38, 1.0),
    (560, 400, 30, 0.62, 0.9),
    (230, 500, 28, 0.88, 0.9),
]
PULSE = 0.35  # crack brightening amplitude


def load_base():
    """The base painting cropped to its content and fitted into the content box on a WORK canvas."""
    image = Image.open(STUDY / BASE).convert("RGBA")
    crop = image.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    image = image.crop(crop)
    width = (BASE_RIGHT - BASE_LEFT) * SCALE
    scale = min(width / image.width, BASE_MAX_HEIGHT * SCALE / image.height)
    size = (round(image.width * scale), round(image.height * scale))
    image = image.resize(size, Image.LANCZOS)
    canvas = Image.new("RGBA", (WORK, WORK), (0, 0, 0, 0))
    x = round((BASE_LEFT + BASE_RIGHT) / 2 * SCALE - size[0] / 2)
    y = round(BASE_BOTTOM * SCALE - size[1])
    canvas.alpha_composite(image, (x, y))
    to_work = lambda mx, my: ((mx - crop[0]) * scale + x, (my - crop[1]) * scale + y)
    return np.asarray(canvas).astype(np.float32) / 255.0, to_work


def crack_mask(base):
    """Soft mask of the glowing lava: lava-yellow and ember-orange pixels (green well above blue); the oxblood boots
    and their highlights stay out."""
    rgb = base[..., :3]
    # lava has almost no blue; the boots' pinkish highlights have as much blue as green
    warmth = np.clip((rgb[..., 1] - rgb[..., 2] - 0.12) * 4.0, 0, 1)
    glow = np.clip((rgb[..., 1] - 0.30) / 0.45, 0, 1) * warmth * base[..., 3]
    return nd.gaussian_filter(glow, 1.0)


def phase_field(shape, seed=3):
    rng = np.random.default_rng(seed)
    noise = rng.random((shape[0] // 32 + 2, shape[1] // 32 + 2)).astype(np.float32)
    field = nd.zoom(noise, 32, order=3)[:shape[0], :shape[1]]
    field = (field - field.min()) / (field.max() - field.min())
    return field


def load_tongues():
    """The three flame tongues as (rgb, alpha) arrays, cut from the black master by connected components, ordered
    slim, medium, short (by height / width ratio)."""
    rgb = np.asarray(Image.open(STUDY / "masters/hud_flames.png").convert("RGB")).astype(np.float32) / 255.0
    bright = rgb.max(-1)
    labels, count = nd.label(nd.binary_closing(bright > 0.06, np.ones((5, 5))))
    sizes = nd.sum(np.ones_like(bright), labels, range(1, count + 1))
    keep = 1 + np.argsort(sizes)[::-1][:3]
    tongues = []
    for i in keep:
        ys, xs = np.nonzero(labels == i)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        pad = 6
        y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
        y1, x1 = min(rgb.shape[0], y1 + pad), min(rgb.shape[1], x1 + pad)
        part = rgb[y0:y1, x0:x1] * (labels[y0:y1, x0:x1] == i)[..., None]
        alpha = np.clip(part.max(-1) * 1.25, 0, 1)
        colour = np.where(alpha[..., None] > 1e-3, part / np.maximum(alpha[..., None], 1e-3), 0)
        tongues.append((np.clip(colour, 0, 1), alpha, (y1 - y0) / (x1 - x0)))
    tongues.sort(key=lambda t: -t[2])
    return [(c, a) for c, a, _ in tongues]


def warp_tongue(colour, alpha, height_px, t, phase):
    """The tongue scaled to height_px (WORK pixels) and flickered at loop time t (0..1): an RGBA patch with its base
    centre at (patch width / 2, patch height)."""
    w = 2 * np.pi * (t + phase)
    stretch = 1 + 0.13 * np.sin(w) + 0.05 * np.sin(2 * w + 1.3)
    squeeze = 1 - 0.45 * (stretch - 1)
    h_src, w_src = alpha.shape
    base_scale = height_px / h_src
    out_h = int(np.ceil(height_px * 1.25))
    out_w = int(np.ceil(w_src * base_scale * 1.6))
    yy, xx = np.mgrid[0:out_h, 0:out_w].astype(np.float32)
    # height fraction from the base (0) to the tip (1) of the unstretched tongue
    up = (out_h - 1 - yy) / (height_px * stretch)
    sway = 0.10 * height_px * np.clip(up, 0, None) ** 1.6 * np.sin(w + 3.0 * up)
    src_x = (xx - out_w / 2 - sway) / (base_scale * squeeze) + w_src / 2
    src_y = h_src - 1 - up * h_src
    coords = np.stack([src_y, src_x])
    a = nd.map_coordinates(alpha, coords, order=1, mode="constant")
    a *= np.clip(up / 0.12, 0, 1)  # the tongue rises out of the lava
    c = np.stack([nd.map_coordinates(colour[..., ch], coords, order=1, mode="constant") for ch in range(3)], -1)
    flicker = 0.9 + 0.1 * np.sin(2 * w + phase * 7)
    return c, a * flicker


def over(dst, colour, alpha, x, y):
    """Composites an (h, w) patch over dst (RGBA float) with its top-left at (x, y)."""
    h, w = alpha.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(WORK, x + w), min(WORK, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    a = alpha[y0 - y:y1 - y, x0 - x:x1 - x][..., None]
    c = colour[y0 - y:y1 - y, x0 - x:x1 - x]
    region = dst[y0:y1, x0:x1]
    out_a = a + region[..., 3:] * (1 - a)
    out_c = (c * a + region[..., :3] * region[..., 3:] * (1 - a)) / np.maximum(out_a, 1e-6)
    region[..., :3] = out_c
    region[..., 3:] = out_a


def ember_patch(radius_px, strength):
    r = int(np.ceil(radius_px * 4))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.hypot(xx, yy) / radius_px
    core = np.exp(-d * d * 1.6)
    halo = 0.45 * np.exp(-d * d * 0.35)
    alpha = np.clip(core + halo, 0, 1) * strength
    mix = np.clip(core, 0, 1)[..., None]
    colour = (LAVA_YELLOW * mix + EMBER * (1 - mix)) / 255.0
    return colour, alpha, r


def frame(base, to_work, cracks, field, tongues, k):
    t = k / FRAMES
    img = base.copy()
    # the cracks breathe
    s = np.sin(2 * np.pi * (t - field))[..., None]
    gain = cracks[..., None] * PULSE * s
    warm = np.clip(gain, 0, None)
    img[..., :3] = np.clip(img[..., :3] * (1 + gain) + warm * (LAVA_YELLOW / 255.0 - img[..., :3]) * 0.6, 0, 1)
    # flames
    for index, mx, my, height, phase in FLAMES:
        colour, alpha = tongues[index]
        c, a = warp_tongue(colour, alpha, height * SCALE, t, phase)
        bx, by = to_work(mx, my)
        over(img, c, a, round(bx - a.shape[1] / 2), round(by - a.shape[0]))
    # embers
    for mx, my, rise, phase, radius in EMBERS:
        u = (t + phase) % 1.0
        fade = min(1.0, u / 0.2) * min(1.0, (1 - u) / 0.35)
        ex, ey = to_work(mx, my)
        x = ex + 2.0 * SCALE * np.sin(2 * np.pi * (u + phase))
        y = ey - rise * SCALE * u
        colour, alpha, r = ember_patch(radius * SCALE, fade)
        over(img, colour, alpha, round(x) - r, round(y) - r)
    return img


def main():
    OUT.mkdir(exist_ok=True)
    base, to_work = load_base()
    cracks = crack_mask(base)
    field = phase_field(base.shape[:2])
    tongues = load_tongues()
    for k in range(FRAMES):
        img = frame(base, to_work, cracks, field, tongues, k)
        rgba = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
        rgba = rgba.resize((HD, HD), Image.LANCZOS)
        rgba.save(OUT / f"lavawalk{k + 1:02d}.png")


if __name__ == "__main__":
    main()
