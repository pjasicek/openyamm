"""Drawing kit for the c5 marks: the frame's own border bent along any contour, enamel grounds and cast glyphs.

Everything is drawn in the 1600x900 coordinates of the captures at 12 samples a pixel, then boxed down to 4x (the piece)
and to 1x (the capture)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FRAME_ART = ROOT.parent / 'playthrough_stats_20261107' / 'assets' / 'art'
N = 12  # samples per screen pixel
ART = 29.0 / 164  # screen pixels per art pixel of the frame pieces, as renderPanel scales them at 900p
FRAME = (108.0, 41.06, 423.94, 139.12)  # the name frame's box, x0 y0 x1 y1
OUT = 3.5 * ART  # the art's transparent margin outside the stone

MODES = {
    'lone': dict(enamel=(140, 12, 20), deep=(62, 2, 8), glow=(214, 52, 48), dark=(16, 1, 3),
                 metal=((92, 96, 104), (196, 200, 206), (255, 255, 255))),
    'solo': dict(enamel=(8, 104, 100), deep=(2, 40, 42), glow=(42, 168, 154), dark=(0, 14, 15),
                 metal=((116, 74, 20), (226, 172, 74), (255, 240, 184))),
}


def art(name):
    return np.asarray(Image.open(FRAME_ART / f'obsidian_frame_{name}.png').convert('RGBA'), float)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Canvas:
    def __init__(self, box):
        self.box = box
        self.w, self.h = int((box[2] - box[0]) * N), int((box[3] - box[1]) * N)
        self.x, self.y = np.meshgrid(box[0] + (np.arange(self.w) + 0.5) / N, box[1] + (np.arange(self.h) + 0.5) / N)
        self.rgb = np.zeros((self.h, self.w, 3))  # premultiplied
        self.a = np.zeros((self.h, self.w))

    def put(self, rgb, alpha):
        alpha = np.clip(alpha, 0, 1) * np.ones_like(self.a)
        rgb = np.broadcast_to(np.asarray(rgb, float), self.rgb.shape)
        self.rgb = np.clip(rgb, 0, 255) * alpha[..., None] + self.rgb * (1 - alpha[..., None])
        self.a = alpha + self.a * (1 - alpha)

    def fade(self, mask):
        self.rgb = self.rgb * mask[..., None]
        self.a = self.a * mask

    def polygon(self, points):
        """Signed distance (negative inside) of a polygon in screen coordinates."""
        image = Image.new('L', (self.w, self.h))
        ImageDraw.Draw(image).polygon([((px - self.box[0]) * N, (py - self.box[1]) * N) for px, py in points], fill=255)
        return self.distance(np.asarray(image) > 127)

    @staticmethod
    def distance(mask):
        return (ndimage.distance_transform_edt(~mask) - ndimage.distance_transform_edt(mask)) / N

    def at(self, scale):
        """RGBA image at `scale` samples a pixel."""
        k = N // scale
        full = np.dstack([self.rgb, self.a * 255]).reshape(self.h // k, k, self.w // k, k, 4).mean((1, 3))
        alpha = np.maximum(full[..., 3:], 1e-6) / 255
        full[..., :3] = np.where(full[..., 3:] > 0.2, full[..., :3] / alpha, 0)
        return Image.fromarray(np.clip(full + 0.5, 0, 255).astype('uint8'), 'RGBA')

    def over(self, image):
        k = N
        full = np.dstack([self.rgb, self.a]).reshape(self.h // k, k, self.w // k, k, 4).mean((1, 3))
        base = np.asarray(image, float).copy()
        x0, y0 = self.box[:2]
        part = base[y0:y0 + full.shape[0], x0:x0 + full.shape[1]]
        part[:] = full[..., :3] + part * (1 - full[..., 3:])
        return Image.fromarray(np.clip(base + 0.5, 0, 255).astype('uint8'))


def normal(d, soft=0.0):
    if soft:
        d = ndimage.gaussian_filter(d, soft * N)
    gy, gx = np.gradient(d)
    length = np.hypot(gx, gy) + 1e-9
    return gx / length, gy / length


def light(d, soft=0.0):
    """How much a raised edge faces the light from the upper left, -1 to 1."""
    gx, gy = normal(d, soft)
    return -gx * 0.6 - gy * 0.8


def union(a, b, fillet):
    t = np.clip(0.5 + 0.5 * (b - a) / fillet, 0, 1)
    return b * (1 - t) + a * t - fillet * t * (1 - t)


def frame_rect(c):
    dx = np.maximum(FRAME[0] + OUT - c.x, c.x - FRAME[2] + OUT)
    dy = np.maximum(FRAME[1] + OUT - c.y, c.y - FRAME[3] + OUT)
    return np.maximum(dx, dy)


def border(c, d, along, squeeze=1.0, trim=None):
    """The frame's stone and gold moulding laid along the contour d; `along` runs along it, in pixels."""
    strip = art('top')
    if trim is not None:
        strip = strip.copy()
        strip[34:47, :, :3] = tint(strip[34:47, :, :3], trim)
    row = 3.5 + (-d) / (ART * squeeze)
    col = along / ART
    rgba = [ndimage.map_coordinates(strip[..., i], [row, col % 256], order=1, mode='nearest') for i in range(4)]
    # The art is lit as a top edge; edges facing down or right lose a little of their highlight.
    shade = 1 + 0.10 * light(d, 0.3)
    inside = (d < 0) & (row < 50)
    c.put(np.dstack(rgba[:3]) * shade[..., None], inside * 1.0)
    return 46.5 * ART * squeeze - 3.5 * ART * squeeze  # the depth where the moulding ends


