"""The two finalists: python3 final.py [folder for contact sheets]

final1 (cell)     the plate is one heraldic cell longer: an enamel field behind the frame's own corners
final2 (roundel)  the frame's right side swells round an enamel roundel; the plate keeps its size"""
import sys

from kit import *

LEFT, TOP, RIGHT, BOTTOM = PLATE
MIDDLE = (TOP + BOTTOM) / 2
EXTRA = 41.0  # how much longer the plate of final1 is, in screen pixels (22 layout units)
HEIGHT = {'lone': 39.0, 'solo': 45.0}


def piece(name):
    return Image.open(FRAME / f'obsidian_frame_{name}.png').convert('RGBA')


def panel(canvas, mask):
    canvas.over(np.array([20, 28, 20]) * (1 + 0.1 * noise(canvas.a.shape, 4 * S, 5))[..., None], mask)


def cut(canvas, mask):
    canvas.rgb *= mask[..., None]
    canvas.a *= mask


def merge(canvas, layer, mask):
    canvas.over(layer.rgb / np.maximum(layer.a, 1e-6)[..., None], layer.a * mask)


def cell(mode):
    c = Canvas((390, 36, 478, 144))
    right = RIGHT + EXTRA
    panel(c, (c.x < right - 5) & (c.y > TOP + 5) & (c.y < BOTTOM - 5))
    x0, x1, y0, y1 = RIGHT - 7.4, right - 8.0, TOP + 7.6, BOTTOM - 7.6
    d = np.maximum(np.maximum(x0 - c.x, c.x - x1), np.maximum(y0 - c.y, c.y - y1))
    enamel(c, mode, d, y0, y1)
    # The border as renderPanel lays it for the longer box: the same tiles, so the old part does not change.
    x = LEFT + CORNER
    while x < right - CORNER:
        width = min(TILE, right - CORNER - x)
        for name, y in (('top', TOP), ('bottom', BOTTOM - CORNER)):
            strip = piece(name)
            if x + width > c.box[0]:
                c.image(strip.crop((0, 0, round(strip.width * width / TILE), strip.height)), x, y, width, CORNER)
        x += TILE
    side = piece('right')
    y = TOP + CORNER
    while y < BOTTOM - CORNER:
        height = min(TILE, BOTTOM - CORNER - y)
        c.image(side.crop((0, 0, side.width, round(side.height * height / TILE))), right - CORNER, y, CORNER, height)
        y += TILE
    # The bar between the meters and the cell: the gold line of the frame's side, where that line was.
    bar = Canvas(c.box)
    y = TOP
    while y < BOTTOM:
        bar.image(side, RIGHT - CORNER, y, CORNER, TILE)
        y += TILE
    merge(c, bar, (c.x > RIGHT - 9.9) & (c.x < RIGHT - 6.6) & (c.y > TOP + 7.2) & (c.y < BOTTOM - 7.2))
    place_motif(c, mode, ((x0 + x1) / 2, MIDDLE), HEIGHT[mode], lift=1.35)
    c.image(piece('tr'), right - CORNER, TOP, CORNER, CORNER)
    c.image(piece('br'), right - CORNER, BOTTOM - CORNER, CORNER, CORNER)
    # The name's row and the meters stay the game's own; the old corner pieces go.
    cut(c, (c.x > 412) | (c.y < 57) | (c.y > 135) | (c.x > 410) & (c.y < 62) | (c.y > 126) & (c.y < 129)
        | (c.x > 409) & (c.y > 125) & (c.y < 129))
    return c


def roundel(mode, shield=False):
    c = Canvas((406, 36, 478, 144))
    cx, cy, r, fillet = 437.5, MIDDLE, 30.0, 10.0
    shape = np.hypot(c.x - cx, c.y - cy) - r
    if shield:
        cy += 2
        art = Image.open(UI / 'assets/emblem_lone.png').convert('RGBA')
        layer = Canvas(c.box)
        layer.image(art, cx - 32, cy - 33, 64, 68)
        shape = distance(layer.a > 0.5)
    rect = c.x - RIGHT
    blend = np.clip(0.5 + 0.5 * (shape - rect) / fillet, 0, 1)
    d = shape * (1 - blend) + rect * blend - fillet * blend * (1 - blend)
    span = (c.x > 412) & (c.y > TOP + 15) & (c.y < BOTTOM - 15)
    panel(c, (d < -6) & span)
    border = Canvas(c.box)
    around = np.arctan2(c.y - cy, c.x - cx) * r
    bent_frame(border, -d, np.where(shape < rect, around, c.y - cy) + 90)
    merge(c, border, span)
    # Inside the gold line the roundel is closed all round: the line runs on between the enamel and the panel.
    ring = Canvas(c.box)
    bent_frame(ring, -shape, around + 90, low=5.2)
    merge(c, ring, span & (shape < -5.2) & (c.x < cx))
    enamel(c, mode, shape + 8.0, cy - 22, cy + 22)
    place_motif(c, mode, (cx + (0 if mode == 'lone' else -0.5), cy - (2 if shield else 0)),
                {'lone': 36.0, 'solo': 40.0}[mode] - 2 * shield, lift=1.35)
    # The corner scrolls lie over the joint, without the straight border below their last leaf.
    leaf = 136
    tall = CORNER * leaf / 164
    c.image(piece('tr').crop((0, 0, 164, leaf)), RIGHT - CORNER, TOP, CORNER, tall)
    c.image(piece('br').crop((0, 164 - leaf, 164, 164)), RIGHT - CORNER, BOTTOM - tall, CORNER, tall)
    cut(c, c.x > 412)
    return c


if __name__ == '__main__':
    sheet = []
    for number, idea, name in ((1, cell, 'cell'), (2, roundel, 'roundel')):
        for mode in MODES:
            canvas = idea(mode)
            canvas.picture(OUT).save(HERE / f'final{number}_{mode}_piece.png')
            screen = native(mode)
            paste(screen, canvas)
            screen.save(HERE / f'final{number}_{mode}.png')
            sheet.append(screen)
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        screen = native('lone')
        paste(screen, roundel('lone', True))
        sheet += [screen, native('lone')]
        look(sheet, folder / 'final_1x.png')
        look(sheet[:5], folder / 'final_zoom.png', (380, 34, 484, 146), 5)
        data = Image.open(folder / 'final_zoom.png')
        wide = Image.new('RGB', (520 * 3, 560 * 2))
        for i in range(5):
            wide.paste(data.crop((0, 560 * i, 520, 560 * i + 560)), (i % 3 * 520, i // 3 * 560))
        wide.save(folder / 'final_zoom.png')
