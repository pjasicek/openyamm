"""The voted mode crest for the solo HUD: c1's corner contour with c5's enamel and cast glyphs in its windows.

The user disliked how c1's border bent from the badge back into the frame's right side (2026-12-24): the badge now stands
flush with that side, which runs up past it as one straight line.

    python3 art/explore/winner/winner.py

Writes crest_lone_hero.png and crest_solo_run.png (4x pieces, the same box), winner_lone.png and winner_solo.png
(1600x900) and check.png, and prints the HUD quad, the window and the clearances. Coordinates: 1600x900 pixels."""
import sys

sys.dont_write_bytecode = True  # c1 and c5 stay as they are
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'c1'), str(HERE.parent / 'c5')]

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import contour
import kit

ROOT = HERE.parents[2]
MODES = ('lone', 'solo')
NAMES = {'lone': 'crest_lone_hero', 'solo': 'crest_solo_run'}
BOX = (360, 0, 460, 100)
RIGHT = contour.FRAME[2] - contour.LIP


def corner_keep(grid, depth, wdepth):
    """Redraws only the corner and fades into the native border on both sides."""
    along_top = contour.smoothstep(362, 370, grid.x) * (grid.y < 57)
    along_side = (1 - contour.smoothstep(88, 96, grid.y)) * (grid.x > np.where(grid.y < 74, 410.4, 412.6))
    return np.maximum(np.maximum(along_top, along_side), wdepth > -2.5)


def flush(width, y):
    """A badge whose border shares the frame's straight right side: below its middle its flanks go straight down."""
    half = width / 2
    x = RIGHT - contour.STONE - half

    def flanks(grid):
        return (np.abs(grid.x - x) < half + contour.STONE) & (grid.y > y) & (grid.y < 90) & (grid.x < RIGHT)

    return dict(width=width, centre=(x, y), extra=flanks, over=[(contour.LEFT, x - half - 5.5, 47.2, (100, 32))])


SPEC = dict(box=BOX, fillet=7, keep=corner_keep, lone=flush(33, 33), solo=flush(34, 33))
ORIGIN = (7.47, 6.4)  # SoloUnitFrame's offsets in gameplay.yml
# The glyph's centre as an offset from the window's, and its height.
GLYPH = {'lone': (-0.75, -2.0, 25.5), 'solo': (0.5, -0.25, 25.5)}
air = {}


def field(layer, emblem, grid, depth, centre, scale, window, punch=1.0):
    """Takes the place of c1's painted emblem: flat enamel up to the gold line and a cast glyph on it."""
    mode = emblem.mode
    d = window - depth  # negative inside
    dx, dy, height = GLYPH[mode]
    enamel = kit.Canvas(BOX)
    kit.enamel(enamel, d, mode, centre, 20)
    enamel.a = np.clip(0.5 - d * kit.N / 2, 0, 1)
    rgb = enamel.rgb
    # Without a pixel's worth of fill beyond the edge the soft rim would show black.
    rgb = np.where((d < 0)[..., None], rgb, np.array(kit.MODES[mode]['deep'], float) * 0.6)
    contour.paint(layer, rgb, enamel.a)
    glyph = kit.Canvas(BOX)
    kit.glyph(glyph, mode, (centre[0] + dx, centre[1] + dy), height)
    contour.paint(layer, glyph.rgb / np.maximum(glyph.a, 1e-6)[..., None], glyph.a * (d < 0))
    body = kit.Canvas(BOX)
    kit.cast = lambda c, shape, *args, **more: body.put(0, shape < 0)
    kit.glyph(body, mode, (centre[0] + dx, centre[1] + dy), height)
    kit.cast = CAST
    air[mode] = float(-d[body.a > 0.5].max())


CAST = kit.cast
contour.field = field


def native(mode):
    return kit.native(mode).convert('RGBA')


def at(mode, piece, lines):
    """The capture at a window height with the piece shrunk straight from 4x, as the game's mip levels do."""
    k = lines / 900
    screen = native(mode).resize((round(1600 * k), lines), Image.LANCZOS)
    size = (round((BOX[2] - BOX[0]) * k), round((BOX[3] - BOX[1]) * k))
    small = piece.convert('RGBa').resize(size, Image.BOX).convert('RGBA')
    screen.alpha_composite(small, (round(BOX[0] * k), round(BOX[1] * k)))
    return screen.convert('RGB')


