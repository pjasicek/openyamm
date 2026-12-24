"""Shared drawing kit for the name plate marks: the game's own frame texture bent along any outline, enamel, motifs.

Everything is drawn on the 1600x900 screen's coordinates at S samples a pixel and reduced from there."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
UI = HERE.parent.parent.parent
REPO = UI.parent.parent.parent
FRAME = REPO / 'assets_source/engine/icons_x2'
S = 12  # samples a screen pixel; the delivered pieces keep 4 of them
OUT = 4
# The unit frame's scale in the captures (GameplaySoloHud: box 168.5 units wide, corner pieces 30.93 / 2 units).
UNIT = 1.872
CORNER = 30.933333 * UNIT * 0.5
TILE = 48.286179 * UNIT * 0.5
TEXELS = 164 / CORNER
PLATE = (108.6, 41.2, 424.0, 139.2)
MODES = {
    'lone': dict(native='play_fp.png', emblem='emblem_lone.png', deep=(46, 5, 10), base=(108, 13, 21),
                 lit=(164, 34, 38), title='Lone Hero'),
    'solo': dict(native='play_solo.png', emblem='emblem_solo.png', deep=(5, 34, 36), base=(12, 78, 78),
                 lit=(44, 132, 126), title='Solo Run'),
}


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def noise(shape, cell, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, int(shape[0] / cell) + 2), max(2, int(shape[1] / cell) + 2))) * 255
    layer = Image.fromarray(small.astype('uint8')).resize((shape[1], shape[0]), Image.BICUBIC)
    return np.asarray(layer, float) / 255 - 0.5


class Canvas:
    """A premultiplied RGBA layer over a box of the screen."""

    def __init__(self, box):
        self.box = box
        self.w, self.h = int((box[2] - box[0]) * S), int((box[3] - box[1]) * S)
        self.rgb = np.zeros((self.h, self.w, 3))
        self.a = np.zeros((self.h, self.w))
        self.x, self.y = np.meshgrid(box[0] + (np.arange(self.w) + 0.5) / S, box[1] + (np.arange(self.h) + 0.5) / S)

    def over(self, rgb, alpha):
        alpha = np.clip(np.broadcast_to(alpha, self.a.shape), 0, 1)
        rgb = np.broadcast_to(np.asarray(rgb, float), self.rgb.shape)
        self.rgb = rgb * alpha[..., None] + self.rgb * (1 - alpha[..., None])
        self.a = alpha + self.a * (1 - alpha)

    def image(self, picture, x, y, width, height):
        """An RGBA picture at a place on the screen."""
        size = (max(1, round(width * S)), max(1, round(height * S)))
        small = picture.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA')
        layer = Image.new('RGBA', (self.w, self.h))
        layer.paste(small, (round((x - self.box[0]) * S), round((y - self.box[1]) * S)))
        data = np.asarray(layer, float)
        self.over(data[..., :3], data[..., 3] / 255)

    def picture(self, scale):
        rgb = self.rgb / np.maximum(self.a, 1e-6)[..., None]
        data = np.dstack([np.clip(rgb, 0, 255), np.clip(self.a, 0, 1) * 255]).astype('uint8')
        size = (round(self.w * scale / S), round(self.h * scale / S))
        return Image.fromarray(data, 'RGBA').convert('RGBa').resize(size, Image.BOX).convert('RGBA')


def distance(mask):
    """Signed distance in screen pixels, negative inside, and the arc length along the outline of its nearest point."""
    inside = ndimage.distance_transform_edt(mask)
    outside = ndimage.distance_transform_edt(~mask)
    return (np.where(mask, 0.5 - inside, outside - 0.5)) / S


def along(canvas, outline):
    """Arc length of the nearest point of a polyline outline (screen coordinates) for every sample."""
    points = np.asarray(outline, float)
    step = np.hypot(*np.diff(points, axis=0).T)
    length = np.concatenate([[0], np.cumsum(step)])
    dense = np.linspace(0, length[-1], int(length[-1] * 6))
    curve = np.column_stack([np.interp(dense, length, points[:, i]) for i in (0, 1)])
    _, index = cKDTree(curve).query(np.column_stack([canvas.x.ravel(), canvas.y.ravel()]), workers=4)
    return dense[index].reshape(canvas.x.shape)


def frame_strip():
    """The game's top border: rows are the depth from the outline, columns the way along it."""
    return np.asarray(Image.open(FRAME / 'obsidian_frame_top.png').convert('RGBA'), float)


def bent_frame(canvas, depth, length, low=0.0, high=9.0, shade=None):
    """The game's border texture along any outline: depth in screen pixels from the outer edge."""
    strip = frame_strip()
    v = np.clip(depth * TEXELS + 1.0, 0, strip.shape[0] - 1)
    u = (length * TEXELS * 256 / (TILE * TEXELS)) % strip.shape[1]
    data = np.dstack([ndimage.map_coordinates(strip[..., c], [v, u], order=1, mode='grid-wrap') for c in range(4)])
    rgb = data[..., :3]
    if shade is not None:
        rgb = rgb * shade[..., None]
    canvas.over(rgb, data[..., 3] / 255 * ((depth >= low) & (depth <= high)))


