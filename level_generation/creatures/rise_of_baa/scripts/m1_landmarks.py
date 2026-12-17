"""Lane M1 (T2R, 2026-12-12): register head-set front views to the base head's own features, and check them.

Cause of the low faces (reviews r1/r3): Codex's image edit of the base 01_front also sees the tier's 3x head crop from
the body master (input 6), a same-view picture framed differently (the body master's face sits lower and larger in
its square). The edit blends the two and draws the eyes, nose and mouth 10-30 px low; the side views have no such
same-view picture and stay on the base. The fix is a step of the head pipeline, after Codex and before
l1_head15_finish.py: fit an affine map from edge matches between the return and the base front, warp the return
(paint and its alpha together, so the conform keeps it as placed), then measure the landmarks again.

    m1_landmarks.py grid <base>                         base front with a 50 px grid (to place landmark boxes)
    m1_landmarks.py check <fam> [<fam> ...]             eyes / nose / mouth offsets of every tier's 01_front
    m1_landmarks.py fix <fam> <tier> [--force]          register raw/preconform/01_front.png to the base (kept once
                                                        as raw/preconform_unregistered/), then run the finish
Offsets: positive dy = the view's feature sits LOWER than the base's; positive dx = to the image right.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
HB = C / "rise_of_baa/work_l1/head_bases"
ABC = [".", "tier_b", "tier_c"]
# family: (base head, tiers, landmark boxes x0,y0,x1,y1 on the 1254 canvas of the base front)
FAMS = {
    "corrupted_angel": ("mm7_m150_v2", ["."], {}),
    "titan": ("mm7_m414_claude", ABC, {}),
    "ghoul": ("mm7_m470_claude", ABC, {}),
    "harpy": ("mm7_m262_claude", ABC, {}),
    "djinn": ("mm6_djn_claude", ABC, {}),
    "skeleton": ("mm7_m398_claude", ABC, {}),
    "zombie": ("mm7_m438_claude", ["tier_a", "tier_b"], {}),
    "monk": ("rob_monk_hood", [".", "tier_c"], {}),
}
BOXES = json.loads((S / "m1_landmarks.json").read_text()) if (S / "m1_landmarks.json").exists() else {}
LIMIT = 6.0
# features the affine cannot reach (measured by eye where the edge match is unreliable, e.g. an open mouth painted on
# closed lips): ((x, y) of the base feature, (dx, dy) of the view feature from it after the affine, radius px)
# bases whose edges cannot be matched against paint: the return is laid on the base by its outline instead
NO_AFFINE = {("monk", "."), ("monk", "tier_c")}   # the eyes are then set on the sockets by REMAP_Y
LOCAL = {
    ("zombie", "tier_a"): [((548, 530), (-22, 0), 55), ((645, 672), (-7, -20), 50)],
    # monk: the base is untextured clay, so edge matches against the painted face are meaningless; measured by eye
    # against the clay eye sockets after the outline fit (A: within 3 px; C: the blindfold centred 28 px below them)
    ("monk", "."): [],
    ("monk", "tier_c"): [],
}
# piecewise-linear vertical remaps, (output y, source y) knots, applied across the width after LOCAL: monk C's blindfold
# was painted 28 px below the eye sockets; its top is raised 21 px and its bottom 10 px (the band stretched, the brow
# above squeezed, the cheeks below stretched 1.2x) so that it covers the eyes while the nose and mouth stay
REMAP_Y = {
    ("monk", "tier_c"): [(430, 430), (478, 499), (556, 566), (590, 599), (644, 653), (700, 700)],   # + nose, mouth 9 px
    ("monk", "."): [(440, 440), (497, 508), (580, 580)],   # A's eyes 11 px low (irises at y 508, sockets 497)
}
# monk C's front painted the hood opening as a round arch, wider at the top than the base's diagonal brim (review
# heads_20261212 r2): the piping is laid on the base face boundary, read off the clay render (y, x)
ARCH = {
    ("monk", "tier_c"): {"rows": [420, 650], "fade": 25, "pipe": 10,
                         "left": [(445, 588), (487, 550), (547, 490), (577, 483), (633, 477)],
                         "right": [(445, 662), (452, 670), (500, 717), (550, 747), (573, 760), (633, 768)]},
}


def edges(im: Image.Image) -> np.ndarray:
    im = im.convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    g = Image.alpha_composite(bg, im).convert("L").filter(ImageFilter.GaussianBlur(2))
    a = np.asarray(g).astype(np.float32)
    gy, gx = np.gradient(a)
    return np.hypot(gx, gy)


def match(eb: np.ndarray, et: np.ndarray, box, r: int = 40) -> tuple[float, int, int]:
    """Best (corr, dx, dy) placing the base's box content in the view (coarse 3 px, then 1 px)."""
    x0, y0, x1, y1 = box
    b = eb[y0:y1, x0:x1]
    b = (b - b.mean()) / (b.std() + 1e-6)
    h, w = et.shape

    def corr(dx, dy):
        if y0 + dy < 0 or x0 + dx < 0 or y1 + dy > h or x1 + dx > w:
            return -9.0
        t = et[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
        t = (t - t.mean()) / (t.std() + 1e-6)
        return float((b * t).mean())

    best = max((corr(dx, dy), dx, dy) for dy in range(-r, r + 1, 3) for dx in range(-r, r + 1, 3))
    _, cx, cy = best
    return max((corr(dx, dy), dx, dy) for dy in range(cy - 3, cy + 4) for dx in range(cx - 3, cx + 4))


def head_dir(fam: str, tier: str) -> Path:
    root = C / f"rob_{fam}_claude/references_hd/head"
    return root if tier == "." else root / tier


def landmarks(fam: str, view: Path) -> dict:
    base = FAMS[fam][0]
    eb = edges(Image.open(HB / base / "01_front.png"))
    et = edges(Image.open(view))
    out = {}
    for name, box in BOXES[base].items():
        c, dx, dy = match(eb, et, box)
        out[name] = (dx, dy, round(c, 2))
    return out


def fit_affine(eb: np.ndarray, et: np.ndarray, alpha: np.ndarray, marks: list | None = None):
    """Least-squares affine (x, y) -> displacement from block matches over the opaque head, outliers dropped."""
    ys, xs = np.nonzero(alpha >= 200)
    pts, d, wts = [], [], []
    for y in range(ys.min() + 32, ys.max() - 96, 64):
        for x in range(xs.min() + 32, xs.max() - 96, 64):
            box = (x, y, x + 128, y + 128)
            if (alpha[y:y + 128, x:x + 128] >= 200).mean() < 0.85 or eb[y:y + 128, x:x + 128].std() < 1.5:
                continue
            c, dx, dy = match(eb, et, box, r=45)
            if c > 0.45:
                pts.append((x + 64, y + 64))
                d.append((dx, dy))
                wts.append(c)
    # the eyes, nose and mouth matches count as many blocks each (the features are what must land; the hair and
    # outline blocks only steady the fit)
    for (cx, cy), (dx, dy), c in marks or []:
        if c >= 0.6:
            pts += [(cx, cy)] * 12
            d += [(dx, dy)] * 12
            wts += [c] * 12
    P, D, W = np.array(pts, float), np.array(d, float), np.array(wts)
    keep = np.ones(len(P), bool)
    for _ in range(4):
        A = np.c_[P[keep], np.ones(keep.sum())]
        sw = np.sqrt(W[keep])[:, None]
        M, *_ = np.linalg.lstsq(A * sw, D[keep] * sw, rcond=None)
        res = np.hypot(*(np.c_[P, np.ones(len(P))] @ M - D).T)
        keep = res < max(6.0, np.percentile(res[keep], 80))
    return M, len(P), int(keep.sum())


def local(im: np.ndarray, px: float, py: float, dx: float, dy: float, sig) -> np.ndarray:
    """Move one feature by (-dx, -dy) with a smooth Gaussian falloff (radius sig), paint and alpha together."""
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx_, sy_, hy = (sig, sig, 0) if np.isscalar(sig) else (tuple(sig) + (0,))[:3]   # radius; (x, y) radii; + flat half-height
    ey = np.maximum(np.abs(yy - py) - hy, 0)   # a band moved as one piece within hy of py, falling off beyond
    g = np.exp(-((xx - px) ** 2 / (2 * sx_ * sx_) + ey ** 2 / (2 * sy_ * sy_)))
    sx, sy = xx + dx * g, yy + dy * g
    a = im[..., 3:4] / 255
    pm = np.concatenate([im[..., :3] * a, im[..., 3:4]], axis=2)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [sy, sx], order=1, mode="constant") for c in range(4)], 2)
    na = np.maximum(out[..., 3:4] / 255, 1e-3)
    out[..., :3] = np.where(out[..., 3:4] > 0.5, np.clip(out[..., :3] / na, 0, 255), 0)
    return out


