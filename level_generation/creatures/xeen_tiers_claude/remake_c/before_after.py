#!/usr/bin/env python3
"""Before/after sheets for remake_c (agent xr-rebind-c; copied from remake_b): per monster id, the original Xeen sprite (or the NPC
portrait for a character without one), the bestiary capture before the change and after it.

python3 before_after.py <before dir> <out dir> [<before label> [<sheet,sheet>]]
Before: the saved copies of output/xeen_site_monsters/<id>.png; after: output/xeen_site_monsters/<id>.png."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[4]
SPRITES = REPO / 'reference/mm4_5_world_of_xeen/unpacked/sprites'
ICONS = REPO / 'assets_dev/worlds/xeen/icons_x2'
AFTER = REPO / 'output/xeen_site_monsters'
# id: (name, [references: 'dark/063' sprite image or 'npc14954' portrait], note)
ROWS = {
    'bat_queen': [(11310, 'Bat Queen (Night Bat A)', ['xeen/016'], 'R11: image 16, harpy body xhrp_bq')],
    'skeleton_mad_dwarves': [(11240, 'Skeleton (A)', ['xeen/008'], 'T4: helm, shield, cape'),
                             (11050, 'Mad Dwarf (A)', ['xeen/007'], 'green cloak'),
                             (11051, 'Clan Sergeant (B)', ['xeen/007'], 'cloak (design)'),
                             (11052, 'Clan Guard (C)', ['xeen/007'], 'darker green cloak, gold hem'),
                             (11053, 'Clan King', ['xeen/075'], 'row image 75, as C'),
                             (11054, "Bosco's Guard (D)", ['xeen/007'], 'deep red cloak (design)')],
    'harpies': [(11520, 'Harpy (A)', ['xeen/020'], 'T3: image 20'), (11521, 'Harpy Hag (B)', ['xeen/020'], 'design'),
                (11522, 'Harpy Queen (C)', ['xeen/020'], 'row image 20; design')],
    'barbarians': [(11100, 'Barbarian (A)', ['xeen/045'], 'T3: image 45'),
                   (11101, 'Sardaj Warrior (B)', ['dark/006'], 'Darkside barbarian, image 6'),
                   (11102, 'Barbarian Chief (C)', ['xeen/045'], 'design')],
    'snake_men': [(11500, 'Snake Man (A)', ['xeen/030'], 'T3: image 30'), (11501, 'Snake Warrior (B)', ['xeen/030'], 'design'),
                  (11502, 'Snake Lord (C)', ['xeen/030'], 'design')],
}
C, H, LBL = 230, 300, 18


def reference(code):
    if code.startswith('npc'):
        p = ICONS / f'{code}.png'
    else:
        p = SPRITES / f'{code}.mon/frame_0000.png'
    if not p.exists():
        return None
    im = Image.open(p).convert('RGBA')
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def capture(path):
    if not path.exists():
        return None
    im = Image.open(path).convert('RGB')
    w, h = im.size
    return im.crop((int(w * .28), int(h * .06), int(w * .72), h))


def fit(im, w, h):
    s = min(w / im.width, h / im.height, 3)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                     Image.NEAREST if im.mode == 'RGBA' else Image.LANCZOS)


def main():
    before, out = Path(sys.argv[1]), Path(sys.argv[2])
    before_label = sys.argv[3] if len(sys.argv) > 3 else 'before'
    only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
    out.mkdir(parents=True, exist_ok=True)
    for sheet, rows in ROWS.items():
        if only and sheet not in only:
            continue
        img = Image.new('RGB', (4 * C, len(rows) * (H + 2 * LBL)), (34, 34, 34))
        d = ImageDraw.Draw(img)
        for r, (mid, name, refs, note) in enumerate(rows):
            y = r * (H + 2 * LBL)
            d.text((4, y + 2), f'{mid} {name}: original | {before_label} | after', fill=(255, 255, 0))
            x = 0
            refims = [i for i in (reference(c) for c in refs) if i is not None]
            if refims:
                cw = (2 * C if len(refims) > 1 else C) // len(refims)
                for i in refims:
                    f = fit(i, cw - 6, H)
                    img.paste(f, (x + (cw - f.width) // 2, y + LBL + H - f.height), f if f.mode == 'RGBA' else None)
                    x += cw
            else:
                x = C
            d.text((4, y + LBL + H + 1), note, fill=(150, 220, 255))
            x = max(x, C) if len(refims) <= 1 else 2 * C
            for label, path in ((before_label, before / f'{mid}.png'), ('after', AFTER / f'{mid}.png')):
                cap = capture(path)
                if cap is not None:
                    f = fit(cap, C - 4, H)
                    img.paste(f, (x + (C - f.width) // 2, y + LBL))
                else:
                    d.text((x + 8, y + LBL + H // 2), f'no {label} capture', fill=(255, 120, 120))
                d.text((x + 4, y + LBL + H + 1), label, fill=(200, 255, 200))
                x += C
        p = out / f'before_after_{sheet}.jpg'
        img.save(p, quality=88)
        print('WROTE', p)


if __name__ == '__main__':
    main()
