"""Bends the name frame's own stone and gold border along a new outline that has the mode's emblem built in.

    python3 art/explore/c1/contour.py            the two finalists, their pieces and full captures
    python3 art/explore/c1/contour.py roughs DIR  every idea, enlarged crops into DIR

The border is not painted: each pixel samples the native obsidian_frame_* strips by its depth under the outline and its
way along it, so stone veins, highlights and the gold line are the game's own. Coordinates are 1600x900 screen pixels."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPO = HERE.parents[5]
ICONS = REPO / 'assets_source/engine/icons_x2'
S = 1.875  # HUD units to pixels at 900 lines
FRAME = ((7.47 + 50.1) * S, (6.4 + 15.5) * S, (7.47 + 218.6) * S, (6.4 + 67.8) * S)  # renderPanel's rect
TEXEL = 164 / (30.933333 * S * 0.5)  # frame texels per screen pixel
STONE = 5.75  # depth where the dark groove before the gold line starts
EDGE = 10.2  # depth of the whole border
LIP = 0.75  # the art's outline lies this far inside the rect
SS = 3
OUT = 4  # the pieces' scale
N = SS * OUT


def load(name):
    return np.asarray(Image.open(ICONS / f'{name}.png').convert('RGBA'), float)


def strips():
    """The four border strips turned so that row = depth and column = way along; index: up, right, down, left."""
    top = load('obsidian_frame_top')[:60]
    right = load('obsidian_frame_right')[:, ::-1].transpose(1, 0, 2)[:60]
    bottom = load('obsidian_frame_bottom')[::-1][:60]
    left = load('obsidian_frame_left').transpose(1, 0, 2)[:60]
    return [top, right, bottom, left]


STRIPS = strips()


class Grid:
    def __init__(self, box, n):
        self.box, self.n = box, n
        self.w, self.h = int((box[2] - box[0]) * n), int((box[3] - box[1]) * n)
        self.x, self.y = np.meshgrid(box[0] + (np.arange(self.w) + 0.5) / n, box[1] + (np.arange(self.h) + 0.5) / n)


def sdf(mask, n):
    """Negative inside, in screen pixels."""
    return (ndimage.distance_transform_edt(~mask) - ndimage.distance_transform_edt(mask)) / n


def grow(mask, r, n):
    return sdf(mask, n) < r


def fillet(mask, r, n):
    """Rounds the inner corners only."""
    return grow(grow(mask, r, n), -r, n)


def rounded(mask, r, n):
    """Rounds the outer corners only."""
    return grow(grow(mask, -r, n), r, n)


def trace(mask):
    """The outline of the largest shape as ordered pixel points (Moore neighbours, clockwise on screen)."""
    label, count = ndimage.label(mask)
    if count > 1:
        sizes = ndimage.sum(mask, label, range(1, count + 1))
        mask = label == 1 + int(np.argmax(sizes))
    mask = np.pad(mask, 1)
    row = int(np.argmax(mask.any(1)))
    start = (row, int(np.argmax(mask[row])))
    ring = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]
    points, here, back = [start], start, 0
    while True:
        for k in range(1, 9):
            way = (back + k) % 8
            there = (here[0] + ring[way][0], here[1] + ring[way][1])
            if mask[there]:
                back = (way + 5) % 8 if way % 2 else (way + 6) % 8
                here = there
                break
        if here == start and len(points) > 8:
            break
        points.append(here)
    return np.array(points, float)[:, ::-1] - 1


class Outline:
    """A smooth closed curve: signed depth, way along and normal for any pixel."""

    def __init__(self, mask, grid, smooth=0.5):
        points = trace(mask)
        points = np.stack([grid.box[0] + (points[:, 0] + 0.5) / grid.n, grid.box[1] + (points[:, 1] + 0.5) / grid.n], 1)
        points = ndimage.gaussian_filter1d(points, smooth * grid.n, axis=0, mode='wrap')
        step = np.hypot(*(np.roll(points, -1, 0) - points).T)
        way = np.concatenate([[0], np.cumsum(step)])
        ends = np.vstack([points, points[:1]])
        at = np.arange(0, way[-1], 0.05)
        self.points = np.stack([np.interp(at, way, ends[:, k]) for k in (0, 1)], 1)
        self.way = at
        tangent = np.roll(self.points, -4, 0) - np.roll(self.points, 4, 0)
        tangent /= np.hypot(*tangent.T)[:, None]
        # Clockwise on a y-down screen: the outward normal is the tangent turned left.
        self.normal = np.stack([tangent[:, 1], -tangent[:, 0]], 1)
        self.tree = cKDTree(self.points)

    def at(self, x, y):
        shape = x.shape
        q = np.stack([x.ravel(), y.ravel()], 1)
        _, i = self.tree.query(q, workers=8)
        delta = q - self.points[i]
        depth = -(delta * self.normal[i]).sum(1)
        far = np.hypot(*delta.T)
        depth = np.where(np.abs(depth) > 0.6 * far, np.sign(depth) * far, np.where(depth >= 0, far, -far))
        return depth.reshape(shape), self.way[i].reshape(shape), self.normal[i].reshape(shape + (2,))


def border(depth, way, normal, offset=0.0):
    """The native border's colour and alpha at a depth under an outline."""
    row = (depth + LIP) * TEXEL
    column = (way + offset) * TEXEL
    nx, ny = normal[..., 0], normal[..., 1]
    weights = np.stack([np.clip(-ny, 0, 1), np.clip(nx, 0, 1), np.clip(ny, 0, 1), np.clip(-nx, 0, 1)]) ** 2
    total = np.zeros(depth.shape + (4,))
    for strip, weight in zip(STRIPS, weights):
        for c in range(4):
            wrapped = np.pad(strip[..., c], ((0, 0), (2, 2)), mode='wrap')
            total[..., c] += weight * ndimage.map_coordinates(wrapped, [np.clip(row, 0, 59), column % 256 + 2], order=1)
    return total[..., :3], np.clip(total[..., 3] / 250, 0, 1)


