"""Shared tools of the portrait rim studies: a supersampled canvas over the portrait, bevelled metal shapes, leaves and
fangs placed along the oval, and the figures cut from the painted emblems."""
import math
from pathlib import Path

import cairo
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_fill_holes, distance_transform_edt, gaussian_filter, label, shift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
BOX_W, BOX_H = 176, 192   # the area of the 1600x900 screen the pieces cover, from its top left corner
N = 8                     # canvas pixels per screen pixel
CX, CY, RX, RY = 74.6, 89.8, 59.9, 77.6   # the middle line of the medallion's brass ring
# Sockets drawn over the rim (centre, outer radius): quick items, weapon in hand, level.
SOCKETS = [(22.8, 28.6, 18.4), (17.0, 70.8, 18.2), (136.0, 46.8, 15.2), (29.0, 151.0, 20.6)]

BRASS = (168, 146, 104)
GOLD = (196, 150, 66)
IRON = (92, 92, 94)
SILVER = (190, 188, 184)
LIGHT = np.array([-0.5, -0.68, 0.54])


def at(theta, out=0.0):
    """A point of the ring, degrees clockwise from the right (90 is the foot), `out` pixels outside its middle line."""
    t = math.radians(theta)
    n = np.array([math.cos(t) / RX, math.sin(t) / RY])
    n /= np.hypot(*n)
    return np.array([CX + RX * math.cos(t), CY + RY * math.sin(t)]) + n * out


def outward(theta):
    return at(theta, 1) - at(theta, 0)


class Canvas:
    def __init__(self):
        self.h, self.w = BOX_H * N, BOX_W * N
        self.rgb = np.zeros((self.h, self.w, 3))   # premultiplied, 0-255
        self.a = np.zeros((self.h, self.w))

    def mask(self, draw):
        surface = cairo.ImageSurface(cairo.FORMAT_A8, self.w, self.h)
        c = cairo.Context(surface)
        c.scale(N, N)
        draw(c)
        surface.flush()
        data = np.frombuffer(surface.get_data(), np.uint8).reshape(self.h, surface.get_stride())
        return data[:, :self.w].astype(float) / 255

    def over(self, rgb, a):
        self.rgb = np.asarray(rgb, float) * a[..., None] + self.rgb * (1 - a)[..., None]
        self.a = a + self.a * (1 - a)

    def shadow(self, mask, blur=0.8, dx=0.4, dy=0.8, strength=0.6, grow=0.0):
        ys, xs = np.nonzero(mask > 0.02)
        if len(ys) == 0:
            return
        pad = int((3 * blur + grow + max(dx, dy) + 1) * N)
        box = (slice(max(0, ys.min() - pad), ys.max() + pad), slice(max(0, xs.min() - pad), xs.max() + pad))
        m = mask[box]
        if grow:
            m = (distance_transform_edt(m < 0.5) < grow * N).astype(float)
        full = np.zeros_like(mask)
        full[box] = shift(gaussian_filter(m, blur * N), (dy * N, dx * N), order=0)
        self.over(np.zeros(3), np.clip(full * strength, 0, 1))

    def cut(self, keep):
        self.rgb *= keep[..., None]
        self.a *= keep

    def metal(self, mask, colour, bevel=1.4, relief=1.0, gloss=0.5, edge=0.35, crease=None, flat=0.0):
        """A raised piece of metal: rounded over `bevel` pixels from its outline, lit from the upper left.
        `edge` darkens its outline so that it parts from what lies under it."""
        ys, xs = np.nonzero(mask > 0.02)
        if len(ys) == 0:
            return
        y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
        m = mask[y0:y1, x0:x1]
        d = distance_transform_edt(m > 0.5) / N
        if crease is not None:
            d = np.minimum(d, crease[y0:y1, x0:x1])
        t = np.clip(d / bevel, 0, 1)
        height = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * bevel * relief
        height = gaussian_filter(height, 0.22 * N)
        gy, gx = np.gradient(height * N)
        length = np.sqrt(gx ** 2 + gy ** 2 + 1)
        lit = (-(gx * LIGHT[0] + gy * LIGHT[1]) + LIGHT[2]) / length
        tone = 0.42 + 0.95 * np.clip(lit, -0.25, 1)
        spec = np.clip(lit, 0, 1) ** 14 * gloss
        rgb = np.array(colour, float) * tone[..., None] + np.array([255, 244, 214]) * spec[..., None]
        rgb *= (1 - edge * np.clip(1 - d / 0.45, 0, 1))[..., None]
        full = np.zeros((self.h, self.w, 3))
        full[y0:y1, x0:x1] = np.clip(rgb, 0, 255)
        self.over(full, mask)

    def image(self, picture, x, y, width, angle=0.0, flip=False, shadow=0.55):
        """A painted RGBA figure, `width` screen pixels wide with its top left at (x, y)."""
        if flip:
            picture = picture.transpose(Image.FLIP_LEFT_RIGHT)
        if angle:
            picture = picture.convert('RGBa').rotate(angle, Image.BICUBIC, expand=True).convert('RGBA')
            picture = picture.crop(picture.getchannel('A').getbbox())
        size = (round(width * N), round(width * N * picture.height / picture.width))
        p = picture.convert('RGBa').resize(size, Image.LANCZOS)
        layer = Image.new('RGBa', (self.w, self.h))
        layer.paste(p, (round(x * N), round(y * N)))
        data = np.asarray(layer, float)
        a = data[..., 3] / 255
        if shadow:
            self.shadow(a, 0.9, 0.3, 0.7, shadow, 0.5)
        self.rgb = np.minimum(data[..., :3], 255) + self.rgb * (1 - a)[..., None]
        self.a = a + self.a * (1 - a)
        return a

    def pieces(self, scale=4):
        rgba = np.dstack([np.clip(self.rgb, 0, 255), np.clip(self.a, 0, 1) * 255]).round().astype('uint8')
        return Image.fromarray(rgba, 'RGBa').resize((BOX_W * scale, BOX_H * scale), Image.BOX)