def lighting(d):
    gy, gx = np.gradient(ndimage.gaussian_filter(d, S * 0.6))
    return (-gx * 0.55 - gy * 0.83) / (np.hypot(gx, gy) + 1e-9)


def enamel(canvas, mode, d, top, bottom, seed=3):
    """Translucent enamel over struck metal: darker at the rim, lit from the upper left. d is negative inside."""
    look = MODES[mode]
    deep, base, lit = (np.array(look[key], float) for key in ('deep', 'base', 'lit'))
    height = np.clip((canvas.y - top) / (bottom - top), 0, 1)
    tone = 0.62 - 0.42 * height + 0.28 * noise(canvas.a.shape, 5 * S, seed) + 0.16 * noise(canvas.a.shape, 1.6 * S, 9)
    tone = np.clip(tone, 0, 1) * smooth(0.0, 5.0, -d)
    rgb = np.where((tone < 0.5)[..., None], deep + (base - deep) * (tone * 2)[..., None],
                   base + (lit - base) * (tone * 2 - 1)[..., None])
    canvas.over(rgb, smooth(0.08, -0.08, d))


def motif(mode, crop=True):
    """The emblem's figure without its field and rim."""
    picture = Image.open(UI / 'assets' / MODES[mode]['emblem']).convert('RGBA')
    data = np.asarray(picture, float)
    r, g, b, a = (data[..., i] for i in range(4))
    y, x = np.mgrid[0:data.shape[0], 0:data.shape[1]]
    if mode == 'lone':
        figure = smooth(0.34, 0.62, (g + 4) / (r + 6))
        inner = ndimage.distance_transform_edt(a > 128) > 21
        inner &= (y > 24)
    else:
        figure = smooth(0.85, 1.25, (r + 6) / (b + 6))
        inner = np.hypot(x - 160, y - 160) < 137
    alpha = figure * inner
    # Only the big connected shapes: specks of the field's texture go.
    label, count = ndimage.label(alpha > 0.4)
    sizes = ndimage.sum(np.ones_like(alpha), label, np.arange(count + 1))
    keep = np.isin(label, [i for i in range(1, count + 1) if sizes[i] > 250])
    filled = ndimage.binary_fill_holes(keep)
    # Holes inside the figure (dark slits between the plates, the ear) belong to it when small.
    holes, count = ndimage.label(filled & ~keep)
    sizes = ndimage.sum(np.ones_like(alpha), holes, np.arange(count + 1))
    keep |= np.isin(holes, [i for i in range(1, count + 1) if sizes[i] < 700])
    alpha = ndimage.gaussian_filter(keep.astype(float), 0.8)
    result = Image.fromarray(np.dstack([data[..., :3], alpha * 255]).astype('uint8'), 'RGBA')
    return result.crop(result.getbbox()) if crop else result


def place_motif(canvas, mode, centre, height, lift=1.25, star=True):
    """The figure as a relief: a soft shadow under it, a touch more contrast than the big art needs."""
    figure = motif(mode)
    if mode == 'lone' and not star:
        data = np.asarray(figure).copy()
        label, count = ndimage.label(data[..., 3] > 60)
        sizes = ndimage.sum(np.ones(label.shape), label, np.arange(count + 1))
        data[..., 3] = np.where(label == int(np.argmax(sizes[1:]) + 1), data[..., 3], 0)
        figure = Image.fromarray(data, 'RGBA')
        figure = figure.crop(figure.getbbox())
    width = height * figure.width / figure.height
    x, y = centre[0] - width / 2, centre[1] - height / 2
    shadow = Canvas(canvas.box)
    shadow.image(figure, x, y, width, height)
    soft = ndimage.gaussian_filter(np.roll(shadow.a, (int(1.0 * S), int(0.7 * S)), (0, 1)), 0.9 * S)
    canvas.over((0, 0, 0), soft * 0.75)
    data = np.asarray(figure, float).copy()
    data[..., :3] = np.clip((data[..., :3] / 255) ** 0.88 * 255 * lift - 14, 0, 255)
    canvas.image(Image.fromarray(data.astype('uint8'), 'RGBA'), x, y, width, height)


def native(mode):
    return Image.open(UI / 'native' / MODES[mode]['native']).convert('RGB')


def paste(screen, canvas):
    layer = canvas.picture(1)
    screen.paste(layer, (int(canvas.box[0]), int(canvas.box[1])), layer)


def font(name, size):
    files = {'title': 'fondamento_regular.ttf', 'plain': 'openyamm_lucida_faithful.ttf'}
    return ImageFont.truetype(str(REPO / 'assets_dev/engine/fonts/truetype' / files[name]), round(size))


def look(pictures, path, crop=(0, 0, 520, 200), zoom=1):
    """The same crop of several screens, one under another."""
    w, h = (crop[2] - crop[0]) * zoom, (crop[3] - crop[1]) * zoom
    columns = 2 if zoom == 1 else 1
    rows = (len(pictures) + columns - 1) // columns
    sheet = Image.new('RGB', (w * columns, h * rows))
    for i, picture in enumerate(pictures):
        part = picture.crop(crop).resize((w, h), Image.LANCZOS if zoom > 1 else Image.NEAREST)
        sheet.paste(part, (i % columns * w, i // columns * h))
    sheet.save(path)
