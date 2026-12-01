#!/usr/bin/env python3
"""Lettered sign faces: the source's words set in Fondamento on a painted blank (D-56 for P5, D-228 for D7).

Moved from P5's scratch output/studio_cal/p5/tex/letter.py (lane A5, 2026-11-21), same font and method. A board face is
its blank with the cream panel recoloured to the board's ground colour, the blank's own brush grain kept, and the
words in the letter colour taking the same grain, so they read as paint. Fondamento: SIL OFL,
assets_dev/engine/fonts/truetype/fondamento_regular.ttf (licence fondamento_ofl.txt beside it).

  letter_boards.py <map> [<map> ...]   write the map's faces: assets_source/worlds/xeen/textures_x4/<name>.png (x4
                                       master) and assets_dev/worlds/xeen/textures_x2/<name>.png (x2), by temp file +
                                       rename; a file whose pixels already match is left alone
  letter_boards.py --check [<map> ...] exit 1 when a written face is missing or its pixels differ from the table's
                                       (default: every map in TABLES)
  letter_boards.py --sheet <png> [<map> ...]  a contact sheet of the faces at their in-game proportions

Blanks: xp5brd is P5's installed board (its back and the ground of every lettered front); xp5rblank, the Rest Stop
sign's blank, is not a face texture, so it is kept beside the masters in assets_source/worlds/xeen/letter_blanks/.
After writing: register each face in assets_dev/worlds/xeen/source/textures.yml and cook it
(tools/cook_surface_textures.py --world xeen --only 'xeen/<name>').
"""
import argparse
import io
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
FONT = ROOT / 'assets_dev/engine/fonts/truetype/fondamento_regular.ttf'
X4 = ROOT / 'assets_source/worlds/xeen/textures_x4'
X2 = ROOT / 'assets_dev/worlds/xeen/textures_x2'
BLANKS = {'xp5brd': X4 / 'xp5brd.png', 'xp5rblank': ROOT / 'assets_source/worlds/xeen/letter_blanks/xp5rblank.png'}
BOARD_TOL = 40      # how far a texel may stray from the board panel's middle colour and still be panel
REST_TOL = 45

# map -> {texture: (blank, lines, panel ground colour or None (kept), letter colour, panel tolerance)}
TABLES = {
    # P5 (D-56 change 8): the ten billboards of aazex129:1-10 and its Rest Stop sign (aazex129:0, one line), as the
    # source spells them ("Planets Edge")
    'p5': {
        'xp5mm': ('xp5brd', ['Might and', 'Magic'], (150, 36, 32), (244, 226, 180), BOARD_TOL),          # red
        'xp5kb': ('xp5brd', ["King's", 'Bounty'], (196, 150, 40), (60, 34, 20), BOARD_TOL),              # gold
        'xp5emp': ('xp5brd', ['Empire', 'Deluxe'], (40, 70, 140), (240, 228, 196), BOARD_TOL),           # blue
        'xp5sho': ('xp5brd', ['Spaceward', 'Ho!'], (32, 40, 70), (236, 214, 120), BOARD_TOL),            # night blue
        'xp5vg': ('xp5brd', ['Vegas', 'Games'], (40, 110, 60), (244, 230, 190), BOARD_TOL),              # green
        'xp5ite': ('xp5brd', ['Inherit the', 'Earth'], (120, 150, 70), (40, 34, 20), BOARD_TOL),         # leaf green
        'xp5nwc': ('xp5brd', ['New World', 'Computing'], (226, 214, 184), (40, 50, 110), BOARD_TOL),     # cream
        'xp5tt': ('xp5brd', ['Tunnels and', 'Trolls'], (100, 64, 120), (240, 226, 190), BOARD_TOL),      # purple
        'xp5nw': ('xp5brd', ['Nuclear', 'War'], (200, 120, 30), (40, 24, 16), BOARD_TOL),                # orange
        'xp5pe': ('xp5brd', ['Planets', 'Edge'], (60, 120, 150), (244, 236, 210), BOARD_TOL),            # sea blue
        'xp5rest': ('xp5rblank', ['Rest Stop'], None, (238, 230, 200), REST_TOL),
    },
    # D7 (D-228): the Skyroad's boards on P5's blank, the source's words (dark/aaze0092:1, aaze0091:0, aazex101:0,
    # aazex109:1, aaze0090:0, aazex107:0, aaze0089:0, aazex109:0, aazex112:0, aaze0092:0) and the decision's lines
    'd7': {
        'xd7sky': ('xp5brd', ['XEEN', 'Skyroad'], (32, 40, 70), (236, 214, 120), BOARD_TOL),
        'xd7joe': ('xp5brd', ['Eat at', "Joe's"], (150, 36, 32), (244, 226, 180), BOARD_TOL),
        'xd7spd2': ('xp5brd', ['Speeding??'], (220, 180, 40), (40, 24, 16), BOARD_TOL),
        'xd7spd3': ('xp5brd', ['Speeding???'], (220, 180, 40), (40, 24, 16), BOARD_TOL),
        'xd7dngr': ('xp5brd', ['DANGER!', 'Mega Dragon'], (120, 20, 20), (250, 220, 120), BOARD_TOL),
        'xd7lake': ('xp5brd', ['Sky Lake'], (60, 120, 150), (244, 236, 210), BOARD_TOL),
        'xd7zfir': ('xp5brd', ['Fire', 'Zone'], (190, 70, 30), (244, 226, 180), BOARD_TOL),
        'xd7zair': ('xp5brd', ['Air', 'Zone'], (100, 64, 120), (240, 226, 190), BOARD_TOL),
        'xd7zear': ('xp5brd', ['Earth', 'Zone'], (40, 110, 60), (244, 230, 190), BOARD_TOL),
        'xd7zwat': ('xp5brd', ['Water', 'Zone'], (40, 70, 140), (240, 228, 196), BOARD_TOL),
    },
}


