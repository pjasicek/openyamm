#!/usr/bin/env python3
"""Lane L1, 2026-12-10, coordinator review of rob_cerberus:

1. 01_front: conform_to_base.py (alpha = base 01 alpha; the base-horn pixels the master leaves empty are filled from
   the master's own nearest pixels, its dark grey-brown horn). Horn-band IoU (rows from the silhouette top to the
   bottom of the base horns' band, 0.22 of the base silhouette height) before and after; a full-size crop sheet of the
   horns with the base outline (red) over the master, before | after, in raw/horn_conform_01.png.
2. 02_back: a gentle luminance grade toward 00's near-black: the luminance histogram of 02's body is matched to 00's
   body (the opaque pixels below 0.5 luminance in both, so eyes, teeth and claw highlights are left as they are), RGB scaled
   by the luminance ratio (hue kept). Source in raw/pregrade/02_back.png; changed % = opaque pixels whose luminance
   moved by more than 2/255.
Records go to outline_fit.json (conform) and raw/cerberus_fix.json.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
S = C / "rise_of_baa/scripts"
M = C / "rob_cerberus_claude/references_hd"
B = C / "hh_hound_claude/references_hd"
HORN_BAND = 0.22


def rgba(p: Path) -> np.ndarray:
    return np.array(Image.open(p).convert("RGBA"))


def lum(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def horn_rows(b: np.ndarray):
    rows = np.where(b.any(axis=1))[0]
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    return top, top + int(HORN_BAND * (bottom - top))


def band_iou(m: np.ndarray, b: np.ndarray, r0: int, r1: int) -> float:
    m, b = m[r0:r1], b[r0:r1]
    return float((m & b).sum() / (m | b).sum())


def outline_over(img: np.ndarray, b: np.ndarray) -> np.ndarray:
    al = img[..., 3:4].astype(np.float32) / 255
    vis = (img[..., :3] * al + 150 * (1 - al)).astype(np.uint8)
    edge = b & ~ndimage.binary_erosion(b)
    edge = ndimage.binary_dilation(edge)
    vis[edge] = [255, 30, 30]
    return vis


def main() -> int:
    rec = {}
    base01 = rgba(B / "01_front.png")
    b = base01[..., 3] >= 128
    r0, r1 = horn_rows(b)
    pre_path = M / "raw/preconform/01_front.png"
    before = rgba(pre_path if pre_path.exists() else M / "01_front.png")
    iou_before = band_iou(before[..., 3] >= 128, b, r0, r1)
    subprocess.run(["python3", S / "conform_to_base.py", "--masters", M, "--base", B, "--views", "01_front.png",
                    "--note", "01_front.png=horns conformed to the base horns (reviewers: both long horns flared "
                    "20-35 px outside); empty base-horn pixels filled from the master's own horn colour"], check=True)
    after = rgba(M / "01_front.png")
    iou_after = band_iou(after[..., 3] >= 128, b, r0, r1)
    conf = json.loads((M / "outline_fit.json").read_text())
    c01 = next(v for v in conf["views"] if v["view"] == "01_front.png")["conform"]
    rec["01_front"] = {"horn_band_rows": [r0, r1], "horn_band_iou_before": round(iou_before, 4),
                       "horn_band_iou_after": round(iou_after, 4), "added_pct": c01["added_pct"],
                       "dropped_pct": c01["dropped_pct"], "changed_pct": round(c01["added_pct"] + c01["dropped_pct"], 2)}
    # crop of the horns at full size: base outline over master, before | after
    cols = np.where(b[r0:r1].any(axis=0))[0]
    x0, x1 = max(0, int(cols[0]) - 40), min(b.shape[1], int(cols[-1]) + 41)
    y0, y1 = max(0, r0 - 40), r1 + 20
    tiles = [outline_over(before, b)[y0:y1, x0:x1], outline_over(after, b)[y0:y1, x0:x1]]
    sheet = np.concatenate([tiles[0], np.full((y1 - y0, 8, 3), 60, np.uint8), tiles[1]], axis=1)
    Image.fromarray(sheet).save(M / "raw/horn_conform_01.png")

    # 02_back grade toward 00's luminance
    pre2 = M / "raw/pregrade/02_back.png"
    pre2.parent.mkdir(parents=True, exist_ok=True)
    if not pre2.exists():
        Image.open(M / "02_back.png").save(pre2)
    src = rgba(pre2)
    ref = rgba(M / "00_three_quarter.png")
    rl = lum(ref[..., :3].astype(np.float32))
    ref_body = (ref[..., 3] >= 128) & (rl < 128)
    sl = lum(src[..., :3].astype(np.float32))
    opaque = src[..., 3] >= 128
    body = opaque & (sl < 128)
    sv = np.sort(sl[body])
    rv = np.sort(rl[ref_body])
    q = np.searchsorted(sv, sl[body], side="right") / len(sv)
    target = np.interp(q, np.linspace(0, 1, len(rv)), rv)
    new_l = sl.copy()
    new_l[body] = target
    ratio = np.where(sl > 1, new_l / np.maximum(sl, 1), 1.0)
    out = src.astype(np.float32)
    out[..., :3] = np.clip(out[..., :3] * ratio[..., None], 0, 255)
    out[src[..., 3] == 0, :3] = 0
    out = out.astype(np.uint8)
    tmp = M / "02_back.tmp.png"
    Image.fromarray(out, "RGBA").save(tmp)
    os.replace(tmp, M / "02_back.png")
    moved = np.abs(lum(out[..., :3].astype(np.float32)) - sl) > 2
    rec["02_back"] = {"source": "raw/pregrade/02_back.png", "changed_pct": round(100 * float((moved & opaque).sum()) / opaque.sum(), 2),
                      "mean_lum_before": round(float(sl[body].mean()), 1),
                      "mean_lum_after": round(float(lum(out[..., :3].astype(np.float32))[body].mean()), 1),
                      "mean_lum_00_body": round(float(rl[ref_body].mean()), 1),
                      "method": "luminance histogram match of 02 opaque pixels below 0.5 luminance to 00s opaque pixels below 0.5 "
                                "luminance (excludes eyes, mouth, claws highlights); RGB scaled by the ratio"}
    (M / "raw/cerberus_fix.json").write_text(json.dumps(rec, indent=2) + "\n")
    print(json.dumps(rec, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