def tint(rgb, metal):
    """Recolours brass by its brightness along a three-stop metal."""
    lum = rgb @ np.array([0.3, 0.59, 0.11]) / 255
    stops = np.array([(0, 0, 0)] + [tuple(m) for m in metal], float)
    return np.dstack([np.interp(lum, [0, 0.28, 0.6, 0.92], stops[:, i]) for i in range(3)])


def noise(c, cell, seed=7):
    rng = np.random.default_rng(seed)
    small = rng.random((int(c.h / N / cell) + 3, int(c.w / N / cell) + 3))
    image = Image.fromarray((small * 255).astype('uint8')).resize((c.w, c.h), Image.BICUBIC)
    return np.asarray(image, float) / 255 - 0.5


def enamel(c, d, mode, centre, size):
    """Glassy enamel inside d < 0, sunk below the metal: dark at the rim, lit from the upper left."""
    m = MODES[mode]
    deep, base, glow = (np.array(m[k], float) for k in ('deep', 'enamel', 'glow'))
    t = np.clip(((c.x - centre[0]) * 0.45 + (c.y - centre[1]) * 0.9) / size * 0.5 + 0.5, 0, 1)
    rgb = base * (1.12 - 0.42 * t)[..., None] + 0
    rgb = rgb * (1 + 0.22 * noise(c, 3.0) + 0.12 * noise(c, 1.2, 9))[..., None]
    edge = np.exp(-np.clip(-d, 0, None) / 1.5)
    rgb = rgb * (1 - edge[..., None] * 0.75) + deep * edge[..., None] * 0.6
    # The glass catches the light on the rim opposite the light source, faintly.
    lip = np.exp(-((d + 1.7) / 0.7) ** 2) * np.clip(-light(d, 0.4), 0, 1)
    rgb = rgb + (glow - rgb) * (0.45 * lip)[..., None]
    c.put(rgb, d < 0)