def polygon(points):
    def draw(c):
        for k, p in enumerate(points):
            (c.move_to if k == 0 else c.line_to)(*p)
        c.close_path()
        c.fill()
    return draw


def blade(base, direction, length, width, curve=0.0, belly=0.38):
    """A leaf or fang from `base` along `direction` (unit vector); `curve` bends its tip sideways."""
    d = np.asarray(direction, float)
    d /= np.hypot(*d)
    s = np.array([-d[1], d[0]])
    b = np.asarray(base, float)
    tip = b + d * length + s * curve
    left, right = b + s * width / 2, b - s * width / 2

    def draw(c):
        c.move_to(*b)
        p1, p2 = b + s * width * 0.62 + d * length * belly * 0.5, b + s * (width * 0.5 + curve * 0.5) + d * length * 0.75
        c.curve_to(*p1, *p2, *tip)
        p3, p4 = b + s * (-width * 0.5 + curve * 0.5) + d * length * 0.75, b - s * width * 0.62 + d * length * belly * 0.5
        c.curve_to(*p3, *p4, *b)
        c.close_path()
        c.fill()
    return draw


def fang(base, direction, length, width, curve=0.0):
    d = np.asarray(direction, float)
    d /= np.hypot(*d)
    s = np.array([-d[1], d[0]])
    b = np.asarray(base, float)
    tip = b + d * length + s * curve

    def draw(c):
        c.move_to(*(b + s * width / 2))
        c.curve_to(*(b + s * width * 0.5 + d * length * 0.4), *(b + s * (width * 0.25 + curve * 0.35) + d * length * 0.7), *tip)
        c.curve_to(*(b + s * (-width * 0.2 + curve * 0.35) + d * length * 0.6), *(b - s * width * 0.5 + d * length * 0.3),
                   *(b - s * width / 2))
        c.close_path()
        c.fill()
    return draw


def ring(width, start=0, end=360, out=0.0):
    def draw(c):
        c.set_line_width(width)
        steps = max(8, int(abs(end - start)))
        for k in range(steps + 1):
            p = at(start + (end - start) * k / steps, out)
            (c.move_to if k == 0 else c.line_to)(*p)
        if abs(end - start) >= 360:
            c.close_path()
        c.stroke()
    return draw


def sockets_keep(canvas):
    """1 where the rim's art may show: the game draws the sockets over it."""
    def draw(c):
        for x, y, r in SOCKETS:
            c.arc(x, y, r, 0, 2 * math.pi)
            c.fill()
    return 1 - canvas.mask(draw)


def figure(name, letter):
    """The wolf's head or the gauntlet with its sword, cut from the painted emblem without its field."""
    image = Image.open(ROOT / 'art' / 'raw' / f'{name}_{letter}.png').convert('RGB')
    rgb = np.asarray(image, float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    if name == 'lone':
        # Silver against crimson: green follows red on the wolf only.
        ratio = (g + 6) / (r + 14)
        alpha = np.clip((ratio - 0.42) / 0.26, 0, 1)
    else:
        # Gold against teal: red leads blue on the gold only.
        alpha = np.clip((r - b - 4) / 26, 0, 1) * np.clip((r - g + 14) / 14, 0, 1)
    return rgb, alpha


def cut_figure(name, letter):
    """The figure alone, cropped: the emblem's rim and star are dropped."""
    rgb, a = figure(name, letter)
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w]
    if name == 'solo':
        # The gauntlet's cuff touches the medal's rim: the rim's inner edge cuts it.
        # The sword's point lies on the rim, so it keeps its own taper instead.
        blade_area = (np.abs(x - 512) < 90) & (y < 300)
        cuff = np.clip((388 - np.hypot(x - 512, y - 512)) / 3, 0, 1)
        point = np.clip(((y - 92) * 0.95 - np.abs(x - 512)) / 3, 0, 1)
        a = a * np.where(blade_area, point, cuff)
        # The dark gaps between the fingers belong to the fist.
        solid = binary_fill_holes(binary_closing(np.pad(a > 0.35, 20), iterations=14))[20:-20, 20:-20]
        a = np.maximum(a, np.clip(gaussian_filter(solid.astype(float), 2) * 2 - 1, 0, 1))
    lab, count = label(a > 0.35)
    best, size = 0, 0
    for k in range(1, count + 1):
        ys, xs = np.nonzero(lab == k)
        if xs.max() - xs.min() < 690 and len(ys) > size:
            best, size = k, len(ys)
    a = a * (gaussian_filter((lab == best).astype(float), 5 if name == 'solo' else 2) > 0.03)
    ys, xs = np.nonzero(a > 0.1)
    return save_rgba(rgb, a, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def save_rgba(rgb, alpha, box=None):
    out = Image.fromarray(np.dstack([rgb, np.clip(alpha, 0, 1) * 255]).round().astype('uint8'), 'RGBA')
    if box:
        out = out.crop(box)
    return out


def composite(piece4, mode):
    """The native capture with the piece on it at 1x."""
    capture = Image.open(ROOT / 'native' / ('play_fp.png' if mode == 'lone' else 'play_solo.png')).convert('RGB')
    small = np.asarray(piece4.resize((BOX_W, BOX_H), Image.BOX), float)
    base = np.asarray(capture, float).copy()
    area = base[:BOX_H, :BOX_W]
    area[:] = np.clip(small[..., :3] + area * (1 - small[..., 3:] / 255), 0, 255)
    return Image.fromarray(base.round().astype('uint8'))
