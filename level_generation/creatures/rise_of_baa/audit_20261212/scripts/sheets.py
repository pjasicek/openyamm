#!/usr/bin/env python3
"""Close-up audit sheets of one family from its raw shots: per tier one sheet per topic (head, hands, grip, feet,
body, attack_strip, motion_misc), at most 2400 px wide, a label per panel (family, tier, clip, time, view).

    sheets.py <family>    -> audit_20261212/<family>/<tier>_<topic>.jpg and <family>/sheets.json
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
TOPICS = [('head', 2, 800), ('hands', 4, 600), ('grip', 4, 600), ('feet', 4, 600), ('body', 4, 600),
          ('attack_strip', 4, 600), ('motion_misc', 4, 600)]
LABEL_H = 40
TITLE_H = 34


def font(size):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONTS = {}


def fit(d, text, width):
    """Largest label font (15 down to 10 px) that fits the panel width."""
    for px in (15, 14, 13, 12, 11, 10):
        f = FONTS.setdefault(px, font(px))
        if d.textlength(text, font=f) <= width:
            return f
    return FONTS[10]


def main():
    fam = sys.argv[1]
    plan = json.loads((AUDIT / fam / 'plan.json').read_text())
    f_lab, f_title = font(15), font(20)
    index = {}
    for tier in plan['tiers']:
        raw = AUDIT / fam / tier['id'] / 'raw'
        tl = tier['id']
        for topic, cols, size in TOPICS:
            shots = [s for s in tier['shots'] if s['topic'] == topic and (raw / f"{s['name']}.jpg").exists()]
            missing = [s['name'] for s in tier['shots'] if s['topic'] == topic and not (raw / f"{s['name']}.jpg").exists()]
            if not shots:
                continue
            rows = (len(shots) + cols - 1) // cols
            W = cols * size
            H = TITLE_H + rows * (size + LABEL_H)
            sheet = Image.new('RGB', (W, H), (24, 26, 30))
            d = ImageDraw.Draw(sheet)
            title = f'{fam} · {tl} · {topic}'
            if topic == 'attack_strip':
                title += f" · {tier['clips']['attack']} 8 even times; impact {tier['clips']['impact']} s " \
                         f"({tier['clips']['impact_note']})"
            if topic == 'grip':
                title += ' · sideA/sideB across the fist, distal from the knuckles, axial along the handle'
            if missing:
                title += f' · MISSING {len(missing)}'
            d.text((8, 6), title, fill=(255, 220, 120), font=f_title)
            for i, s in enumerate(shots):
                r, c = divmod(i, cols)
                x, y = c * size, TITLE_H + r * (size + LABEL_H)
                im = Image.open(raw / f"{s['name']}.jpg").convert('RGB')
                if im.size != (size, size):
                    im = im.resize((size, size), Image.Resampling.LANCZOS)
                sheet.paste(im, (x, y + LABEL_H))
                main, _, note = s['label'].partition(' (')
                note = f"  ({note}" if note else ''
                d.text((x + 6, y + 3), f"{fam} · {tl}{note}", fill=(200, 205, 215), font=fit(d, f"{fam} · {tl}{note}", size - 12))
                d.text((x + 6, y + 21), main, fill=(255, 255, 255), font=fit(d, main, size - 12))
                d.rectangle([x, y + LABEL_H, x + size - 1, y + LABEL_H + size - 1], outline=(70, 74, 80))
            out = AUDIT / fam / f'{tl}_{topic}.jpg'
            sheet.save(out, quality=90)
            index.setdefault(tl, {})[topic] = {'path': str(out.relative_to(AUDIT)), 'panels': len(shots),
                                               'missing': missing, 'size': [W, H]}
        index.setdefault(tl, {})['_notes'] = tier['notes']
        index[tl]['_clips'] = tier['clips']
    (AUDIT / fam / 'sheets.json').write_text(json.dumps(index, indent=1) + '\n')
    print('SHEETS', fam, sum(len([k for k in v if not k.startswith('_')]) for v in index.values()))


if __name__ == '__main__':
    main()