SURFACE = np.asarray(Image.open(ICONS / 'obsidian_reading_surface.png').convert('RGB'), float)


def surface(grid):
    """The panel's own ground, mapped as appendSurface does."""
    inset = 8.533333 * S * 0.5
    u = (grid.x - FRAME[0] - inset) / (640 * S) * SURFACE.shape[1]
    v = (grid.y - FRAME[1] - inset) / (480 * S) * SURFACE.shape[0]
    return np.stack([ndimage.map_coordinates(SURFACE[..., c], [v, u], order=1, mode='mirror') for c in range(3)], -1)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# The corner ornament's two leaf sprigs, traced on obsidian_frame_tr (164 x 164).
SPRIG_LEFT = [(15, 13), (17, 10), (21, 9), (28, 15), (38, 23), (49, 27), (56, 26.5), (47, 21), (41, 14), (41, 9),
              (45, 7.5), (49, 12), (58, 22), (75, 24.5), (86, 26), (98, 28), (110, 35), (117, 43), (108, 40), (98, 38),
              (88, 38), (78, 40), (69, 47), (62, 55), (65, 66), (63, 72), (57, 75.5), (50, 72), (45, 65), (43, 59.5),
              (36, 60), (31, 56), (31, 49), (37, 42), (29, 37), (21, 30), (17, 22)]
SPRIG_DOWN = [(128, 57), (133, 72), (135, 85), (139, 97), (146, 106), (154, 108), (159, 111), (156, 117), (149, 116),
              (143, 112), (138, 106), (143, 117), (149, 126), (153, 131), (151, 136), (145, 137), (136, 133), (128, 124),
              (124, 112), (121, 119), (115, 125), (107, 121), (104, 113), (105, 109), (97, 107), (92, 99), (94, 92.5),
              (98, 92.5), (104, 96), (112, 92), (119, 84), (122, 74), (121, 62), (116, 50), (122, 50)]


def ornament(name, polygon):
    """A cut-out of a frame piece with a soft edge."""
    art = load(name)
    big = Image.new('L', (164 * 8, 164 * 8), 0)
    ImageDraw.Draw(big).polygon([(px * 8, py * 8) for px, py in polygon], fill=255)
    mask = ndimage.gaussian_filter(np.asarray(big, float) / 255, 6)
    mask = mask.reshape(164, 8, 164, 8).mean((1, 3))
    art[..., 3] = art[..., 3] * mask
    return art


