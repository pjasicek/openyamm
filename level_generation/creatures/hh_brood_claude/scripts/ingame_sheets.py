"""In-game sheets from scripts/capture_brood.py shots: review/ingame/<setting>_sheet<suffix>.jpg (spawn, warrior,
stalker / keeper, mother, egg cluster; 640x360 tiles) and, with --before DIR (an older copy of review/ingame), a
before/after sheet of the changed tiers (stalker, keeper, mother, egg cluster): per setting the old row above the new.
Usage: ingame_sheets.py [--suffix _v2] [--before DIR --compare OUT.jpg]"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]
ING = P / 'review' / 'ingame'
NAMES = ['01-spawn', '02-warrior', '03-stalker', '04-keeper', '05-mother', '06-egg_cluster']
TW, TH = 640, 360


def tile(path):
    return Image.open(path).convert('RGB').resize((TW, TH), Image.LANCZOS)


ap = argparse.ArgumentParser()
ap.add_argument('--suffix', default='')
ap.add_argument('--before'); ap.add_argument('--compare')
a = ap.parse_args()
for setting in ('outside', 'inside'):
    sheet = Image.new('RGB', (3 * TW, 2 * TH))
    for i, name in enumerate(NAMES):
        sheet.paste(tile(ING / setting / f'{name}.png'), ((i % 3) * TW, (i // 3) * TH))
    sheet.save(ING / f'{setting}_sheet{a.suffix}.jpg', quality=90)
if a.before:
    changed = NAMES[2:]
    sheet = Image.new('RGB', (4 * TW, 4 * TH)); d = ImageDraw.Draw(sheet)
    for r, (setting, root, label) in enumerate([(s, root, lab) for s in ('outside', 'inside')
                                                 for root, lab in ((Path(a.before), 'before'), (ING, 'after H-61/H-62'))]):
        for c, name in enumerate(changed):
            sheet.paste(tile(root / setting / f'{name}.png'), (c * TW, r * TH))
        d.rectangle([0, r * TH, 260, r * TH + 26], fill=(0, 0, 0))
        d.text((6, r * TH + 6), f'{setting}: {label}', fill=(255, 255, 0))
    sheet.save(a.compare, quality=90)
