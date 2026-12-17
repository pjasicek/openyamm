#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (item 15): finish the per-tier head masters of a family: conform each view to the base head
view's outline and gate.

Per tier and view: the raw alpha IoU (threshold 128) against the base head view; then, if it is at least 0.90, the
alpha becomes the base's alpha exactly, and the pixels the base covers that the return left transparent take the
colour of the nearest opaque return pixel (the return is kept as raw/preconform/<view>; re-runs start from it). A view
under 0.90 is left alone and flagged (misplaced paint would land on the wrong place of the mesh). RGB under alpha 0
is zeroed. Holes (alpha_holes.py), then one sheet: the base row, then each tier, plus the tier's body-master head crop.

    l1_head15_finish.py outlaw|troglodyte|ancient_vampire     (item 15)
    l1_head15_finish.py servant|devotee|prophet|recruit|crossbowman   (item 17: bases from l1_head17_prep.py)
    l1_head15_finish.py witch | succubus   (items 18, 21: the model's own head renders)
    Optional "<tier>/<view>" arguments (e.g. ./02_back): conform those views as placed, without the IoU floor.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
BASES = {
    "outlaw": (C / "mm6_thf_rebuild_claude/references_head", ["00_front", "03_back", "02_left", "04_right"]),
    "troglodyte": (C / "mm9_troglodyte_claude/references_head",
                   ["01_front_clean", "03_back_clean", "02_left_clean", "04_right_clean"]),
    "ancient_vampire": (C / "mm9_nosferatu_claude/references_head",
                        ["b_01_front_clean", "b_02_back_clean", "b_03_left_clean", "b_04_right_clean"]),
}
VIEWS = ["01_front", "02_back", "03_left", "04_right"]
HB = C / "rise_of_baa/work_l1/head_bases"
for fam, base in (("servant", "mm7_m274_claude"), ("devotee", "mm6_sor1_codex"), ("prophet", "mm7_m174_claude"),
                  ("recruit", "mm7_m226_claude"), ("crossbowman", "mm7_m154_claude")):
    BASES[fam] = (HB / base, VIEWS)
TIERS = {"outlaw": [".", "tier_b", "tier_c"], "troglodyte": [".", "tier_b", "tier_c"], "ancient_vampire": ["."],
         "servant": ["."], "devotee": ["."], "prophet": ["."], "recruit": [".", "tier_b", "tier_c"],
         "crossbowman": [".", "tier_b", "tier_c"], "witch": [".", "tier_b"], "succubus": ["."]}
BASES["witch"] = (C / "rob_witch_claude/references_hd/head/base_views", VIEWS)    # item 18: the model's own head renders
BASES["succubus"] = (C / "rob_succubus_claude/references_hd/head/base_views", VIEWS)  # item 21: same, horns removed
# T2R lane M1 (2026-12-12): base head views from m1_head_bases.py
ABC = [".", "tier_b", "tier_c"]
for fam, base, tiers in (("corrupted_angel", "mm7_m150_v2", ["."]), ("titan", "mm7_m414_claude", ABC),
                         ("ghoul", "mm7_m470_claude", ABC), ("harpy", "mm7_m262_claude", ABC),
                         ("djinn", "mm6_djn_claude", ABC), ("skeleton", "mm7_m398_claude", ABC),
                         ("zombie", "mm7_m438_claude", ["tier_a", "tier_b"]), ("monk", "rob_monk_hood", [".", "tier_c"])):
    BASES[fam] = (HB / base, VIEWS)
    TIERS[fam] = tiers


def shifted(im: np.ndarray, s: float, dx: float, dy: float, cx: float, cy: float) -> np.ndarray:
    """The image scaled by s about (cx, cy), then moved by (dx, dy), on the same canvas."""
    h, w = im.shape[:2]
    a, b = 1 / s, cx - (cx + dx) / s
    c, d = 1 / s, cy - (cy + dy) / s
    pil = Image.fromarray(im).transform((w, h), Image.AFFINE, (a, 0, b, 0, c, d), resample=Image.BICUBIC)
    return np.asarray(pil).copy()


def align(im: np.ndarray, bm: np.ndarray):
    """A return drawn at another scale or place (a view Codex re-framed): the uniform scale and move that best match
    its alpha to the base's: start from the area ratio and the centroids, then a small grid search on IoU."""
    m = im[..., 3] >= 128
    ys, xs = np.nonzero(m)
    by, bx = np.nonzero(bm)
    cx, cy = xs.mean(), ys.mean()
    s0 = np.sqrt(bm.sum() / max(m.sum(), 1))
    d0x, d0y = bx.mean() - cx, by.mean() - cy
    im4, b4 = np.ascontiguousarray(im[::4, ::4]), bm[::4, ::4]
    best = (-1.0, s0, d0x, d0y)
    for s in s0 * np.linspace(0.96, 1.04, 9):
        for ddx in range(-16, 17, 4):
            for ddy in range(-16, 17, 4):
                t = shifted(im4, s, (d0x + ddx) / 4, (d0y + ddy) / 4, cx / 4, cy / 4)[..., 3] >= 128
                iou = (t & b4).sum() / max((t | b4).sum(), 1)
                if iou > best[0]:
                    best = (iou, s, d0x + ddx, d0y + ddy)
    _, s, dx, dy = best
    return shifted(im, s, dx, dy, cx, cy), f"scale {s:.3f}, move {dx:+.0f},{dy:+.0f} px"


def conform(view: Path, base: Path, direct: bool = False) -> str:
    keep = view.parent / "raw/preconform" / view.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(view, keep)
    im = np.asarray(Image.open(keep).convert("RGBA")).copy()
    ba = np.asarray(Image.open(base).convert("RGBA"))[..., 3]
    if im.shape[:2] != ba.shape:
        return f"size {im.shape[1]}x{im.shape[0]} differs from the base: not conformed"
    m, bm = im[..., 3] >= 128, ba >= 128
    iou = (m & bm).sum() / max((m | bm).sum(), 1)
    note = ""
    if iou < 0.90 and not direct:
        im, fit = align(im, bm)
        m = im[..., 3] >= 128
        iou2 = (m & bm).sum() / max((m | bm).sum(), 1)
        if iou2 < 0.93:
            return f"raw IoU {iou:.3f}, aligned {iou2:.3f} < 0.93: NOT conformed (misplaced)"
        note = f" -> aligned ({fit}) {iou2:.3f}"
    _, idx = ndimage.distance_transform_edt(~m, return_indices=True)
    fill = (ba > 0) & ~m
    im[fill, :3] = im[idx[0][fill], idx[1][fill], :3]
    im[..., 3] = ba
    im[ba == 0, :3] = 0
    Image.fromarray(im).save(view)
    tot = max(bm.sum(), 1)
    return (f"raw IoU {iou:.3f}{note}; conformed: added {100 * (bm & ~m).sum() / tot:.2f} % "
            f"dropped {100 * (m & ~bm).sum() / tot:.2f} % of the base outline")


def main() -> None:
    fam = sys.argv[1]
    direct = set(sys.argv[2:])    # "<tier>/<view>" conformed as placed (a part outside the head, e.g. cut rays, lowers the IoU)
    gdir, gviews = BASES[fam]
    root = C / f"rob_{fam}_claude/references_hd"
    rows = [("base " + gdir.parent.name, [gdir / f"{g}.png" for g in gviews], None)]
    for t in TIERS[fam]:
        d = root / "head" if t == "." else root / "head" / t
        files = [d / f"{v}.png" for v in VIEWS]
        for v, g, f in zip(VIEWS, gviews, files):
            if os.environ.get("HEAD_SHEET_ONLY"):    # lane M1: rebuild the sheet after touch-ups, conform nothing
                continue
            print(f"{fam} {t} {v}: " + (conform(f, gdir / f"{g}.png", f"{t}/{v}" in direct) if f.exists() else "MISSING"))
        have = [str(f) for f in files if f.exists()]
        holes = subprocess.run(["python3", str(S / "alpha_holes.py"), *have], capture_output=True, text=True).stdout
        for ln in holes.splitlines():
            if ln.startswith("/") and "holes>=50px 0" not in ln:
                print("  " + ln.replace(str(C) + "/", ""))
        rows.append((f"{fam} {t}", files, d / "raw/input_front_head.png"))
    tile = 300
    sheet = Image.new("RGBA", (5 * (tile + 6) + 6, len(rows) * (tile + 24)), (128, 128, 128, 255))
    dr = ImageDraw.Draw(sheet)
    for r, (name, files, ref) in enumerate(rows):
        y = r * (tile + 24)
        dr.text((6, y + 4), name + ("   (last: body master head crop)" if ref else ""), fill=(0, 0, 0, 255))
        for i, f in enumerate(files + ([ref] if ref else [])):
            if f.exists():
                im = Image.open(f).convert("RGBA")
                im.thumbnail((tile, tile), Image.LANCZOS)
                sheet.alpha_composite(im, (6 + i * (tile + 6), y + 20))
    out = root / "head/gate_sheet_tiers.png"
    sheet.save(out)
    print(out)


main()
