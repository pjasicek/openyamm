#!/usr/bin/env python3
"""Outline fit of R (retexture) and V (variant) masters against the base masters (lane L1 gate, 2026-12-10).

A retexture master is projected as paint onto the base mesh, so its silhouette must sit on the base master's
silhouette of the same view, on the same canvas. Per view this reports:

- IoU of the alpha masks (alpha >= 128); the gate needs >= 0.95 per view (no view below it is selected);
- per height band of the base figure (head, shoulders/arms, waist/hem, legs, feet), the largest OUTWARD deviation
  (master pixels outside the base mask: distance in px to the nearest base pixel) and the largest INWARD deviation
  (base pixels the master leaves empty: distance to the nearest master pixel).

Coordinator rule (2026-12-10): the generated figures are often drawn 10-20 % larger and lower than the base. With
--apply, ONE uniform scale s and offset (dx, dy) per view (x' = s*x + dx) is fitted for the best IoU against the base
master and applied to the saved master as a pure premultiplied resample; the original is kept as
raw/prefit/<view>, and the transform plus IoU before/after go to outline_fit.json. Then the IoU gate applies.

--kind v (a variant that adds parts the base lacks, e.g. wings): the fit and the gated IoU use only the base
figure's rows from --v-from (fraction of its height, default 0.45) down to the feet; the full IoU is reported too.

    outline_fit.py --masters <dir> --base <dir> [--kind r|v] [--apply] [--views 01_front.png ...]
                   [--json out.json] [--overlay out.png]

The overlay shows both masks per view: grey both, red base only (master too small there), blue master only (paint
outside the mesh).
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]
BANDS = [("head", 0.0, 0.16), ("shoulders_arms", 0.16, 0.45), ("waist_hem", 0.45, 0.62), ("legs", 0.62, 0.88),
         ("feet", 0.88, 1.0)]
IOU_MIN = 0.95


def mask(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA").getchannel("A")) >= 128


def row_window(b: np.ndarray, v_from: float):
    rows = np.where(b.any(axis=1))[0]
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    return top + round((bottom - top) * v_from), b.shape[0]


def iou(m: np.ndarray, b: np.ndarray, rows=None) -> float:
    if rows is not None:
        m = m[rows[0]:rows[1]]
        b = b[rows[0]:rows[1]]
    union = (m | b).sum()
    return float((m & b).sum() / union) if union else 0.0


def warp(m: np.ndarray, s: float, dx: float, dy: float) -> np.ndarray:
    """Mask resampled by x' = s*x + dx, y' = s*y + dy on the same canvas."""
    return ndimage.affine_transform(m.astype(np.float32), [1 / s, 1 / s], offset=[-dy / s, -dx / s], order=1,
                                    output_shape=m.shape) >= 0.5


def bbox(m: np.ndarray):
    ys = np.where(m.any(axis=1))[0]
    xs = np.where(m.any(axis=0))[0]
    return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1


def fit_transform(m: np.ndarray, b: np.ndarray, rows=None):
    """Best uniform scale + offset of mask m onto mask b (coarse at 1/4 resolution, refined at 1/2)."""
    mx0, my0, mx1, my1 = bbox(m)
    bx0, by0, bx1, by1 = bbox(b)
    if rows is None:
        s0 = (by1 - by0) / (my1 - my0)
        s_range = np.arange(s0 - 0.08, s0 + 0.081, 0.01)
    else:
        s_range = np.arange(0.70, 1.121, 0.01)

    def anchor(s):
        # bottoms aligned (feet on the same line), horizontal centres aligned
        return (bx0 + bx1) / 2 - s * (mx0 + mx1) / 2, by1 - s * my1

    def search(f, scales, spread, step):
        mf = m[::f, ::f]
        bf = b[::f, ::f]
        rf = None if rows is None else (rows[0] // f, rows[1] // f)
        best = (-1.0, 1.0, 0.0, 0.0)
        for s in scales:
            ax, ay = anchor(s) if spread[2] is None else spread[2](s)
            for ddx in np.arange(-spread[0], spread[0] + 0.1, step):
                for ddy in np.arange(-spread[1], spread[1] + 0.1, step):
                    dx, dy = ax + ddx, ay + ddy
                    score = iou(warp(mf, s, dx / f, dy / f), bf, rf)
                    if score > best[0]:
                        best = (score, s, dx, dy)
        return best

    coarse = search(4, s_range, (24, 24, None), 8)
    _, s1, dx1, dy1 = coarse
    ax1, ay1 = anchor(s1)
    ex, ey = dx1 - ax1, dy1 - ay1  # the coarse offset relative to the bottom-centre anchor, kept for nearby scales

    def near(s):
        ax, ay = anchor(s)
        return ax + ex, ay + ey

    fine = search(2, np.arange(s1 - 0.01, s1 + 0.0101, 0.0025), (6, 6, near), 2)
    return fine[1], fine[2], fine[3]


def apply_image(path: Path, s: float, dx: float, dy: float) -> Image.Image:
    im = Image.open(path).convert("RGBA").convert("RGBa")
    W, H = im.size
    out = im.transform((W, H), Image.AFFINE, (1 / s, 0, -dx / s, 0, 1 / s, -dy / s), resample=Image.BICUBIC)
    out = out.convert("RGBA")
    a = np.array(out)
    a[a[..., 3] == 0, :3] = 0
    return Image.fromarray(a, "RGBA")


def bands_of(m: np.ndarray, b: np.ndarray) -> dict:
    dist_to_base = ndimage.distance_transform_edt(~b)
    dist_to_master = ndimage.distance_transform_edt(~m)
    rows = np.where(b.any(axis=1))[0]
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    bands = {}
    for name, f0, f1 in BANDS:
        y0 = 0 if name == "head" else top + round((bottom - top) * f0)
        y1 = m.shape[0] if name == "feet" else top + round((bottom - top) * f1)
        out = (m & ~b)[y0:y1]
        inn = (b & ~m)[y0:y1]
        bands[name] = {
            "out_px": round(float(dist_to_base[y0:y1][out].max()) if out.any() else 0.0, 1),
            "in_px": round(float(dist_to_master[y0:y1][inn].max()) if inn.any() else 0.0, 1),
        }
    return bands


def fit_view(master: Path, base: Path, kind: str = "r", v_from: float = 0.45, transform=None) -> dict:
    m = mask(master)
    b = mask(base)
    if m.shape != b.shape:
        return {"view": master.name, "error": f"canvas {m.shape[::-1]} != base {b.shape[::-1]}", "pass": False}
    rows = row_window(b, v_from) if kind == "v" else None
    r = {"view": master.name, "kind": kind, "iou_full": round(iou(m, b), 4)}
    r["iou"] = round(iou(m, b, rows), 4)
    if rows is not None:
        r["rows"] = list(rows)
    if transform:
        r["transform"] = transform
    # the retexture views 01-04 are gated; 00 (not projected for R and V) is reported only
    r["gated"] = master.name != "00_three_quarter.png"
    r["pass"] = r["iou"] >= IOU_MIN
    r["bands"] = bands_of(m, b)
    return r


def overlay(master: Path, base: Path) -> Image.Image:
    m = mask(master)
    b = mask(base)
    img = np.full(m.shape + (3,), 255, np.uint8)
    img[m & b] = (150, 150, 150)
    img[b & ~m] = (220, 30, 30)
    img[m & ~b] = (30, 60, 230)
    return Image.fromarray(img, "RGB")


def load_record(masters: Path) -> dict:
    p = masters / "outline_fit.json"
    return json.loads(p.read_text()) if p.exists() else {}


def run(masters: Path, base: Path, kind: str = None, v_from: float = None) -> list:
    rec = load_record(masters)
    kind = kind or rec.get("kind", "r")
    v_from = v_from if v_from is not None else rec.get("v_from", 0.45)
    tf = {v["view"]: v.get("transform") for v in rec.get("views", [])}
    results = []
    for v in VIEWS:
        if (masters / v).exists() and (base / v).exists():
            results.append(fit_view(masters / v, base / v, kind, v_from, tf.get(v)))
    return results


def short(r: dict) -> str:
    if "error" in r:
        return r["error"]
    worst = max(r["bands"].items(), key=lambda kv: kv[1]["out_px"])
    t = r.get("transform")
    ts = f" fit s{t['scale']:.3f}" if t else ""
    full = f" (full {r['iou_full']:.3f})" if r.get("kind") == "v" else ""
    return f"IoU {r['iou']:.3f}{full} {('ok' if r['pass'] else 'FAIL') if r.get('gated', True) else '(not gated)'}{ts}; out {worst[1]['out_px']:.0f}px {worst[0]}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--kind", choices=["r", "v"], default="r")
    ap.add_argument("--v-from", type=float, default=0.45)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--views", nargs="*")
    ap.add_argument("--json")
    ap.add_argument("--overlay")
    args = ap.parse_args()
    masters, base = Path(args.masters), Path(args.base)
    rec = load_record(masters)
    rec.update({"iou_min": IOU_MIN, "base": str(base), "kind": args.kind, "v_from": args.v_from})
    views = {v["view"]: v for v in rec.get("views", [])}
    if args.apply:
        prefit = masters / "raw" / "prefit"
        prefit.mkdir(parents=True, exist_ok=True)
        for v in args.views or VIEWS:
            if not ((masters / v).exists() and (base / v).exists()):
                continue
            keep = prefit / v
            src = masters / v
            if not keep.exists():
                Image.open(src).save(keep)
            m = mask(keep)
            b = mask(base / v)
            rows = row_window(b, args.v_from) if args.kind == "v" else None
            before = iou(m, b, rows)
            s, dx, dy = fit_transform(m, b, rows)
            out = apply_image(keep, s, dx, dy)
            tmp = src.with_suffix(".tmp.png")
            out.save(tmp)
            os.replace(tmp, src)
            t = {"scale": round(float(s), 4), "dx": round(float(dx), 1), "dy": round(float(dy), 1),
                 "iou_before": round(before, 4), "source": f"raw/prefit/{v}"}
            views[v] = {"view": v, "transform": t}
            print(f"{v}: fitted s {s:.4f} dx {dx:.1f} dy {dy:.1f}; IoU before {before:.3f}")
    rec["views"] = list(views.values())
    (masters / "outline_fit.json").write_text(json.dumps(rec, indent=2) + "\n")
    results = run(masters, base, args.kind, args.v_from)
    for r in results:
        print(f"{r['view']}: {short(r)}")
        for name, d in r.get("bands", {}).items():
            print(f"    {name:15s} out {d['out_px']:6.1f}  in {d['in_px']:6.1f}")
    # keep transforms and add the measured results
    for r in results:
        views.setdefault(r["view"], {"view": r["view"]}).update({k: r[k] for k in r if k != "view"})
    rec["views"] = list(views.values())
    (masters / "outline_fit.json").write_text(json.dumps(rec, indent=2) + "\n")
    if args.json:
        Path(args.json).write_text(json.dumps(rec, indent=2) + "\n")
    if args.overlay:
        tiles = [overlay(masters / r["view"], base / r["view"]) for r in results if "error" not in r]
        sheet = Image.new("RGB", (sum(t.width for t in tiles), max(t.height for t in tiles)), (255, 255, 255))
        x = 0
        for t in tiles:
            sheet.paste(t, (x, 0))
            x += t.width
        sheet = sheet.resize((sheet.width // 3, sheet.height // 3), Image.LANCZOS)
        sheet.save(args.overlay)
        print(f"wrote {args.overlay}")
    return 0 if all(r.get("pass") or not r.get("gated", True) for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
