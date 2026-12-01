#!/usr/bin/env python3
"""Before/after sheets for remake_b (agent xr-rebind-b): per monster id, the original Xeen sprite (or the NPC
portrait for a character without one), the bestiary capture before the change and after it.

python3 before_after.py <before dir> <out dir>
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
    'coven': [(11170, 'Witch (Coven A)', ['dark/063'], 'image 63'), (11171, 'Coven Witch (B)', ['dark/063'], 'design'),
              (11172, 'Coven Mother (C)', ['dark/063'], 'design, darker')],
    'sewer_stalkers': [(11401, 'Sewer Stalker (B)', ['dark/004'], 'image 4'),
                       (11402, 'Stalker Matriarch (C)', ['dark/004'], 'design')],
    'golems': [(11591, 'Water Golem (B)', ['xeen/028'], 'image 28'), (11592, 'Cloud Golem (C)', ['xeen/060'], 'image 60'),
               (11594, 'Sky Golem (E)', ['dark/024'], 'design (image 24 is the Onyx face)')],
    'screamer': [(11632, 'Screamer (Demon C)', ['dark/067'], 'image 67')],
    'characters': [(11900, 'Crodo', [], 'no portrait: "thin and grey"'), (11901, 'Ellinger', ['npc14954'], 'portrait'),
                   (11283, 'Sandro', ['dark/034'], 'row image 34'), (11926, 'Sandro risen', ['dark/034'], 'as Sandro'),
                   (11633, 'Barkman', ['dark/019'], 'row image 19'), (11103, 'Yog', ['npc14953', 'dark/006'], 'portrait')],
    'vampires_hydra': [(11290, 'Gnome Vampire (A)', ['xeen/048'], 'image 48, 0.75'),
                       (11293, 'Count Draco', ['xeen/048'], 'row image 48'),
                       (11294, 'Count Blackfang', ['dark/058'], 'row image 58'),
                       (11662, 'Great Hydra (C)', ['xeen/071'], 'image 71')],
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
    out.mkdir(parents=True, exist_ok=True)
    for sheet, rows in ROWS.items():
        img = Image.new('RGB', (4 * C, len(rows) * (H + 2 * LBL)), (34, 34, 34))
        d = ImageDraw.Draw(img)
        for r, (mid, name, refs, note) in enumerate(rows):
            y = r * (H + 2 * LBL)
            d.text((4, y + 2), f'{mid} {name}: original | before | after', fill=(255, 255, 0))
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
            for label, path in (('before', before / f'{mid}.png'), ('after', AFTER / f'{mid}.png')):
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
