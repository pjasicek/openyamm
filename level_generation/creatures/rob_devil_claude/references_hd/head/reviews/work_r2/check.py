import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HEAD = Path(sys.argv[1])
WORK = Path(sys.argv[2])
names = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]
imgs = {}
for n in names:
    im = Image.open(HEAD / f"{n}.png")
    print(n, im.mode, im.size)
    a = np.array(im.convert("RGBA"))
    imgs[n] = a
    al = a[..., 3]
    hist = {
        "a0": int((al == 0).sum()),
        "a1_15": int(((al >= 1) & (al <= 15)).sum()),
        "a16_254": int(((al >= 16) & (al <= 254)).sum()),
        "a255": int((al == 255).sum()),
    }
    ys, xs = np.nonzero(al > 0)
    print("  alpha", hist, "bbox", xs.min(), ys.min(), xs.max(), ys.max())
    # edge colour: semi-transparent pixels mean rgb
    edge = (al > 16) & (al < 240)
    if edge.any():
        print("  edge rgb mean", a[edge][:, :3].mean(0).round(1), "count", int(edge.sum()))
    # light pixels near the edge (white halo)
    opaque = al > 200
    rgb = a[..., :3].astype(int)
    bright = opaque & (rgb.min(-1) > 200)
    print("  near-white opaque px", int(bright.sum()))
    # per-row width profile: rows of opaque body
    rows = (al > 128).sum(1)
    # bottom row cut flatness
    print("  bottom rows widths", [int(rows[y]) for y in range(ys.max() - 4, ys.max() + 1)])
    # red skin stats: pixels with r > g+40
    red = opaque & (rgb[..., 0] > rgb[..., 1] + 60)
    print("  red px mean rgb", rgb[red].mean(0).round(1), "median", np.median(rgb[red], 0))

# landmark guide sheet: front, left, right, back side by side with horizontal lines every 50 px
order = ["03_left", "01_front", "04_right", "02_back", "00_three_quarter"]
W = 1254
sheet = Image.new("RGB", (W * len(order), 1254), (40, 40, 40))
for i, n in enumerate(order):
    im = Image.fromarray(imgs[n])
    bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
    bg.alpha_composite(im)
    sheet.paste(bg.convert("RGB"), (i * W, 0))
d = ImageDraw.Draw(sheet)
for y in range(0, 1254, 50):
    col = (0, 255, 255) if y % 100 == 0 else (0, 120, 120)
    d.line([(0, y), (sheet.width, y)], fill=col, width=1)
    d.text((2, y + 1), str(y), fill=(255, 255, 255))
sheet.save(WORK / "rows_sheet.png")
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(WORK / "rows_sheet_half.png")

# crops of the face band at full res for eye/mouth comparison
for n in ["03_left", "01_front", "04_right"]:
    im = Image.fromarray(imgs[n])
    bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
    bg.alpha_composite(im)
    c = bg.convert("RGB").crop((0, 400, 1254, 900))
    dd = ImageDraw.Draw(c)
    for y in range(0, 500, 25):
        dd.line([(0, y), (1254, y)], fill=(0, 255, 255) if y % 50 == 0 else (0, 110, 110))
        dd.text((2, y + 1), str(400 + y), fill=(255, 255, 255))
    c.save(WORK / f"face_band_{n}.png")

# alpha over magenta to see halos
for n in names:
    im = Image.fromarray(imgs[n])
    bg = Image.new("RGBA", im.size, (255, 0, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").resize((627, 627), Image.LANCZOS).save(WORK / f"magenta_{n}.png")
