#!/usr/bin/env python3
"""Paint-over sheet for Vharakesh: painting | capture(s) per landmark camera (gen.py VIEWS), look_metrics numbers.

    python3 tools/sheet.py <out.jpg> <views dir> [<older views dir> ...]   (newest first after the painting)

Paintings: concept/map2/art/<name>.webp (l01-l12); m01 (the ground board) is set beside the overview capture.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

MAP = Path(__file__).resolve().parents[1]
ART = MAP.parents[1] / 'concept/map2/art'
sys.path.insert(0, str(MAP.parents[1] / 'tools'))
sys.path.insert(0, str(MAP))
import look_metrics as lm  # noqa: E402
import gen  # noqa: E402

W, H, TEXT = 480, 320, 22


def numbers(path):
    try:
        m = lm.measure(path)
        return f"mean {m['mean']:.0f} dark {m['dark']:.0f}% sat {m['sat']:.2f} hot {m['hot']:.1f}%"
    except Exception as error:
        return str(error)[:50]


def main():
    out = Path(sys.argv[1])
    dirs = [Path(d) for d in sys.argv[2:]]
    shelf = [v[0] for v in gen.VIEWS if v[0] < 'l09'] + ['overview_shelf']
    crown = [v[0] for v in gen.VIEWS if v[0] >= 'l09'] + ['overview_crown']
    rows = []
    for i, name in enumerate(shelf + crown, 1):
        shot = f'{i:02d}-{name}'
        if name.startswith('overview'):
            if name == 'overview_shelf':
                rows.append((shot, ART / 'm01_new_ground.webp'))
            continue
        rows.append((shot, ART / f'{name}.webp'))
    import glob
    for d in dirs:      # older rounds numbered the shots in VIEWS order: link them by name
        for name in shelf + crown:
            want = d / f'{[r[0] for r in rows if r[0].endswith(name)][0]}.png' if any(r[0].endswith(name) for r in rows) else None
            if want and not want.exists():
                old = glob.glob(str(d / f'*-{name}.png'))
                if old:
                    want.symlink_to(Path(old[0]).name)
    cols = 1 + len(dirs)
    sheet = Image.new('RGB', (cols * W, len(rows) * (H + TEXT)), (20, 18, 20))
    draw = ImageDraw.Draw(sheet)
    for r, (shot, painting) in enumerate(rows):
        y = r * (H + TEXT)
        cells = [(painting, painting.stem)] + [(d / f'{shot}.png', d.name) for d in dirs]
        for c, (path, label) in enumerate(cells):
            if path.exists():
                sheet.paste(Image.open(path).convert('RGB').resize((W, H)), (c * W, y + TEXT))
                draw.text((c * W + 6, y + 4), f'{shot[3:]} {label}: {numbers(path)}', fill=(230, 220, 210))
            else:
                draw.text((c * W + 6, y + 4), f'{shot[3:]} {label}: missing', fill=(200, 120, 120))
    sheet.save(out, quality=86)
    print(out)


if __name__ == '__main__':
    main()