def place(layer, art, grid, x, y, anchor, scale=1.0, angle=0.0, flip=False):
    """Lays art (texels) on the layer with its anchor texel at (x, y)."""
    turn = np.deg2rad(angle)
    dx, dy = (grid.x - x) * TEXEL / scale, (grid.y - y) * TEXEL / scale
    u = np.cos(turn) * dx + np.sin(turn) * dy
    v = -np.sin(turn) * dx + np.cos(turn) * dy
    u = (-u if flip else u) + anchor[0]
    v = v + anchor[1]
    lay(layer, sample(art, u, v))


def sample(art, u, v):
    premul = np.dstack([art[..., :3] * art[..., 3:] / 255, art[..., 3:]])
    got = np.stack([ndimage.map_coordinates(premul[..., c], [v - 0.5, u - 0.5], order=1, cval=0) for c in range(4)], -1)
    alpha = got[..., 3:] / 255
    return np.dstack([got[..., :3] / np.maximum(alpha, 1e-4), alpha])


def lay(layer, over):
    a = over[..., 3:]
    under = layer[..., 3:]
    alpha = a + under * (1 - a)
    layer[..., :3] = (over[..., :3] * a + layer[..., :3] * under * (1 - a)) / np.maximum(alpha, 1e-4)
    layer[..., 3:] = alpha


def paint(layer, rgb, alpha):
    lay(layer, np.dstack([np.broadcast_to(rgb, alpha.shape + (3,)), alpha]))


# The emblems: the outline and the middle of the field in texels of the 320 px art.
class Emblem:
    def __init__(self, mode):
        self.mode = mode
        art = np.asarray(Image.open(ROOT / 'assets' / f'emblem_{mode}.png').convert('RGBA'), float)
        self.art = art.copy()
        self.art[..., 3] = 255
        if mode == 'lone':
            self.without_star()
        self.shape = art[..., 3] > 128
        # The figure's place in the window: a nudge in texels and its size.
        self.nudge, self.zoom = ((4, -5), 1.0) if mode == 'lone' else ((0, 1), 0.96)
        self.centre = (160.0, 160.0)
        self.width = 276.0 if mode == 'lone' else 320.0


    def without_star(self):
        """At this size the star is three stray pixels over the wolf's ear: the field closes over it."""
        box = np.s_[10:60, 138:182]
        r, g, b = (self.art[box][..., c] for c in range(3))
        ys = np.arange(10, 60)[:, None]
        star = (g > 38) & (r - b > 25) & (ys < 56)
        star = ndimage.binary_dilation(star, iterations=4) & (ys < 58)
        soft = ndimage.gaussian_filter(star.astype(float), 1.2)[..., None]
        self.art[box] = self.art[box] * (1 - soft) + self.art[10:60, 86:130].mean((0, 1)) * soft


EMBLEMS = {mode: Emblem(mode) for mode in ('lone', 'solo')}


def emblem_mask(emblem, grid, centre, scale):
    u = (grid.x - centre[0]) / scale + emblem.centre[0]
    v = (grid.y - centre[1]) / scale + emblem.centre[1]
    return ndimage.map_coordinates(emblem.shape.astype(float), [v - 0.5, u - 0.5], order=1, cval=0) > 0.5


def frame_mask(grid):
    left, top, right, bottom = FRAME
    return (grid.x > left + LIP) & (grid.x < right - LIP) & (grid.y > top + LIP) & (grid.y < bottom - LIP)


def field(layer, emblem, grid, depth, centre, scale, window, punch=1.0):
    """The emblem's coloured field and figure in the window whose gold line ends at depth `window`."""
    u = (grid.x - centre[0]) / scale / emblem.zoom + emblem.centre[0] - emblem.nudge[0]
    v = (grid.y - centre[1]) / scale / emblem.zoom + emblem.centre[1] - emblem.nudge[1]
    got = sample(emblem.art, np.clip(u, 0.5, 319.5), np.clip(v, 0.5, 319.5))[..., :3]
    got = got * punch
    # The gold line throws its shadow on the field, as it does on the panel.
    got = got * (0.35 + 0.65 * smoothstep(window - 0.6, window + 1.7, depth))[..., None]
    paint(layer, got, np.clip((depth - window + 0.25) * 2, 0, 1))


GOLD_IN = 8.35  # depth where the bright gold line ends


