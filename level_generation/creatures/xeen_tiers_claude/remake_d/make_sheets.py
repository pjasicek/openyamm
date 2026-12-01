#!/usr/bin/env python3
"""remake_d's before/after sheets: the original Xeen sprite | before | after (the 2026-12-01 bestiary capture).

    make_sheets.py      (run from the repository root, after the bestiary recapture)

The old bestiary captures of these ids were overwritten by the recapture, so "before" is:
- the ogres and the Gamma Gazer: an offline front render of the old skin (preview_tiers.py: xogr_a/b/c on xeen_ogr,
  bh_c on mm6_bh), written to output/xr-rebind-d/bf_*.png first;
- Tomb Terror and the Ice Trolls: remake_a's own "after" capture (its sheets r3/r5), the size before the rescale.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
SCRATCH = ROOT / 'output/xr-rebind-d'
SPRITES = ROOT / 'reference/mm4_5_world_of_xeen/unpacked/sprites'
NEW = ROOT / 'output/xeen_site_monsters'
A_SHEETS = ROOT / 'level_generation/creatures/xeen_tiers_claude/remake_a/sheets'
CELL = 420
PREVIEW_ROW = 434          # preview_tiers.py: a 14-pixel label over each variant's 420 cell


def fit(img):
    img = img.copy()
    img.thumbnail((CELL, CELL), Image.LANCZOS if img.width > CELL else Image.NEAREST)
    return img


def sprite(world, image):
    frame = Image.open(SPRITES / world / f'{image:03d}.mon/frame_0000.png').convert('RGBA')
    frame = frame.crop(frame.getbbox())
    k = max(1, min(CELL // frame.width, CELL // frame.height))
    frame = frame.resize((frame.width * k, frame.height * k), Image.NEAREST)
    bg = Image.new('RGBA', frame.size, (52, 52, 60, 255))
    bg.alpha_composite(frame)
    return fit(bg.convert('RGB'))


def preview(path, index):
    im = Image.open(path).convert('RGB')
    return fit(im.crop((0, index * PREVIEW_ROW + 14, CELL, index * PREVIEW_ROW + 14 + CELL)))


def a_cell(name, row):
    im = Image.open(A_SHEETS / name).convert('RGB')
    y = 120 + row * 450
    return fit(im.crop((870, y, 1290, y + 276)))


def sheet(out, rows, title):
    sheet = Image.new('RGB', (10 + 3 * (CELL + 10), 30 + len(rows) * (CELL + 30)), (30, 30, 36))
    d = ImageDraw.Draw(sheet)
    for c, head in enumerate(['original Xeen sprite', 'before', 'after (bestiary, 2026-12-01)']):
        d.text((10 + c * (CELL + 10), 8), head, fill=(230, 230, 230))
    for r, (mid, label, world, image, before, note) in enumerate(rows):
        y = 30 + r * (CELL + 30)
        p = NEW / f'{mid}.png'
        cells = [sprite(world, image), before,
                 fit(Image.open(p).convert('RGB')) if p.exists() else Image.new('RGB', (CELL, CELL), (80, 0, 0))]
        for c, img in enumerate(cells):
            sheet.paste(img, (10 + c * (CELL + 10) + (CELL - img.width) // 2, y + 18 + (CELL - img.height) // 2))
        d.text((10, y + 2), f'{mid} {label} ({world} {image}); before: {note}', fill=(255, 220, 120))
    sheet.save(HERE / out, quality=88)
    print('WROTE', HERE / out, title)


def main():
    ogr = SCRATCH / 'bf_ogr.png'
    sheet('before_after_darkside_ogres.jpg', [
        (11066, 'Ogre (pass, E)', 'dark', 42, preview(ogr, 0), 'xogr_a, offline render'),
        (11067, 'Ogre Brute (pass, F)', 'dark', 42, preview(ogr, 1), 'xogr_b, offline render'),
        (11068, 'Ogre Chief (pass, G)', 'dark', 42, preview(ogr, 2), 'xogr_c, offline render'),
        (11065, "Graalg's Brute (D)", 'dark', 42, preview(ogr, 1), 'xogr_b, offline render'),
        (11064, 'Graalg', 'dark', 42, preview(ogr, 2), 'xogr_c, offline render'),
    ], 'ogres')
    sheet('before_after_gamma_tomb_ice.jpg', [
        (11572, 'Gamma Gazer (Eye C)', 'dark', 28, preview(SCRATCH / 'bf_bh.png', 0), 'mm6_bh bh_c, offline render'),
        (11262, 'Tomb Terror (Spirit C)', 'xeen', 51, a_cell('r3_tomb_ghosts.jpg', 1), "remake_a's capture, drawn 222"),
        (11072, 'Ice Troll (Troll C)', 'xeen', 53, a_cell('r5_ice_troll.jpg', 0), "remake_a's capture, drawn 243"),
        (11692, 'Ice Troll (Warren C)', 'xeen', 53, a_cell('r5_ice_troll.jpg', 1), "remake_a's capture, drawn 243"),
    ], 'gazer, tomb terror, ice trolls')


if __name__ == '__main__':
    main()
