#!/usr/bin/env python3
"""D-227: Castle Alamar's darker hull. `xahulldk` is the Ancient plating `xahull` at VALUE of its HSV value, hue and
saturation kept, nothing else changed (a uniform scale of R, G and B keeps hue and saturation). D-216 chose xahull for
"large dark-teal plates" that hold in D6's haze; at its own value (mean luma 80 at x2) the castle still read pale
against the sky at the p6 pose.

  hull_tone.py            write assets_source/worlds/xeen/textures_x4/xahulldk.png (the x4 master, from xahull's) and
                          assets_dev/worlds/xeen/textures_x2/xahulldk.png (from xahull's x2), by temp file + rename
  hull_tone.py --check    exit 1 when a written file is missing or differs from what this script makes

After writing: tools/cook_surface_textures.py --world xeen --only 'xeen/xahulldk' (the desktop .oytex).
"""
import argparse
import io
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
X4 = ROOT / 'assets_source/worlds/xeen/textures_x4'
X2 = ROOT / 'assets_dev/worlds/xeen/textures_x2'
SOURCE = 'xahull'
TARGET = 'xahulldk'
VALUE = 0.45        # D-227: 0.55 gave sky minus tower 30.3 at the p6 pose (clear day), under 35: 0.45, no lower


def darken(path):
    pixels = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
    return Image.fromarray(np.clip(np.rint(pixels * VALUE), 0, 255).astype(np.uint8), 'RGB')


def png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format='PNG', optimize=True)
    return buffer.getvalue()


def write(path, data):
    temporary = path.with_suffix('.png.tmp')
    temporary.write_bytes(data)
    os.chmod(temporary, 0o644)
    os.replace(temporary, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    differ = 0
    for folder in (X4, X2):
        made = darken(folder / f'{SOURCE}.png')
        path = folder / f'{TARGET}.png'
        if args.check:
            if not path.exists() or np.asarray(Image.open(path).convert(made.mode)).tobytes() != \
                    np.asarray(made).tobytes():
                print(f'differs: {path.relative_to(ROOT)}')
                differ += 1
        else:
            write(path, png_bytes(made))
            luma = (np.asarray(made.convert('RGB')).astype(np.float64) @ [0.299, 0.587, 0.114]).mean()
            print(f'wrote {path.relative_to(ROOT)} {made.size[0]}x{made.size[1]} mean luma {luma:.1f}')
    if args.check:
        print(f'{differ} differ')
        sys.exit(1 if differ else 0)


if __name__ == '__main__':
    main()