def build(mode, spec):
    """One design: returns the layer (premultiplied later) on the spec's box."""
    emblem = EMBLEMS[mode]
    p = dict(spec, **spec.get(mode, {}))
    grid = Grid(p['box'], N)
    whole = Grid((FRAME[0] - 10, -12, 500, 200), 8)
    scale = p['width'] / emblem.width
    centre = p['centre']
    inner = emblem_mask(emblem, whole, centre, scale)
    if p.get('soften', 0):
        inner = rounded(inner, p['soften'], whole.n)
    outer = grow(inner, STONE, whole.n)
    if p.get('stone_round', 0):
        outer = rounded(outer, p['stone_round'], whole.n)
    shape = outer | frame_mask(whole)
    if 'extra' in p:
        shape |= p['extra'](whole)
    shape = fillet(shape, p['fillet'], whole.n)
    outline = Outline(shape, whole)
    window = Outline(inner, whole, 0.25)

    depth, way, normal = outline.at(grid.x, grid.y)
    wdepth, wway, wnormal = window.at(grid.x, grid.y)
    layer = np.zeros((grid.h, grid.w, 4))
    inside = np.clip(depth * N / 2 + 0.5, 0, 1)
    ground = surface(grid) * p.get('ground', 1.0)
    paint(layer, ground, inside)
    # The way along is counted so that the top edge's veins meet the native tiles.
    rgb, alpha = border(depth, way, normal, p.get('phase', 0.0))
    paint(layer, rgb, alpha * (depth > -LIP) * np.clip((EDGE - depth) * 3, 0, 1))
    for args in p.get('under', []):
        place(layer, args[0], grid, *args[1:])
    if p.get('backing', True):
        # The window's own dark seat where the outline leaves it free.
        paint(layer, np.array([8, 9, 8.0]), 0.8 * smoothstep(-2.4, 0.0, wdepth) * (depth > 0)
              * smoothstep(STONE - 0.5, STONE + 1.5, depth))
    rgb, alpha = border(wdepth + STONE, wway, wnormal)
    ring = (wdepth > -0.2) & (depth > 1)
    paint(layer, rgb * p.get('gold', 1.12), alpha * ring * np.clip((wdepth + 0.2) * 4, 0, 1))
    field(layer, emblem, grid, wdepth + STONE, centre, scale, GOLD_IN, p.get('punch', 1.12))
    for args in p.get('over', []):
        place(layer, args[0], grid, *args[1:])
    layer[..., 3] *= p['keep'](grid, depth, wdepth)
    return layer


def shrink(layer, factor):
    h, w = layer.shape[0] // factor, layer.shape[1] // factor
    premul = np.dstack([layer[..., :3] * layer[..., 3:], layer[..., 3:]])
    small = premul[:h * factor, :w * factor].reshape(h, factor, w, factor, 4).mean((1, 3))
    return np.dstack([small[..., :3] / np.maximum(small[..., 3:], 1e-4), small[..., 3:]])


def to_image(layer):
    return Image.fromarray(np.dstack([np.clip(layer[..., :3], 0, 255), layer[..., 3] * 255]).round().astype('uint8'),
                           'RGBA')


def composite(mode, piece, box):
    """The native capture with the 4x piece drawn at 1x."""
    screen = Image.open(ROOT / 'native' / ('play_fp.png' if mode == 'lone' else 'play_solo.png')).convert('RGBA')
    small = to_image(shrink(piece, OUT))
    screen.alpha_composite(small, (int(box[0]), int(box[1])))
    return screen.convert('RGB')


LEFT, DOWN = ornament('obsidian_frame_tr', SPRIG_LEFT), ornament('obsidian_frame_tr', SPRIG_DOWN)
TR = (FRAME[2] - 29.0, FRAME[1])


def corner_keep(grid, depth, wdepth):
    """Redraws only the corner and fades into the native border on both sides."""
    along_top = smoothstep(362, 370, grid.x) * (grid.y < 57)
    along_side = (1 - smoothstep(88, 96, grid.y)) * (grid.x > np.where(grid.y < 74, 410.4, 412.6))
    return np.maximum(np.maximum(along_top, along_side), wdepth > -2.5)


def side_keep(grid, depth, wdepth):
    """Redraws only the right border between the two corner ornaments, where the panel opens into the bulge."""
    near = grid.x > 412.4
    bulge = (grid.x > 423.3) | (wdepth > -2.6)
    middle = smoothstep(64, 67, grid.y) * (1 - smoothstep(112, 115, grid.y))
    return np.where(bulge, 1.0, near * middle)


