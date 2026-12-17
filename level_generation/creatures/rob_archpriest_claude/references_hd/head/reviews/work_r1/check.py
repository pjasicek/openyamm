import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HEAD = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
NAMES = ["01_front", "02_back", "03_left", "04_right"]

out = {}
imgs = {}
for n in NAMES:
    im = Image.open(HEAD / f"{n}.png").convert("RGBA")
    a = np.array(im)
    alpha = a[:, :, 3]
    imgs[n] = im
    hist = {
        "a0": int((alpha == 0).sum()),
        "a1_15": int(((alpha >= 1) & (alpha <= 15)).sum()),
        "a16_239": int(((alpha >= 16) & (alpha <= 239)).sum()),
        "a240_255": int((alpha >= 240).sum()),
    }
    solid = alpha >= 128
    filled = ndimage.binary_fill_holes(solid)
    holes = filled & ~solid
    lab, nh = ndimage.label(holes)
    sizes = sorted(ndimage.sum(holes, lab, range(1, nh + 1)).astype(int).tolist(), reverse=True) if nh else []
    lab2, ncomp = ndimage.label(solid)
    csizes = sorted(ndimage.sum(solid, lab2, range(1, ncomp + 1)).astype(int).tolist(), reverse=True) if ncomp else []
    # bright-white eye pixels
    rgb = a[:, :, :3].astype(int)
    white = (rgb.min(axis=2) > 225) & solid
    ys, xs = np.nonzero(white)
    eye = None
    if len(ys):
        eye = {"y_min": int(ys.min()), "y_max": int(ys.max()), "y_mean": float(ys.mean()),
               "x_min": int(xs.min()), "x_max": int(xs.max()), "n": int(len(ys))}
    # per-row width of opaque
    rows = solid.any(axis=1)
    top = int(np.argmax(rows))
    bottom = int(len(rows) - 1 - np.argmax(rows[::-1]))
    widths = {y: int(solid[y].sum()) for y in range(0, 1254, 100)}
    lefts = {}
    rights = {}
    for y in range(0, 1254, 50):
        xs_ = np.nonzero(solid[y])[0]
        if len(xs_):
            lefts[y] = int(xs_.min())
            rights[y] = int(xs_.max())
    out[n] = {"alpha": hist, "holes_count": nh, "holes_largest": sizes[:8], "holes_total": int(holes.sum()),
              "components": ncomp, "comp_sizes": csizes[:5], "white_eye": eye, "top": top, "bottom": bottom,
              "left_edge": lefts, "right_edge": rights}
    # hole visualisation
    vis = np.zeros((1254, 1254, 3), np.uint8)
    vis[solid] = (90, 90, 90)
    vis[holes] = (255, 0, 0)
    Image.fromarray(vis).save(WORK / f"holes_{n}.png")

json.dump(out, open(WORK / "stats.json", "w"), indent=1)
print(json.dumps({k: {kk: v[kk] for kk in ("alpha", "holes_count", "holes_largest", "holes_total", "components",
                                            "comp_sizes", "white_eye", "top", "bottom")} for k, v in out.items()},
                 indent=1))

# landmark sheet: front, left, right side by side on grey with horizontal lines every 50 px
W = 1254
sheet = Image.new("RGB", (W * 3, W), (128, 128, 128))
for i, n in enumerate(["03_left", "01_front", "04_right"]):
    sheet.paste(imgs[n], (i * W, 0), imgs[n])
d = ImageDraw.Draw(sheet)
for y in range(0, W, 50):
    d.line([(0, y), (W * 3, y)], fill=(255, 0, 0) if y % 100 == 0 else (0, 160, 255), width=1)
    d.text((4, y + 2), str(y), fill=(255, 255, 0))
sheet.crop((0, 250, W * 3, 1000)).resize((W * 3 // 2, 375)).save(WORK / "landmarks.png")
for i, n in enumerate(["03_left", "01_front", "04_right"]):
    sheet.crop((i * W + 150, 300, i * W + 1100, 950)).save(WORK / f"face_{n}.png")
