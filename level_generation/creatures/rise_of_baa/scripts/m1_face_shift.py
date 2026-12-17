"""Move a head view's painted face onto the base head's features, and repaint dark teeth pale (review touch-ups).

The edit is made on the raw Codex return kept by l1_head15_finish.py (raw/preconform/<view>), so a re-run of that
finish conforms the corrected paint again. The untouched return is kept once as raw/preconform_unshifted/<view>
and every run starts from it, so re-runs do not stack.

measure <base view> <tier view> <x0,y0,x1,y1>
    Best (dx, dy) that aligns the view's luminance edges with the base's inside the box (positive dy: the view's
    features sit lower than the base's).
apply <tier head dir> <view> --dy N --band x0,x1,y0,y1 [--taper T] [--teeth x0,y0,x1,y1 --cream RRGGBB]
    Warp the RGB only (the alpha stays) inside the band: rows and columns of the band move up by dy, tapering to 0
    over T px outside it, so hairline, ears and neck stay. --teeth then lifts the dark, low-saturation pixels of that
    box to a cream colour, keeping their relative shading.
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage


def edges(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    g = Image.alpha_composite(bg, im).convert("L").filter(ImageFilter.GaussianBlur(2))
    a = np.asarray(g).astype(np.float32)
    gy, gx = np.gradient(a)
    return np.hypot(gx, gy)


def measure(base: Path, view: Path, box: list[int]) -> tuple[float, int, int, float]:
    x0, y0, x1, y1 = box
    eb = edges(base)[y0:y1, x0:x1]
    eb = (eb - eb.mean()) / (eb.std() + 1e-6)
    et = edges(view)
    best = (-9.0, 0, 0)
    for dy in range(-30, 31):
        for dx in range(-12, 13, 2):
            t = et[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
            t = (t - t.mean()) / (t.std() + 1e-6)
            c = float((eb * t).mean())
            if c > best[0]:
                best = (c, dx, dy)
    t0 = et[y0:y1, x0:x1]
    t0 = (t0 - t0.mean()) / (t0.std() + 1e-6)
    return best[0], best[1], best[2], float((eb * t0).mean())


def ramp(n: int, lo: int, hi: int, taper: int) -> np.ndarray:
    """1 inside [lo, hi], falling smoothly to 0 over taper px on both sides."""
    i = np.arange(n, dtype=np.float32)
    w = np.clip(np.minimum(i - (lo - taper), (hi + taper) - i) / taper, 0, 1)
    return w * w * (3 - 2 * w)


def apply(d: Path, view: str, dy: float, band: list[int], taper: int, teeth: list[int] | None, cream: str) -> str:
    raw = d / "raw/preconform" / view
    keep = d / "raw/preconform_unshifted" / view
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(raw, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
    h, w = im.shape[:2]
    x0, x1, y0, y1 = band
    disp = dy * ramp(h, y0, y1, taper)[:, None] * ramp(w, x0, x1, taper)[None, :]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = im.copy()
    # premultiplied sampling so transparent RGB never bleeds into the face
    a = im[..., 3:4] / 255
    pm = np.concatenate([im[..., :3] * a, im[..., 3:4]], axis=2)
    for c in range(4):
        out[..., c] = ndimage.map_coordinates(pm[..., c], [yy + disp, xx], order=1, mode="nearest")
    na = np.maximum(out[..., 3:4] / 255, 1e-3)
    rgb = np.clip(out[..., :3] / na, 0, 255)
    # where the moved paint came from outside the return's outline, take the nearest moved paint instead
    valid = out[..., 3] >= 128
    _, idx = ndimage.distance_transform_edt(~valid, return_indices=True)
    gap = ~valid
    rgb[gap] = rgb[idx[0][gap], idx[1][gap]]
    moved = disp > 0.05
    res = im.copy()
    res[moved, :3] = rgb[moved]            # alpha stays the return's own
    note = f"face paint moved up {dy:g} px in x {x0}-{x1}, y {y0}-{y1} (taper {taper})"
    if teeth:
        tx0, ty0, tx1, ty1 = teeth
        sub = res[ty0:ty1, tx0:tx1, :3]
        mx, mn = sub.max(axis=2), sub.min(axis=2)
        lum = sub.mean(axis=2)
        sat = (mx - mn) / np.maximum(mx, 1)
        sel = (sat < 0.22) & (lum > 35) & (lum < 175)
        sel = ndimage.binary_opening(sel, iterations=1)
        soft = ndimage.gaussian_filter(sel.astype(np.float32), 1.2)
        tgt = np.array([int(cream[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
        ref = np.percentile(lum[sel], 90) if sel.any() else 1.0
        shade = np.clip(lum / max(ref, 1), 0.35, 1.1)[..., None]
        sub[:] = sub * (1 - soft[..., None]) + np.clip(tgt * shade, 0, 255) * soft[..., None]
        note += f"; teeth {sel.sum()} px lifted to #{cream} in {teeth}"
    Image.fromarray(res.round().astype(np.uint8)).save(raw)
    return note


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["measure", "apply"])
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("box", nargs="?")
    ap.add_argument("--dy", type=float, default=0)
    ap.add_argument("--band")
    ap.add_argument("--taper", type=int, default=40)
    ap.add_argument("--teeth")
    ap.add_argument("--cream", default="e8dcc0")
    o = ap.parse_args()
    if o.mode == "measure":
        c, dx, dy, c0 = measure(Path(o.a), Path(o.b), [int(v) for v in o.box.split(",")])
        print(f"{o.b}: best corr {c:.3f} at dx {dx} dy {dy}; corr at 0,0 {c0:.3f}")
    else:
        band = [int(v) for v in o.band.split(",")]
        teeth = [int(v) for v in o.teeth.split(",")] if o.teeth else None
        print(apply(Path(o.a), o.b, o.dy, band, o.taper, teeth, o.cream))


if __name__ == "__main__":
    main()