def cast(c, d, mode, facets=(), cuts=(), bevel=1.3, outline=1.1, size=30.0, top=0.0):
    """A cast-metal glyph: dark contact line, flat faces, bright upper-left edge."""
    m = MODES[mode]
    shadow = ndimage.shift(d, (0.9 * N, 0.5 * N), order=1, mode='nearest')
    c.put(m['dark'], 0.75 * smooth(1 - np.clip(shadow, 0, None) / 1.8))
    c.put(m['dark'], np.clip((outline - d) * 3, 0, 1) * 0.92)
    dark, mid, lit = (np.array(v, float) for v in m['metal'])
    level = 0.70 - 0.22 * np.clip((c.y - top) / size, 0, 1) + 0.05 * noise(c, 1.5, 3)
    for shape, change in facets:
        level = level + change * np.clip(-shape * 2.5 + 0.5, 0, 1)
    edge = np.clip(1 + d / bevel, 0, 1)
    level = level + edge * light(d, 0.25) * 0.42
    for shape in cuts:
        level = level * (1 - 0.93 * np.clip(-shape * 3 + 0.5, 0, 1))
    level = np.clip(level, 0, 1)[..., None]
    rgb = np.where(level < 0.5, dark * (level / 0.5) ** 0.8 + (mid - dark) * np.clip(level / 0.5, 0, 1) ** 2,
                   mid + (lit - mid) * (level - 0.5) * 2)
    c.put(rgb, np.clip(-d * N + 0.5, 0, 1))


# The wolf of emblem_lone.png with its mane cut to a few big locks, in that picture's 320 px coordinates.
WOLF = [(48, 130), (102, 113), (110, 101), (142, 83), (158, 50), (178, 72), (203, 30), (220, 62), (229, 98), (252, 124),
        (243, 124), (262, 160), (263, 190), (240, 172), (234, 206), (190, 244), (192, 212), (172, 236), (134, 278),
        (124, 234), (98, 232), (120, 194), (116, 174), (68, 170), (62, 156), (72, 152), (58, 146)]
WOLF_FACETS = [
    ([(116, 174), (120, 150), (150, 138), (182, 160), (206, 170), (198, 120), (229, 98), (252, 124), (262, 190),
      (240, 172), (234, 206), (190, 244), (192, 212), (134, 278), (124, 234), (98, 232), (120, 194)], -0.20),
    ([(150, 190), (160, 178), (196, 184), (228, 160), (232, 206), (190, 244), (192, 212), (134, 278), (140, 230)],
     -0.12),
]
WOLF_CUTS = [
    [(104, 122), (140, 105), (166, 106), (140, 120), (118, 127)],
    [(66, 154), (112, 148), (134, 157), (110, 160), (72, 163)],
    [(182, 94), (200, 52), (206, 74), (194, 96)],
]
# Upright sword in the same space: broad blade, straight guard, fist, pommel.
SWORD = [(160, 22), (186, 56), (184, 158), (236, 150), (240, 188), (184, 184), (180, 184), (180, 250), (190, 262),
         (176, 286), (144, 286), (130, 262), (140, 250), (140, 184), (136, 184), (80, 188), (84, 150), (136, 158),
         (134, 56)]


def place(points, centre, scale, origin):
    return [((px - origin[0]) * scale + centre[0], (py - origin[1]) * scale + centre[1]) for px, py in points]


def wolf(c, centre, height):
    k = height / 248
    put = lambda pts: c.polygon(place(pts, centre, k, (156, 154)))
    d = c.polygon(place(WOLF, centre, k, (156, 154)))
    cast(c, d, 'lone', [(put(p), v) for p, v in WOLF_FACETS], [put(p) for p in WOLF_CUTS], size=height,
         top=centre[1] - height / 2)


def sword(c, centre, height, fist=True):
    k = height / 264
    put = lambda pts: c.polygon(place(pts, centre, k, (160, 154)))
    d = put(SWORD)
    facets = [(put([(160, 22), (186, 56), (184, 154), (134, 154), (134, 56)]), 0.14),
              (put([(160, 22), (186, 56), (184, 154), (160, 154)]), -0.50)]
    cuts = []
    if fist:
        hand = [(122, 194), (196, 190), (204, 204), (202, 246), (190, 256), (128, 256), (100, 280), (72, 252),
                (104, 224), (108, 204)]
        facets.append((put(hand), -0.10))
        d = np.minimum(d, put(hand))
        facets.append((put([(72, 252), (104, 224), (118, 200), (132, 200), (132, 256), (100, 280)]), -0.22))
        for y in (211, 233):
            cuts.append(put([(142, y - 3), (206, y - 4), (206, y + 4), (142, y + 3)]))
    cast(c, d, 'solo', facets, cuts, size=height, top=centre[1] - height / 2)


