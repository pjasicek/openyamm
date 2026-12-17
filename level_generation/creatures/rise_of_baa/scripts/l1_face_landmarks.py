"""Lane L1, 2026-12-11 (item 22 fix 1, Corrupted Elf tier A head): face landmarks of a head view, master vs base.

Per view, inside windows set around the base's features (canvas px, 1254 x 1254 head views):
  pupil      darkest 11 x 11 mean of luminance in the eye window (centre)
  nostril    darkest 7 x 7 mean in the nostril window
  mouth      the darkest row (mean luminance over the window's columns): the lip crease
  chin       the row of the strongest light-to-dark step down the window's columns (the shadow under the chin)
  ear tip    the topmost row of the largest piece of pink skin (r - g > 48, r - b > 60, r > 150, alpha) in the ear
             window (stricter than skin elsewhere: blond hair passes a looser test; the base, with its old dark
             hair, is measured with the looser r - g > 35, r - b > 50, r > 140). The base hair hides its ear tips in
             01/02/00, so there the ear tip is compared with the side views (03/04)
  jaw edge   (side views) the median over the window's columns of the first transparent row below y0: the jaw's
             underside on the outline
Prints one line per landmark: base, master and the difference. With --csv, also writes the rows to a CSV file.

    l1_face_landmarks.py --base DIR --masters DIR [--csv out.csv] [views...]
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

# (kind, name, x0, y0, x1, y1)
WINDOWS = {
    "01_front": [("pupil", "eye img-left", 510, 500, 630, 560), ("pupil", "eye img-right", 730, 500, 850, 560),
                 ("nostril", "nostril img-left", 620, 640, 672, 700), ("nostril", "nostril img-right", 676, 640, 730, 700),
                 ("mouth", "mouth line", 620, 720, 730, 800), ("chin", "chin", 630, 850, 720, 960),
                 ("ear", "ear img-left", 350, 300, 440, 650), ("ear", "ear img-right", 900, 300, 1010, 650)],
    "02_back": [("ear", "ear img-left", 243, 300, 353, 650), ("ear", "ear img-right", 813, 300, 903, 650)],
    "03_left": [("pupil", "eye", 180, 505, 300, 580), ("nostril", "nostril", 170, 670, 260, 730),
                ("mouth", "mouth line", 180, 730, 260, 800), ("jawedge", "jaw underside", 243, 850, 323, 990),
                ("ear", "ear", 480, 300, 720, 650)],
    "04_right": [("pupil", "eye", 953, 505, 1073, 580), ("nostril", "nostril", 993, 670, 1083, 730),
                 ("mouth", "mouth line", 993, 730, 1073, 800), ("jawedge", "jaw underside", 930, 850, 1010, 990),
                 ("ear", "ear", 533, 300, 773, 650)],
    "00_three_quarter": [("pupil", "eye far", 240, 505, 360, 575), ("pupil", "eye near", 400, 505, 520, 580),
                         ("nostril", "nostril", 330, 660, 440, 720), ("mouth", "mouth line", 320, 735, 450, 800),
                         ("ear", "ear", 720, 330, 900, 700)],
}


def load(path: Path):
    im = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    lum = im[..., :3].mean(axis=2)
    lum = np.where(im[..., 3] > 128, lum, 255.0)
    return im, lum


def measure(im, lum, kind, x0, y0, x1, y1, strict=True):
    if kind in ("pupil", "nostril"):
        k = 11 if kind == "pupil" else 7
        sm = ndimage.uniform_filter(lum, k)[y0:y1, x0:x1]
        y, x = np.unravel_index(np.argmin(sm), sm.shape)
        return (x + x0, y + y0)
    if kind == "mouth":
        rows = lum[y0:y1, x0:x1].mean(axis=1)
        return (None, int(np.argmin(rows)) + y0)
    if kind == "chin":
        rows = ndimage.uniform_filter1d(lum[y0:y1, x0:x1].mean(axis=1), 5)
        step = rows[:-6] - rows[6:]
        return (None, int(np.argmax(step)) + y0 + 3)
    if kind == "ear":
        r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
        skin = ((a > 200) & (r - g > 48) & (r - b > 60) & (r > 150)) if strict else \
            ((a > 200) & (r - g > 35) & (r - b > 50) & (r > 140))
        sub = ndimage.binary_opening(skin[y0:y1, x0:x1], iterations=1)
        if not strict:
            # the base: topmost row with >= 3 skin pixels (its old dark hair passes no skin test)
            rows = np.where(sub.sum(axis=1) >= 3)[0]
            if not len(rows):
                return (None, None)
            return (int(np.where(sub[rows[0]])[0].mean()) + x0, int(rows[0]) + y0)
        lab, n = ndimage.label(sub)
        if not n:
            return (None, None)
        sizes = ndimage.sum(np.ones(sub.shape), lab, range(1, n + 1))
        piece = lab == (int(np.argmax(sizes)) + 1)
        rows = np.where(piece.sum(axis=1) >= 2)[0]
        xs = np.where(piece[rows[0]])[0]
        return (int(xs.mean()) + x0, int(rows[0]) + y0)
    if kind == "jawedge":
        a = im[..., 3]
        ys = []
        for x in range(x0, x1):
            col = a[y0:y1, x] < 128
            if col.any():
                ys.append(int(np.argmax(col)) + y0)
        return (None, int(np.median(ys)) if ys else None)
    raise ValueError(kind)


def fmt(p):
    x, y = p
    return f"({'-' if x is None else x}, {'-' if y is None else y})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--masters", required=True)
    ap.add_argument("--csv")
    ap.add_argument("views", nargs="*")
    args = ap.parse_args()
    views = args.views or list(WINDOWS)
    out = []
    for view in views:
        bim, blum = load(Path(args.base) / f"{view}.png")
        mim, mlum = load(Path(args.masters) / f"{view}.png")
        for kind, name, x0, y0, x1, y1 in WINDOWS[view]:
            b = measure(bim, blum, kind, x0, y0, x1, y1, strict=False)
            m = measure(mim, mlum, kind, x0, y0, x1, y1)
            dx = None if b[0] is None or m[0] is None else m[0] - b[0]
            dy = None if b[1] is None or m[1] is None else m[1] - b[1]
            print(f"{view:16s} {name:18s} base {fmt(b):12s} master {fmt(m):12s} "
                  f"d ({'-' if dx is None else f'{dx:+d}'}, {'-' if dy is None else f'{dy:+d}'})")
            out.append([view, name, b[0], b[1], m[0], m[1], dx, dy])
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["view", "landmark", "base_x", "base_y", "master_x", "master_y", "dx", "dy"])
            w.writerows(out)


if __name__ == "__main__":
    main()