def long_class(piece, text='Master Necromancer'):
    """The name row as the game lays it with a long class name; returns the picture and the text's pixels."""
    screen = native('lone')
    grid = contour.Grid((340, 54, 410, 74), 1)
    ground = Image.fromarray(contour.surface(grid).round().astype('uint8')).convert('RGBA')
    screen.paste(ground, (340, 54))
    screen.alpha_composite(contour_small(piece), BOX[:2])
    ink = Image.new('L', screen.size)
    font = ImageFont.truetype(str(ROOT / 'assets/fonts/openyamm_lucida_faithful.ttf'), 15)
    draw, mark = ImageDraw.Draw(screen), ImageDraw.Draw(ink)
    left, top, right, _ = font.getbbox(text)
    x, y = 409 - right, 58 - top
    draw.text((x, y), text, font=font, fill=(172, 168, 152), stroke_width=1, stroke_fill=(8, 8, 6))
    mark.text((x, y), text, font=font, fill=255, stroke_width=1)
    return screen.convert('RGB'), np.asarray(ink) > 64


def contour_small(piece):
    k = contour.OUT
    return piece.convert('RGBa').resize((piece.width // k, piece.height // k), Image.BOX).convert('RGBA')


def sheet(pieces, named):
    old = {'c1-1': 'c1/final1', 'c5-1': 'c5/final1'}
    font = ImageFont.truetype(str(ROOT / 'assets/fonts/openyamm_lucida_faithful.ttf'), 18)
    rows = []
    for label in ('c1-1', 'c5-1', 'winner'):
        cells = []
        for mode in MODES:
            if label == 'winner':
                views = [at(mode, pieces[mode], lines) for lines in (900, 720, 450)]
            else:
                full = Image.open(HERE.parent / f'{old[label]}_{mode}.png').convert('RGB')
                views = [full] + [full.resize((lines * 16 // 9, lines), Image.LANCZOS) for lines in (720, 450)]
            cells += [views[0].crop((280, 0, 480, 150)), views[0].crop((385, 5, 460, 75)).resize((450, 420), 3),
                      views[1].crop((224, 0, 384, 120)), views[2].crop((140, 0, 240, 75)),
                      views[1].crop((308, 4, 368, 60)).resize((240, 224), 0)]
        rows.append((label, cells))
    out = Image.new('RGB', (1450, 3 * 450 + 260), (24, 24, 24))
    draw = ImageDraw.Draw(out)
    for r, (label, cells) in enumerate(rows):
        y = 450 * r + 24
        draw.text((8, y - 22), f'{label}: 1x, 720p, 450p, enlarged 1x (right), enlarged 720p pixels', font=font,
                  fill='white')
        for m in range(2):
            x = 8 + 725 * m
            one, big, mid, low, pixels = cells[5 * m:5 * m + 5]
            out.paste(one, (x, y))
            out.paste(mid, (x, y + 156))
            out.paste(low, (x + 165, y + 156))
            out.paste(pixels.resize((150, 140), 0), (x, y + 280))
            out.paste(big, (x + 270, y))
    y = 3 * 450 + 24
    draw.text((8, y - 22), 'a long class name, 1x and enlarged', font=font, fill='white')
    out.paste(named.crop((140, 0, 480, 150)), (8, y))
    out.paste(named.crop((250, 30, 470, 80)).resize((1012, 230), 3), (400, y))
    out.save(HERE / 'check.png')


def main():
    pieces = {}
    for mode in MODES:
        pieces[mode] = contour.to_image(contour.shrink(contour.build(mode, SPEC), contour.SS))
        pieces[mode].save(HERE / f'{NAMES[mode]}.png')
        screen = native(mode)
        screen.alpha_composite(contour_small(pieces[mode]), BOX[:2])
        screen.convert('RGB').save(HERE / f'winner_{mode}.png')
        named, ink = long_class(pieces[mode])
        cover = np.zeros(ink.shape, bool)
        cover[BOX[1]:BOX[3], BOX[0]:BOX[2]] = np.asarray(contour_small(pieces[mode]))[..., 3] > 8
        # Metal and stone only: the piece's plain panel ground may run up to the text.
        shown = np.asarray(contour_small(pieces[mode])).astype(int)
        metal = np.zeros(ink.shape, bool)
        metal[BOX[1]:BOX[3], BOX[0]:BOX[2]] = (shown[..., 3] > 8) & (shown[..., :3].max(-1) > 48)
        gap = contour.ndimage.distance_transform_edt(~metal)[ink].min()
        centre, width = SPEC[mode]['centre'], SPEC[mode]['width']
        units = [round(centre[i] / 1.875 - ORIGIN[i], 2) for i in (0, 1)]
        print(f'{mode}: glyph to gold {air[mode]:.2f} px; long class overlaps {int((ink & cover).sum())} px of the '
              f'piece, nearest metal {gap:.1f} px; window centre {units}, half width {width / 2 / 1.875:.2f} units')
        if mode == 'lone':
            picture = named
    quad = [(BOX[0] / 1.875 - ORIGIN[0]), (BOX[1] / 1.875 - ORIGIN[1]), (BOX[2] - BOX[0]) / 1.875,
            (BOX[3] - BOX[1]) / 1.875]
    print('quad in HUD units:', [round(v, 3) for v in quad])
    sheet(pieces, picture)


if __name__ == '__main__':
    main()