def shoulder(grid):
    """A swept shoulder: the top edge climbs in an ogee to the badge."""
    t = np.clip((grid.x - 318) / 84, 0, 1)
    rise = 20 * t * t * (3 - 2 * t)
    return (grid.x > 300) & (grid.x < FRAME[2] - LIP) & (grid.y > FRAME[1] + LIP - rise) & (grid.y < 80)


def ogee(cx, half, height):
    def shape(grid):
        t = np.clip(1 - np.abs(grid.x - cx) / half, 0, 1)
        return (grid.y > FRAME[1] + LIP - height * t ** 1.8) & (grid.y < 60) & (t > 0)
    return shape


def top_keep(grid, depth, wdepth):
    return np.maximum((grid.y < 51.3) * smoothstep(318, 326, grid.x) * (1 - smoothstep(388, 393, grid.x)), wdepth > -2)


SPECS = {
    # The corner takes the emblem's silhouette; the ornament's two leaf sprigs move out to its flanks.
    'corner': dict(box=(360, 0, 460, 100), fillet=7, keep=corner_keep,
                   lone=dict(width=35, centre=(424, 37)), solo=dict(width=37, centre=(424, 37)),
                   over=[(LEFT, 401, 47.2, (100, 32)), (DOWN, 418.6, 63.5, (128, 66))]),
    # The right edge swells between the two corner ornaments, level with the meters.
    'side': dict(box=(400, 45, 480, 135), fillet=8, keep=side_keep,
                 lone=dict(width=42, centre=(438, 91)), solo=dict(width=42, centre=(437, 90))),
    'shoulder': dict(box=(300, 0, 460, 100), fillet=9, extra=shoulder,
                     keep=lambda g, d, w: np.maximum(np.maximum((g.y < 57) * smoothstep(306, 314, g.x),
                                                     (g.x > 412.6) * (1 - smoothstep(88, 96, g.y))), w > -2.5),
                     lone=dict(width=33, centre=(420, 36)), solo=dict(width=34, centre=(420, 36))),
    'crest': dict(box=(310, 0, 410, 70), fillet=8, extra=ogee(356, 36, 14), keep=top_keep,
                  lone=dict(width=30, centre=(356, 30)), solo=dict(width=31, centre=(356, 29))),
    'pendant': dict(box=(380, 100, 470, 190), fillet=7,
                    keep=lambda g, d, w: np.maximum((g.y > 128) * smoothstep(392, 398, g.x), w > -2.5),
                    lone=dict(width=33, centre=(424, 143)), solo=dict(width=34, centre=(424, 141))),
}


def make(name, mode):
    spec = SPECS[name]
    piece = shrink(build(mode, spec), SS)
    return piece, composite(mode, piece, spec['box'])


def roughs(folder):
    folder = Path(folder)
    names = sys.argv[3:] or list(SPECS)
    for name in names:
        sheet = Image.new('RGB', (1580, 1040))
        for i, mode in enumerate(('lone', 'solo')):
            piece, screen = make(name, mode)
            box = SPECS[name]['box']
            sheet.paste(screen.crop((0, 0, 520, 200)), (0, 520 * i))
            zoom = screen.crop((int(box[0]) - 20, int(box[1]), int(box[0]) + 110, int(box[1]) + 100))
            sheet.paste(zoom.resize((520, 400), Image.LANCZOS), (530, 520 * i))
            full = Image.new('RGBA', (int((box[2] - box[0]) * 4), int((box[3] - box[1]) * 4)), (96, 120, 80, 255))
            full.alpha_composite(to_image(piece))
            sheet.paste(full.convert('RGB').resize((int(full.width * 1.25), int(full.height * 1.25)))
                        if full.width <= 400 else full.convert('RGB'), (1060, 520 * i))
        sheet.save(folder / f'rough_{name}.png')


def finals():
    for number, name in ((1, 'corner'), (2, 'side')):
        for mode in ('lone', 'solo'):
            piece, screen = make(name, mode)
            to_image(piece).save(HERE / f'final{number}_{mode}_piece.png')
            screen.save(HERE / f'final{number}_{mode}.png')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'roughs':
        roughs(sys.argv[2])
    else:
        finals()