def alpha_fit(m: np.ndarray, bm: np.ndarray) -> np.ndarray:
    """Uniform scale and move that best lay the return's outline on the base's (grid search on IoU at 1/4 size), as
    the displacement form warp() takes. For bases whose edges cannot be matched against paint (untextured clay)."""
    ys, xs = np.nonzero(m)
    by, bx = np.nonzero(bm)
    cx, cy = xs.mean(), ys.mean()
    s0 = np.sqrt(bm.sum() / max(m.sum(), 1))
    d0x, d0y = bx.mean() - cx, by.mean() - cy
    m4, b4 = m[::4, ::4].astype(np.float32), bm[::4, ::4]
    h, w = m4.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    best = (-1.0, s0, d0x, d0y)
    for s in s0 * np.linspace(0.94, 1.06, 13):
        for ddx in range(-16, 17, 4):
            for ddy in range(-16, 17, 4):
                dx, dy = d0x + ddx, d0y + ddy
                qx = (xx - (cx + dx) / 4) / s + cx / 4
                qy = (yy - (cy + dy) / 4) / s + cy / 4
                t = ndimage.map_coordinates(m4, [qy, qx], order=0) > 0.5
                iou = (t & b4).sum() / max((t | b4).sum(), 1)
                if iou > best[0]:
                    best = (iou, s, dx, dy)
    _, s, dx, dy = best
    M = np.zeros((3, 2))
    M[0, 0] = M[1, 1] = 1 / s - 1
    M[2, 0] = cx - (cx + dx) / s
    M[2, 1] = cy - (cy + dy) / s
    return M


