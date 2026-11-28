#!/usr/bin/env python3
"""Before/after landmark sheet: painting | before | after per landmark camera, with look_metrics' mean and hot share.

    python3 tools/sheet.py <before views dir> <after views dir> <out.jpg> [labels: before after]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

MAP = Path(__file__).resolve().parents[1]
ART = MAP.parents[1] / 'concept/kreegfall_art'
sys.path.insert(0, str(MAP.parents[1] / 'tools'))
import look_metrics as lm  # noqa: E402

BATCH = {'l01': 'landmarks_a', 'l02': 'landmarks_a', 'l03': 'landmarks_a', 'l04': 'landmarks_a', 'l05': 'landmarks_b',
         'l06': 'landmarks_b', 'l07': 'landmarks_b', 'l08': 'landmarks_b', 'l09': 'landmarks_c', 'l10': 'landmarks_c',
         'l11': 'landmarks_c'}
W, H, TEXT = 520, 292, 22


def numbers(path, concept):
    try:
        m = lm.measure(path)
        return f"mean {m['mean']:.1f}  dark {m['dark']:.0f}%  hot {m['hot']:.1f}%"
    except Exception as error:  # the metrics are a guide; a sheet without them still serves the eye
        return str(error)[:60]


def main():
    before, after, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    labels = sys.argv[4:6] if len(sys.argv) > 5 else ['before', 'after']
    shots = sorted(p.name for p in after.glob('[01][0-9]-l*.png'))
    sheet = Image.new('RGB', (3 * W, len(shots) * (H + TEXT)), (20, 18, 20))
    draw = ImageDraw.Draw(sheet)
    for row, name in enumerate(shots):
        key = name[3:6]
        painting = ART / BATCH[key] / (name[3:-4] + '.png')
        y = row * (H + TEXT)
        for col, (path, label, concept) in enumerate([(painting, 'painting', True), (before / name, labels[0], False),
                                                      (after / name, labels[1], False)]):
            if path.exists():
                sheet.paste(Image.open(path).convert('RGB').resize((W, H)), (col * W, y + TEXT))
                draw.text((col * W + 6, y + 4), f'{name[3:-4]} {label}: {numbers(path, concept)}', fill=(230, 220, 210))
    sheet.save(out, quality=86)
    print(out)


if __name__ == '__main__':
    main()
