"""Prototype: lizard busts -> 118x158 oval head frames (one fixed crop per family), beside MM8 frames."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src = Path(sys.argv[1])
out = Path(sys.argv[2])
icons = Path('/home/pjasicek/github/OpenYAMM/assets_dev/engine/icons_x2')
TW, TH = 118, 158
SLOTS = [1, 4, 5, 7, 8, 9, 11, 12, 17, 18, 24, 34, 37, 38, 39, 50, 54, 55]


def head_window(files):
    """One crop window for the whole family: from frame 01, head top to a bit below the chin (narrowest neck row)."""
    a = np.array(Image.open(files[0]).convert('RGBA'))[:, :, 3] > 20
    ys = np.nonzero(a.any(axis=1))[0]
    top, bottom = ys[0], ys[-1]
    widths = a.sum(axis=1)
    search = range(top + (bottom - top) // 6, top + (bottom - top) // 2)
    neck = min(search, key=lambda y: widths[y])
    xs = np.nonzero(a[top:neck].any(axis=0))[0]
    cx = (xs[0] + xs[-1]) / 2
    h = (neck - top) * 1.62
    w = h * TW / TH
    y0 = top - h * 0.01
    return (int(cx - w / 2), int(y0), int(cx + w / 2), int(y0 + h))


oval = Image.new('L', (TW, TH), 0)
ImageDraw.Draw(oval).ellipse((1, 1, TW - 2, TH - 2), fill=255)
oval = oval.filter(ImageFilter.GaussianBlur(1.0))

for folder, ref in [('lizman 1', 'pc01'), ('lizman 2', 'pc01'), ('lizwoman 1', 'pc02'), ('lizwoman 2', 'pc02')]:
    files = sorted(p for p in (src / folder).iterdir() if p.stem.lower().startswith('face_'))
    win = head_window(files)
    print(folder, 'window', win, 'source px per x2 px', round((win[2] - win[0]) / TW, 2))
    sheet = Image.new('RGB', (len(SLOTS) * (TW + 4), 2 * (TH + 4) + 14), (45, 45, 45))
    for i, slot in enumerate(SLOTS):
        img = Image.open(files[slot - 1]).convert('RGBA').crop(win).resize((TW, TH), Image.LANCZOS)
        alpha = np.minimum(np.array(img)[:, :, 3], np.array(oval))
        img.putalpha(Image.fromarray(alpha.astype(np.uint8)))
        ref_img = Image.open(icons / f'{ref}-{slot:02d}.png').convert('RGBA')
        x = i * (TW + 4)
        sheet.paste(ref_img, (x, 14), ref_img)
        sheet.paste(img, (x, 14 + TH + 4), img)
        ImageDraw.Draw(sheet).text((x + 2, 1), f'{slot:02d}', fill=(255, 255, 0))
    sheet.save(out / f"{folder.replace(' ', '')}_facecrop.png")