def arch_fit(im: np.ndarray, spec: dict) -> np.ndarray:
    """Lay a painted hood opening's piping on the base's brim, row by row: each row is resampled piecewise-linearly so
    the piping's outer edges (gold, found by hue) land `pipe` px outside the base face boundary (spec polylines of
    (y, x)); the row's outline stays. The shift fades out over `fade` rows at both ends of `rows`."""
    h, w = im.shape[:2]
    hsv = np.asarray(Image.fromarray(im[..., :3].clip(0, 255).astype(np.uint8)).convert("HSV")).astype(np.float32)
    pm = (hsv[..., 0] >= 25) & (hsv[..., 0] <= 57) & (hsv[..., 1] > 77) & (hsv[..., 2] > 77) & (im[..., 3] > 128)
    pm = ndimage.binary_opening(pm, iterations=1)
    y0, y1 = spec["rows"]
    ys = np.arange(y0, y1)
    sl, sr = np.full(len(ys), np.nan), np.full(len(ys), np.nan)
    for i, y in enumerate(ys):
        xs = np.nonzero(pm[y, 400:860])[0] + 400
        if len(xs) and xs[-1] - xs[0] > 30:
            sl[i], sr[i] = xs[0], xs[-1]
    ok = ~np.isnan(sl)
    sl = ndimage.gaussian_filter1d(ndimage.median_filter(np.interp(ys, ys[ok], sl[ok]), 9), 3)
    sr = ndimage.gaussian_filter1d(ndimage.median_filter(np.interp(ys, ys[ok], sr[ok]), 9), 3)
    ly, lx = zip(*spec["left"])
    ry_, rx = zip(*spec["right"])
    tl = np.interp(ys, ly, lx) - spec["pipe"]
    tr = np.interp(ys, ry_, rx) + spec["pipe"]
    f = spec["fade"]
    wgt = np.clip(np.minimum(ys - y0, y1 - 1 - ys) / f, 0, 1)
    out = im.copy()
    xg = np.arange(w, dtype=np.float32)
    for i, y in enumerate(ys):
        ax = np.nonzero(im[y, :, 3] > 0)[0]
        if not len(ax) or wgt[i] == 0:
            continue
        ol, orr = sl[i] + (tl[i] - sl[i]) * wgt[i], sr[i] + (tr[i] - sr[i]) * wgt[i]
        src = np.interp(xg, [0, ax[0], ol, orr, ax[-1], w - 1], [0, ax[0], sl[i], sr[i], ax[-1], w - 1])
        for c in range(4):
            out[y, :, c] = np.interp(src, xg, im[y, :, c])
    print(f"arch_fit rows {y0}-{y1}: piping moved by L {np.round((tl - sl)[::40]).astype(int).tolist()} "
          f"R {np.round((tr - sr)[::40]).astype(int).tolist()} (every 40 rows)")
    return out


def remap_y(im: np.ndarray, knots: list) -> np.ndarray:
    """Resample rows: output row y takes source row np.interp(y, output knots, source knots), paint and alpha."""
    h, w = im.shape[:2]
    oy, sy = zip(*([(0, 0)] + list(knots) + [(h - 1, h - 1)]))   # identity outside the knots
    src = np.interp(np.arange(h, dtype=np.float32), oy, sy)
    yy, xx = np.meshgrid(src, np.arange(w, dtype=np.float32), indexing="ij")
    return np.stack([ndimage.map_coordinates(im[..., c], [yy, xx], order=1, mode="nearest") for c in range(4)], 2)


