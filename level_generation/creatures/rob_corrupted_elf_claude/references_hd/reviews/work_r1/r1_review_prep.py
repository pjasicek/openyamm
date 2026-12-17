#!/usr/bin/env python3
"""Reviewer 1 prep for R master sets (read only on masters; writes only into <project>/references_hd/reviews/work_r1/).

Per tier: metrics (alpha IoU vs base, band deviations, alpha health, cropping), an overlay sheet (master paint on grey
with the base outline drawn in red, plus the mask diff: grey both, red base only, blue master only), close-up crops of
head / hands / feet bands with the base outline, and a Maestro sheet (standing views + attack, upscaled nearest).

    r1_review_prep.py <project_dir> <base_masters_dir> <xmA> <xmB> <xmC>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts")
import outline_fit  # noqa: E402  (fit_view / bands_of are read only)

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
NATIVE = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")


def rgba(p: Path) -> np.ndarray:
    return np.array(Image.open(p).convert("RGBA"))


def alpha_health(a: np.ndarray) -> dict:
    al = a[..., 3]
    m = al >= 128
    semi = (al > 0) & (al < 255)
    lab, n = ndimage.label(al > 0)
    sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
    big = int(np.argmax(sizes)) + 1 if n else 0
    stray = int(sum(s for i, s in enumerate(sizes, 1) if i != big))
    far = ndimage.distance_transform_edt(~m) > 6
    rows, cols = np.where(al > 0)
    h, w = al.shape
    edge = {"top": int(rows.min()) if rows.size else -1, "bottom": int(h - 1 - rows.max()) if rows.size else -1,
            "left": int(cols.min()) if cols.size else -1, "right": int(w - 1 - cols.max()) if cols.size else -1}
    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    return {
        "size": [w, h],
        "semi_alpha_px": int(semi.sum()),
        "semi_alpha_far_px": int((semi & far).sum()),
        "rgb_under_alpha0_px": int(((al == 0) & (a[..., :3].max(axis=2) > 0)).sum()),
        "components": int(n),
        "stray_px_outside_main": stray,
        "margins_px": edge,
        "corner_alpha": [int(c[3]) for c in corners],
        "light_halo_px": int(((al > 0) & (al < 200) & (a[..., :3].min(axis=2) > 225)).sum()),
    }


def outline(mask: np.ndarray) -> np.ndarray:
    return mask & ~ndimage.binary_erosion(mask, iterations=2)


def paint_tile(a: np.ndarray, b: np.ndarray, bg=(120, 120, 120)) -> Image.Image:
    al = a[..., 3:4].astype(np.float32) / 255.0
    out = a[..., :3].astype(np.float32) * al + np.array(bg, np.float32) * (1 - al)
    out = out.astype(np.uint8)
    out[outline(b)] = (255, 0, 0)
    return Image.fromarray(out, "RGB")


def diff_tile(m: np.ndarray, b: np.ndarray) -> Image.Image:
    img = np.full(m.shape + (3,), 255, np.uint8)
    img[m & b] = (150, 150, 150)
    img[b & ~m] = (220, 30, 30)
    img[m & ~b] = (30, 60, 230)
    return Image.fromarray(img, "RGB")


def hstack(tiles, pad=8, bg=(255, 255, 255)):
    h = max(t.height for t in tiles)
    w = sum(t.width for t in tiles) + pad * (len(tiles) - 1)
    s = Image.new("RGB", (w, h), bg)
    x = 0
    for t in tiles:
        s.paste(t, (x, 0))
        x += t.width + pad
    return s


def vstack(tiles, pad=8, bg=(255, 255, 255)):
    w = max(t.width for t in tiles)
    h = sum(t.height for t in tiles) + pad * (len(tiles) - 1)
    s = Image.new("RGB", (w, h), bg)
    y = 0
    for t in tiles:
        s.paste(t, (0, y))
        y += t.height + pad
    return s


def label(img: Image.Image, text: str) -> Image.Image:
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 8 * len(text) + 8, 16], fill=(0, 0, 0))
    d.text((4, 2), text, fill=(255, 255, 0))
    return img


def crops(a: np.ndarray, b: np.ndarray, base_a: np.ndarray, view: str) -> Image.Image:
    """Head, hands (row band at the hand height), feet: master with base outline, beside the base itself."""
    rows = np.where(b.any(axis=1))[0]
    cols = np.where(b.any(axis=0))[0]
    top, bot = int(rows[0]), int(rows[-1])
    hgt = bot - top
    regions = {"head": (top - 20, top + int(0.2 * hgt)), "hands": (top + int(0.38 * hgt), top + int(0.62 * hgt)),
               "feet": (top + int(0.82 * hgt), bot + 20)}
    x0, x1 = max(0, int(cols[0]) - 20), min(b.shape[1], int(cols[-1]) + 20)
    tiles = []
    for name, (y0, y1) in regions.items():
        y0, y1 = max(0, y0), min(b.shape[0], y1)
        mt = paint_tile(a[y0:y1, x0:x1], b[y0:y1, x0:x1])
        bt = paint_tile(base_a[y0:y1, x0:x1], b[y0:y1, x0:x1])
        tiles.append(label(hstack([mt, bt]), f"{view[:2]} {name}: master | base"))
    return vstack(tiles)


def maestro_sheet(xms, names) -> Image.Image:
    rows = []
    for xm, n in zip(xms, names):
        sv = Image.open(NATIVE / xm / "standing_views.png").convert("RGBA")
        sv = sv.resize((sv.width * 2, sv.height * 2), Image.NEAREST)
        at = Image.open(NATIVE / xm / "attack_front.png").convert("RGBA")
        at = at.resize((int(at.width * sv.height / at.height), sv.height), Image.NEAREST)
        tiles = []
        for t in (sv, at):
            bg = Image.new("RGBA", t.size, (120, 120, 120, 255))
            bg.alpha_composite(t)
            tiles.append(bg.convert("RGB"))
        rows.append(label(hstack(tiles), f"tier {n} {xm}"))
    return vstack(rows, pad=12)


def main() -> int:
    proj, base_dir = Path(sys.argv[1]), Path(sys.argv[2])
    xms = sys.argv[3:6]
    hd = proj / "references_hd"
    work = hd / "reviews" / "work_r1"
    work.mkdir(parents=True, exist_ok=True)
    maestro_sheet(xms, "ABC").save(work / "maestro_abc.png")
    base_tiles = [label(paint_tile(rgba(base_dir / v), rgba(base_dir / v)[..., 3] >= 128), v) for v in VIEWS]
    s = hstack(base_tiles)
    s.resize((s.width // 3, s.height // 3), Image.LANCZOS).save(work / "base_views.png")
    metrics = {}
    for tier, folder in (("A", hd), ("B", hd / "tier_b"), ("C", hd / "tier_c")):
        tm = {}
        paint, diffs, close = [], [], []
        for v in VIEWS:
            mp, bp = folder / v, base_dir / v
            a, ba = rgba(mp), rgba(bp)
            m, b = a[..., 3] >= 128, ba[..., 3] >= 128
            r = outline_fit.fit_view(mp, bp)
            r["alpha"] = alpha_health(a)
            tm[v] = r
            if m.shape != b.shape:
                continue
            paint.append(label(paint_tile(a, b), f"{tier} {v} IoU {r['iou']:.3f}"))
            diffs.append(diff_tile(m, b))
            close.append(crops(a, b, ba, v))
        metrics[tier] = tm
        s = vstack([hstack(paint), hstack(diffs)])
        s.resize((s.width // 3, s.height // 3), Image.LANCZOS).save(work / f"tier_{tier}_overlay.png")
        c = hstack(close)
        if c.width > 3000:
            f = 3000 / c.width
            c = c.resize((int(c.width * f), int(c.height * f)), Image.LANCZOS)
        c.save(work / f"tier_{tier}_closeups.png")
    (work / "metrics.json").write_text(json.dumps(metrics, indent=1) + "\n")
    for tier, tm in metrics.items():
        for v, r in tm.items():
            if "error" in r:
                print(tier, v, r["error"])
                continue
            worst_out = max(r["bands"].items(), key=lambda kv: kv[1]["out_px"])
            worst_in = max(r["bands"].items(), key=lambda kv: kv[1]["in_px"])
            al = r["alpha"]
            print(f"{tier} {v:22s} IoU {r['iou']:.3f} out {worst_out[1]['out_px']:5.1f} {worst_out[0]:14s} "
                  f"in {worst_in[1]['in_px']:5.1f} {worst_in[0]:14s} size {al['size']} semi {al['semi_alpha_px']} "
                  f"semifar {al['semi_alpha_far_px']} rgb0 {al['rgb_under_alpha0_px']} comps {al['components']} "
                  f"stray {al['stray_px_outside_main']} halo {al['light_halo_px']} marg {list(al['margins_px'].values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
