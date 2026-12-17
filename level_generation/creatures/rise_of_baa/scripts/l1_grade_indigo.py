#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (winged priest tier C, review round 2 fix 2): grade the purple robe, sleeve and cape cloth of
the given views to the indigo of the back view's cape (Maestro's Ritualist is ~RGB 33,26,81 on every side), so all
views share one hue.

Target: the mean hue, saturation and value of the reference view's cape pixels (hue 225-265 deg, saturation > 0.3,
below the given row). Cloth pixels: hue 245-315 deg and saturation > 0.2 (gold, skin, the white scallops and the
indigo banners stay out: gold is hue ~45, the banners are already in the target range). Per view, the cloth's mean
hue moves to the target's, and its saturation and value are scaled by the ratio of means; the weight ramps over
245-255 and 300-315 deg so no edge forms. Each view's source is kept in raw/pregrade/<view> on the first run and
every run grades from it, so re-runs repeat exactly.

    l1_grade_indigo.py <reference view png> <below row> <view png> ... [--fresh]
"""
import colorsys  # noqa: F401  (documentation: HSV as in colorsys)
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def hsv(rgb: np.ndarray) -> tuple:
    f = rgb.astype(np.float32) / 255
    mx, mn = f.max(axis=2), f.min(axis=2)
    d = mx - mn
    h = np.zeros_like(mx)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    nz = d > 1e-6
    hr = nz & (mx == r)
    hg = nz & (mx == g) & ~hr
    hb = nz & ~hr & ~hg
    h[hr] = ((g - b)[hr] / d[hr]) % 6
    h[hg] = (b - r)[hg] / d[hg] + 2
    h[hb] = (r - g)[hb] / d[hb] + 4
    h = h * 60
    s = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


def rgb_of(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    h = (h % 360) / 60
    i = np.floor(h).astype(int) % 6
    f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    sel = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]
    out = np.zeros(h.shape + (3,), np.float32)
    for k, (r, g, b) in enumerate(sel):
        m = i == k
        out[m] = np.stack([r[m], g[m], b[m]], axis=-1)
    return (out * 255).clip(0, 255)


def main() -> int:
    fresh = "--fresh" in sys.argv  # the view was just rewritten (a conform): grade it, not the old pregrade copy
    args = [x for x in sys.argv[1:] if x != "--fresh"]
    ref, below, views = Path(args[0]), int(args[1]), [Path(p) for p in args[2:]]
    r = np.array(Image.open(ref).convert("RGBA"))
    h, s, v = hsv(r[..., :3])
    sel = (r[..., 3] > 200) & (h > 225) & (h < 265) & (s > 0.3)
    sel[:below] = False
    th, ts, tv = float(h[sel].mean()), float(s[sel].mean()), float(v[sel].mean())
    print(f"target from {ref.name}: hue {th:.1f} sat {ts:.3f} val {tv:.3f} ({int(sel.sum())} px)")
    records = {}
    for p in views:
        pre = p.parent / "raw" / "pregrade" / p.name
        pre.parent.mkdir(parents=True, exist_ok=True)
        if fresh or not pre.exists():
            shutil.copy2(p, pre)
        im = np.array(Image.open(pre).convert("RGBA"))
        h, s, v = hsv(im[..., :3])
        w = np.clip((h - 245) / 10, 0, 1) * np.clip((315 - h) / 15, 0, 1) * np.clip((s - 0.2) / 0.1, 0, 1)
        w *= im[..., 3] > 0
        cloth = w > 0.5
        mh, ms, mv = float(h[cloth].mean()), float(s[cloth].mean()), float(v[cloth].mean())
        nh = h + w * (th - mh)
        ns = np.clip(s * (1 + w * (ts / ms - 1)), 0, 1)
        nv = np.clip(v * (1 + w * (tv / mv - 1)), 0, 1)
        out = im.copy()
        out[..., :3] = rgb_of(nh, ns, nv).astype(np.uint8)
        Image.fromarray(out, "RGBA").save(p)
        records[p.name] = {"cloth_px": int(cloth.sum()), "mean_before": [round(mh, 1), round(ms, 3), round(mv, 3)],
                           "target": [round(th, 1), round(ts, 3), round(tv, 3)], "source": f"raw/pregrade/{p.name}"}
        print(f"{p.name}: cloth {int(cloth.sum())} px, hue {mh:.1f} -> {th:.1f}, sat {ms:.3f} -> {ts:.3f}, "
              f"val {mv:.3f} -> {tv:.3f}")
    rec_path = views[0].parent / "grade_indigo.json"
    rec = json.loads(rec_path.read_text()) if rec_path.exists() else {}
    rec.update(records)
    rec_path.write_text(json.dumps(rec, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