def warp(im: np.ndarray, M: np.ndarray) -> np.ndarray:
    """Sample the return at p + d(p): what sits at p + d in the return lands on the base's p."""
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx = xx + M[0, 0] * xx + M[1, 0] * yy + M[2, 0]
    sy = yy + M[0, 1] * xx + M[1, 1] * yy + M[2, 1]
    a = im[..., 3:4] / 255
    pm = np.concatenate([im[..., :3] * a, im[..., 3:4]], axis=2)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [sy, sx], order=1, mode="constant") for c in range(4)], 2)
    na = np.maximum(out[..., 3:4] / 255, 1e-3)
    out[..., :3] = np.where(out[..., 3:4] > 0.5, np.clip(out[..., :3] / na, 0, 255), 0)
    return out


def fix(fam: str, tier: str, force: bool) -> None:
    base = FAMS[fam][0]
    d = head_dir(fam, tier)
    raw = d / "raw/preconform/01_front.png"
    keep = d / "raw/preconform_unregistered/01_front.png"
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():     # a fresh Codex return, never finished: its selected view is the raw return
        raw.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d / "01_front.png", raw)
    if not keep.exists():
        shutil.copy2(raw, keep)
    src = Image.open(keep).convert("RGBA")
    before = landmarks(fam, keep)
    worst = max(np.hypot(dx, dy) for dx, dy, _ in before.values())
    if worst <= LIMIT and not force:
        print(f"{fam} {tier}: within {LIMIT:g} px ({before}); not registered")
        shutil.copy2(keep, raw)
        return
    ba = np.asarray(Image.open(HB / base / "01_front.png").convert("RGBA"))[..., 3]
    marks = [(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), before[k][:2], before[k][2]) for k, b in BOXES[base].items()]
    if (fam, tier) in NO_AFFINE:
        M, n, k = alpha_fit(np.asarray(src)[..., 3] >= 128, ba >= 128), 0, 0
    else:
        M, n, k = fit_affine(edges(Image.open(HB / base / "01_front.png")), edges(src), ba, marks)
    out = warp(np.asarray(src).astype(np.float32), M)
    for (px, py), (dx, dy), sig in LOCAL.get((fam, tier), []):
        out = local(out, px, py, dx, dy, sig)
    if (fam, tier) in REMAP_Y:
        out = remap_y(out, REMAP_Y[(fam, tier)])
    if (fam, tier) in ARCH:
        out = arch_fit(out, ARCH[(fam, tier)])
    Image.fromarray(out.round().astype(np.uint8)).save(raw)
    after = landmarks(fam, raw)
    print(f"{fam} {tier}: affine from {k}/{n} blocks dx=({M[0,0]:+.4f}x {M[1,0]:+.4f}y {M[2,0]:+.1f}) "
          f"dy=({M[0,1]:+.4f}x {M[1,1]:+.4f}y {M[2,1]:+.1f}); before {before}; after {after}")


def grid(base: str) -> None:
    im = Image.open(HB / base / "01_front.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    dr = ImageDraw.Draw(bg)
    for v in range(0, 1254, 50):
        col = (255, 0, 0, 255) if v % 100 == 0 else (255, 255, 0, 160)
        dr.line([(v, 0), (v, 1253)], fill=col, width=1)
        dr.line([(0, v), (1253, v)], fill=col, width=1)
        if v % 100 == 0:
            dr.text((v + 2, 2), str(v), fill=(255, 0, 0, 255))
            dr.text((2, v + 2), str(v), fill=(255, 0, 0, 255))
    out = C / f"rise_of_baa/work_m1/grid_{base}.png"
    bg.save(out)
    print(out)


def main() -> None:
    mode = sys.argv[1]
    if mode == "grid":
        grid(sys.argv[2])
    elif mode == "check":
        for fam in sys.argv[2:]:
            for t in FAMS[fam][1]:
                v = head_dir(fam, t) / "01_front.png"
                lm = landmarks(fam, v)
                worst = max(np.hypot(dx, dy) for dx, dy, _ in lm.values())
                print(f"{fam} {t}: " + "; ".join(f"{k} dx {dx:+d} dy {dy:+d} (corr {c})" for k, (dx, dy, c) in lm.items())
                      + f"  -> {'OK' if worst <= LIMIT else 'FIX'} (worst {worst:.0f} px)")
    elif mode == "fix":
        fam = sys.argv[2]
        tiers = FAMS[fam][1] if sys.argv[3] == "all" else [sys.argv[3]]
        for t in tiers:
            fix(fam, t, "--force" in sys.argv)
        # the conform keeps registered fronts as placed (no alpha re-fit, which would move the paint again)
        direct = [f"{t}/01_front" for t in FAMS[fam][1]
                  if (head_dir(fam, t) / "raw/preconform_unregistered/01_front.png").exists()]
        subprocess.run(["python3", str(S / "l1_head15_finish.py"), fam, *direct], check=True)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
