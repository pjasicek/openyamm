#!/usr/bin/env python3
"""D-214: the Reflectors' cold panels. Each xcd<el> is a dark copy of its core panel xcore<el> (Castle Xeen's element
cores): the riveted frame stays as it is, inside the window the picture goes to 30 % brightness and 40 % saturation
with one soft diagonal sheen of about +8 luma, so the element can still be made out behind dark glass.

  reflector_panels.py            write assets_source/worlds/xeen/textures_x4/xcd<el>.png (512 x 1024, the x4 master)
                                 and assets_dev/worlds/xeen/textures_x2/xcd<el>.png (256 x 512), by temp file + rename
  reflector_panels.py --check    exit 1 when a written file is missing or differs from what this script makes
  reflector_panels.py --sheet <png>  a contact sheet: core and cold panel side by side, with the window mask outlined

The window of each panel is its outline measured on the picture (WINDOWS), eased in by a 6-texel feather so the
frame's inner lip is untouched.
After writing: tools/cook_surface_textures.py --world xeen --only 'xeen/xcd*' (the desktop .oytex).
"""
import argparse
import io
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
X4 = ROOT / 'assets_source/worlds/xeen/textures_x4'
X2 = ROOT / 'assets_dev/worlds/xeen/textures_x2'
ELEMENTS = ['fire', 'air', 'earth', 'water']
BRIGHTNESS = 0.30
SATURATION = 0.40
SHEEN_LUMA = 8.0
FEATHER = 6.0       # texels at x4
# the window of each core panel in its x4 master (x0, y0, x1, y1, corner chamfer), measured on the pictures (the
# frames differ: fire and earth octagonal, air a glass cylinder between metal caps, water rounded)
WINDOWS = {'fire': (88, 84, 426, 932, 34), 'air': (72, 104, 444, 906, 18), 'earth': (46, 70, 470, 962, 36),
           'water': (74, 62, 436, 958, 20)}


def window_mask(element, size):
    """A float mask (0..1) of the panel's window in an x4 master: the window's chamfered outline, eased in by the
    feather so the frame's inner lip stays untouched."""
    x0, y0, x1, y1, c = WINDOWS[element]
    outline = Image.new('L', size, 0)
    ImageDraw.Draw(outline).polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1),
                                     (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)], fill=255)
    inner = ndimage.distance_transform_edt(np.asarray(outline) > 0)
    return np.clip(inner / FEATHER, 0.0, 1.0)


def darken(rgb, mask):
    img = rgb.astype(np.float32)
    luma = img @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    grey = luma[..., None]
    dark = (grey + (img - grey) * SATURATION) * BRIGHTNESS
    h, w = mask.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # one soft band across the glass from the upper left to the lower right
    t = (xx / w * 0.5 + yy / h) - 0.55
    sheen = SHEEN_LUMA * np.exp(-(t / 0.12) ** 2)
    dark = dark + sheen[..., None]
    out = img * (1.0 - mask[..., None]) + dark * mask[..., None]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def make(element):
    src = np.asarray(Image.open(X4 / f'xcore{element}.png').convert('RGB'))
    mask = window_mask(element, (src.shape[1], src.shape[0]))
    x4 = Image.fromarray(darken(src, mask))
    x2 = x4.resize((x4.width // 2, x4.height // 2), Image.LANCZOS)
    return x4, x2, mask


def png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=True)
    return buf.getvalue()


def write(path, data):
    tmp = path.with_suffix('.png.tmp')
    tmp.write_bytes(data)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--sheet')
    args = ap.parse_args()
    bad = 0
    tiles = []
    for el in ELEMENTS:
        x4, x2, mask = make(el)
        for folder, img in ((X4, x4), (X2, x2)):
            path = folder / f'xcd{el}.png'
            if args.check:
                if not path.exists() or np.asarray(Image.open(path).convert('RGB')).tobytes() != \
                        np.asarray(img).tobytes():
                    print(f'differs: {path.relative_to(ROOT)}')
                    bad += 1
            elif not args.sheet:
                write(path, png_bytes(img))
                print(f'wrote {path.relative_to(ROOT)} {img.size[0]}x{img.size[1]}')
        if args.sheet:
            core = Image.open(X4 / f'xcore{el}.png').convert('RGB')
            edge = ndimage.binary_dilation(mask > 0.5) & ~(mask > 0.5)
            outlined = np.asarray(core).copy()
            outlined[edge] = (255, 0, 255)
            tiles += [Image.fromarray(outlined), x4]
    if args.sheet:
        w, h = tiles[0].size
        sheet = Image.new('RGB', (len(tiles) * (w // 2 + 8), h // 2), (40, 40, 40))
        for i, t in enumerate(tiles):
            sheet.paste(t.resize((w // 2, h // 2)), (i * (w // 2 + 8), 0))
        sheet.save(args.sheet)
        print('sheet', args.sheet)
    if args.check:
        print(f'{bad} differ')
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