def panel_mask(rgb, flat_tol):
    """The blank's painted panel: the box round the 4-connected region of panel-coloured texels at the middle."""
    h, w, _ = rgb.shape
    centre = np.median(rgb[h // 2 - h // 8:h // 2 + h // 8, w // 2 - w // 8:w // 2 + w // 8].reshape(-1, 3), axis=0)
    near = np.abs(rgb - centre).max(axis=2) < flat_tol
    labels, _ = ndimage.label(near)
    ys, xs = np.nonzero(labels == labels[h // 2, w // 2])
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    # the whole box, holes (brush strokes darker than the tolerance) included
    filled = np.zeros_like(near)
    filled[box[1]:box[3], box[0]:box[2]] = True
    return filled, box, centre


def luma(rgb):
    return rgb @ np.array([0.2126, 0.7152, 0.0722])


def set_text(size_wh, box, lines, fill_ratio=0.84, height_ratio=0.74):
    """An alpha mask with the lines centred in the box, as large as fits."""
    x0, y0, x1, y1 = box
    bw, bh = (x1 - x0) * fill_ratio, (y1 - y0) * height_ratio
    size = int(bh)
    while size > 8:
        font = ImageFont.truetype(str(FONT), size)
        widths = [font.getbbox(line)[2] - font.getbbox(line)[0] for line in lines]
        line_h = font.getmetrics()[0] + font.getmetrics()[1] * 0.35
        total = line_h * len(lines)
        if max(widths) <= bw and total <= bh:
            break
        size -= 2
    mask = Image.new('L', size_wh, 0)
    draw = ImageDraw.Draw(mask)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    top = cy - total / 2
    for i, line in enumerate(lines):
        bbox = font.getbbox(line)
        draw.text((cx - (bbox[2] - bbox[0]) / 2 - bbox[0], top + i * line_h), line, font=font, fill=255)
    return mask, size


def letter(blank, lines, ground, ink, tol):
    """The x4 face and what was measured (the panel's box, the font size)."""
    image = Image.open(BLANKS[blank]).convert('RGB')
    rgb = np.asarray(image, float)
    filled, box, centre = panel_mask(rgb, tol)
    grain = luma(rgb) / max(luma(centre[None, :])[0], 1.0)          # the blank panel's brush grain, about 1
    grain = np.clip(grain, 0.75, 1.2)[..., None]
    out = rgb.copy()
    if ground is not None:
        soft = np.asarray(Image.fromarray((filled * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),
                          float)[..., None] / 255.0
        out = out * (1 - soft) + np.asarray(ground, float)[None, None, :] * grain * soft
    mask, size = set_text(image.size, box, lines)
    alpha = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), float)[..., None] / 255.0
    alpha = alpha * np.clip(0.85 + (grain - 1.0) * 1.5, 0.6, 1.0)     # worn paint: thinner where the grain is dark
    out = out * (1 - alpha) + np.asarray(ink, float)[None, None, :] * grain * alpha
    face = Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8))
    return face, {'box': [int(v) for v in box], 'font_px': size}


def make(name, row):
    x4, info = letter(*row)
    x2 = x4.resize((x4.width // 2, x4.height // 2), Image.LANCZOS)
    return x4, x2, info


def same_pixels(path, image):
    if not path.exists():
        return False
    have = Image.open(path).convert('RGB')
    return have.size == image.size and np.asarray(have).tobytes() == np.asarray(image).tobytes()


def write(path, image):
    buf = io.BytesIO()
    image.save(buf, format='PNG', optimize=True)
    tmp = path.with_suffix('.png.tmp')
    tmp.write_bytes(buf.getvalue())
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def sheet(faces, out):
    cols, cell_w = 3, 512
    rows = (len(faces) + cols - 1) // cols
    cell_h = max(int(cell_w * f.height / f.width) for _, f in faces)
    canvas = Image.new('RGB', (cols * (cell_w + 16) + 16, rows * (cell_h + 40) + 16), (90, 110, 140))
    draw = ImageDraw.Draw(canvas)
    for i, (name, face) in enumerate(faces):
        x, y = 16 + (i % cols) * (cell_w + 16), 16 + (i // cols) * (cell_h + 40)
        canvas.paste(face.resize((cell_w, int(cell_w * face.height / face.width)), Image.LANCZOS), (x, y))
        draw.text((x, y + cell_h + 4), name, fill=(255, 255, 255))
    canvas.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('maps', nargs='*', help='map keys of TABLES (p5, d7)')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--sheet')
    args = ap.parse_args()
    maps = args.maps or (sorted(TABLES) if args.check or args.sheet else [])
    if not maps:
        ap.error('name the map(s) to write')
    unknown = [m for m in maps if m not in TABLES]
    if unknown:
        ap.error(f'no table for {unknown} (tables: {sorted(TABLES)})')
    bad = 0
    faces = []
    for m in maps:
        for name, row in TABLES[m].items():
            x4, x2, info = make(name, row)
            faces.append((name, x4))
            for folder, image in ((X4, x4), (X2, x2)):
                path = folder / f'{name}.png'
                if args.check:
                    if not same_pixels(path, image):
                        print(f'differs: {path.relative_to(ROOT)}')
                        bad += 1
                elif not args.sheet:
                    if same_pixels(path, image):
                        print(f'same: {path.relative_to(ROOT)}')
                    else:
                        write(path, image)
                        print(f'wrote {path.relative_to(ROOT)} {image.width}x{image.height} {info}')
    if args.sheet:
        sheet(faces, args.sheet)
        print('sheet', args.sheet)
    if args.check:
        print(f'{len(faces)} faces, {bad} files differ')
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