def glyph(c, mode, centre, height):
    (wolf if mode == 'lone' else sword)(c, centre, height)


def shield(c, centre, half, up, down, corner=2.5):
    """Heater shield: signed distance. `up` and `down` are the reaches above and below the centre."""
    a = half - corner
    t = np.linspace(0, 1, 40)
    side = [(a * (1 - s ** 2.3), -up * 0.25 + (down - corner + up * 0.25) * s) for s in t]
    points = [(-a, -up + corner), (a, -up + corner)] + side + [(-px, py) for px, py in side[::-1]]
    return c.polygon([(centre[0] + px, centre[1] + py) for px, py in points]) - corner


def disc(c, centre, radius):
    return np.hypot(c.x - centre[0], c.y - centre[1]) - radius


def around(c, centre, radius):
    return (np.arctan2(c.y - centre[1], c.x - centre[0]) + np.pi) * radius


def native(mode):
    return Image.open(ROOT / 'native' / ('play_fp.png' if mode == 'lone' else 'play_solo.png')).convert('RGB')


def stretch(name, c, x0, y0, tile_x=False, tile_y=False):
    """One frame piece sampled with its corner at (x0, y0), RGBA float; zero outside unless tiled."""
    strip = art(name)
    row, col = (c.y - y0) / ART - 0.5, (c.x - x0) / ART - 0.5
    h, w = strip.shape[:2]
    col, row = (col % w if tile_x else col), (row % h if tile_y else row)
    rgba = np.dstack([ndimage.map_coordinates(strip[..., i], [row, col], order=1, mode='nearest') for i in range(4)])
    rgba[..., 3] *= (row >= -0.5) & (row <= h - 0.5) & (col >= -0.5) & (col <= w + 0.5)
    return rgba


def warm(rgb):
    """1 where the art is brass rather than stone."""
    return smooth((rgb[..., 0] - rgb[..., 2] - 14) / 22)


def panel_frame(c, metal=None, line=None):
    """The name frame's border as renderPanel lays it, its brass recast in `metal`."""
    x0, y0, x1, y1 = FRAME
    s = 29.0
    pieces = [('top', x0 + s, y0, (c.x > x0 + s) & (c.x < x1 - s) & (c.y < y0 + s), True, False),
              ('bottom', x0 + s, y1 - s, (c.x > x0 + s) & (c.x < x1 - s) & (c.y > y1 - s), True, False),
              ('right', x1 - s, y0 + s, (c.x > x1 - s) & (c.y > y0 + s) & (c.y < y1 - s), False, True),
              ('tr', x1 - s, y0, (c.x > x1 - s) & (c.y < y0 + s), False, False),
              ('br', x1 - s, y1 - s, (c.x > x1 - s) & (c.y > y1 - s), False, False)]
    for name, px, py, where, tx, ty in pieces:
        if not where.any():
            continue
        rgba = stretch(name, c, px, py, tx, ty)
        rgb = rgba[..., :3]
        if metal is not None:
            w = warm(ndimage.gaussian_filter(rgb, (N * 0.12, N * 0.12, 0)))[..., None]
            rgb = rgb * (1 - w) + tint(rgb, metal) * w
        c.put(rgb, rgba[..., 3] / 255 * where)


def gem(c, mode, centre, radius):
    """A cabochon in a thin metal collet."""
    m = MODES[mode]
    d = disc(c, centre, radius)
    c.put((8, 8, 6), 0.6 * smooth(1 - (d - 0) / 1.4))
    collet = np.array(m['metal'][1], float) * (0.75 + 0.45 * light(d))[..., None]
    c.put(collet, d < 0)
    g = d + max(0.8, radius * 0.2)
    dx, dy = (c.x - centre[0]) / radius, (c.y - centre[1]) / radius
    body = np.array(m['enamel'], float) * 1.05 + (np.array(m['glow'], float) * 1.1 - np.array(m['enamel'], float)) \
        * smooth(((dx + dy) * 0.6 + 0.35))[..., None]
    c.put(body, g < 0)
    c.put((255, 250, 240), 0.85 * smooth(1 - np.hypot(dx + 0.32, dy + 0.36) / 0.30))
