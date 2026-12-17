#!/usr/bin/env python3
"""Rise of Baa: conform a master's silhouette to its base master exactly (coordinator decisions, 2026-12-10).

For views that still fail the outline gate after the one corrective regeneration. Run it after outline_fit.py's
uniform fit. Per view:

- R (retexture): the master's alpha becomes the base master's alpha exactly. Master pixels outside the base
  silhouette are dropped; base-silhouette pixels the master leaves empty are filled (below).
- V (base body plus new parts, --v): the new parts are their own models, so they are masked out of the BODY view
  first. Part masks are drawn by Claude in the shape of the part: polygons (--part-poly "x,y;x,y;...[:mode]"; mode "not" subtracts the polygon from the other shapes) or
  boxes (--part-box x0,y0,x1,y1[,mode]), optionally narrowed by colour: "lowsat" (or "lowsatfill", which also takes the enclosed dark recesses) (saturation < 0.14, value > 0.3:
  steel) or "dark" (value < 0.42). The body behind the mask is filled like an R gap, from body pixels only. The
  unconformed view is kept as unconformed/<view> (the paint authority for the parts), the mask as
  raw/conform_part_mask_<view>.
- --paint-out "x,y;x,y;..." (repeatable): master paint inside the polygon is treated as a gap and filled from the
  surrounding paint (a base feature that must not show, e.g. a wound through a shirt).

Fill (second rule, after round-2 reviews: flat smooth fills left blobs, halos and ghost edges):
- The master's own outline rim (3 px) next to a filled gap is not kept as paint, so no second edge line remains
  inside the new outline.
- Gaps at most 4 px from paint take the nearest paint pixel.
- Wider gaps (more than 4 px from paint) are filled by texture copy: in 24 px cells, nearest cells first, each cell
  copies the master region whose 6 px surrounding ring matches the cell's ring best (offset search up to 96 px, so
  the same garment), then a smooth correction of the ring difference makes the seam vanish. Never a flat or blurred
  colour.
- Gaps whose content cannot be copied (deeper than 12 px, or deeper than 8 px and over 2500 px: a fist drawn in the
  wrong place, a cape behind a removed part) go to a Codex region edit instead: the tool writes
  raw/conform_gaps_<view> (those gaps in magenta) and raw/conform_codex_mask_<view>, so Claude can brief one, and
  --from-edit VIEW=PATH[@x,y;x,y;...] composites such an edit back (aligned by +-12 px) inside that mask only
  (and inside the polygon, if given: Codex extends no shape into a border band, it paints it as background, so
  an edit is used only for enclosed areas Claude names); the texture copy
  stays there until then (flagged).

--keep-poly "x,y;..." leaves a region as drawn, with the master's own alpha (a part of the base that the production
lane reshapes, e.g. the Apostle's bald head over the base hair). --keep-above F leaves the rows above fraction F of
the base silhouette height untouched (the Prophet's halo band).

The source of every conform is raw/preconform/<view> (written on the first run), so re-runs repeat exactly.
Records per view in outline_fit.json under "conform": area added and dropped in % of the base silhouette, the
largest dropped piece, the fill split (nearest, texture, fallback px) and flags (> 4 % added or dropped, or one
dropped piece > 0.3 % of the silhouette); Claude notes the features with --note.

    conform_to_base.py --masters DIR --base DIR --views 01_front.png ... [--v --part-poly "x,y;x,y;x,y[:dark]"]
                       [--paint-out "x,y;..."] [--keep-above 0.16] [--note 01_front.png="text"]
                       [--from-edit 01_front.png=PATH]
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outline_fit import BANDS  # noqa: E402

FLAG_PCT = 4.0
PIECE_PCT = 0.3
NEAR_PX = 4
RIM_PX = 3
CELL = 24
RING = 6
SEARCH = 96
CODEX_D = 12
CODEX_AREA = 2500
WARP_IN = 24
WARP_OUT = 8
WARP_FADE = 48


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def band_of(row: float, top: int, bottom: int) -> str:
    f = (row - top) / max(1, bottom - top)
    for name, f0, f1 in BANDS:
        if f0 <= f < f1:
            return name
    return BANDS[-1][0]


def push_pull(values: np.ndarray, known: np.ndarray) -> np.ndarray:
    """Membrane-like interpolation of float values (H, W, C) from the known pixels into the rest: weighted 2x2
    pyramid down, then each level's holes from the coarser level, upsampled and 3x3-smoothed."""
    levels = []
    c = values.astype(np.float32) * known[..., None]
    w = known.astype(np.float32)
    while min(w.shape) > 2:
        levels.append((c, w))
        h2, w2 = (w.shape[0] + 1) // 2 * 2, (w.shape[1] + 1) // 2 * 2
        cp = np.zeros((h2, w2, c.shape[2]), np.float32)
        wp = np.zeros((h2, w2), np.float32)
        cp[: c.shape[0], : c.shape[1]] = c
        wp[: w.shape[0], : w.shape[1]] = w
        c = cp.reshape(h2 // 2, 2, w2 // 2, 2, -1).sum(axis=(1, 3))
        w = wp.reshape(h2 // 2, 2, w2 // 2, 2).sum(axis=(1, 3))
    col = c / np.maximum(w, 1e-6)[..., None]
    for c_l, w_l in reversed(levels):
        up = np.repeat(np.repeat(col, 2, axis=0), 2, axis=1)[: w_l.shape[0], : w_l.shape[1]]
        up = ndimage.uniform_filter(up, size=(3, 3, 1))
        own = c_l / np.maximum(w_l, 1e-6)[..., None]
        a = np.clip(w_l, 0, 1)[..., None]
        col = own * a + up * (1 - a)
    return col


def texture_fill(rgb: np.ndarray, known: np.ndarray, todo: np.ndarray) -> tuple:
    """Fill the todo pixels by copying master texture (see the module doc). Returns (rgb, texture px, fallback px)."""
    out = rgb.astype(np.float32).copy()
    have = known.copy()
    H, W = todo.shape
    sat = [None]

    def rebuild(src_ok: np.ndarray) -> None:
        sat[0] = np.pad((~src_ok).astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)

    def clean(y0: int, x0: int, y1: int, x1: int) -> bool:
        s = sat[0]
        return s[y1, x1] - s[y0, x1] - s[y1, x0] + s[y0, x0] == 0

    rebuild(known)

    dist = ndimage.distance_transform_edt(~known)
    cells = {}
    ys, xs = np.where(todo)
    for y, x in zip(ys // CELL, xs // CELL):
        cells[(int(y), int(x))] = True
    order = []
    for cy, cx in cells:
        y0, x0 = cy * CELL, cx * CELL
        reg = todo[y0:y0 + CELL, x0:x0 + CELL]
        order.append((float(dist[y0:y0 + CELL, x0:x0 + CELL][reg].min()), cy, cx))
    order.sort()
    tex_px = 0
    fall_px = 0
    pending = [(cy, cx) for _, cy, cx in order]
    for _pass in range(4):
        # first pass: sources from the master's own paint only; later passes may also copy cells filled before
        search = SEARCH if _pass == 0 else 2 * SEARCH
        if _pass:
            rebuild(have)
        retry = []
        for cy, cx in pending:
            y0, x0 = cy * CELL, cx * CELL
            y1, x1 = min(H, y0 + CELL), min(W, x0 + CELL)
            Y0, X0, Y1, X1 = max(0, y0 - RING), max(0, x0 - RING), min(H, y1 + RING), min(W, x1 + RING)
            reg = np.zeros((Y1 - Y0, X1 - X0), bool)
            reg[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = todo[y0:y1, x0:x1] & ~have[y0:y1, x0:x1]
            if not reg.any():
                continue
            ring = ndimage.binary_dilation(reg, iterations=RING) & have[Y0:Y1, X0:X1] & ~reg
            if ring.sum() < 8:
                retry.append((cy, cx))
                continue
            ry, rx = np.where(reg)
            gy, gx = np.where(ring)
            ry, rx, gy, gx = ry + Y0, rx + X0, gy + Y0, gx + X0
            by0, bx0, by1, bx1 = min(ry.min(), gy.min()), min(rx.min(), gx.min()), max(ry.max(), gy.max()) + 1, \
                max(rx.max(), gx.max()) + 1
            target = out[gy, gx]
            best = None
            for step, centre, span in ((4 if search == SEARCH else 6, (0, 0), search), (1, None, 3)):
                if centre is None:
                    if best is None:
                        break
                    centre = best[1:]
                cands = [(centre[0] + dy, centre[1] + dx) for dy in range(-span, span + 1, step)
                         for dx in range(-span, span + 1, step)]
                for dy, dx in cands:
                    if dy == 0 and dx == 0:
                        continue
                    if by0 + dy < 0 or bx0 + dx < 0 or by1 + dy > H or bx1 + dx > W:
                        continue
                    if not clean(by0 + dy, bx0 + dx, by1 + dy, bx1 + dx):
                        continue
                    d = np.abs(out[gy + dy, gx + dx] - target).mean()
                    score = d + 0.04 * (dy * dy + dx * dx) ** 0.5
                    if best is None or score < best[0]:
                        best = (score, dy, dx)
            if best is None:
                retry.append((cy, cx))
                continue
            _, dy, dx = best
            diff = np.zeros((Y1 - Y0, X1 - X0, 3), np.float32)
            diff[gy - Y0, gx - X0] = target - out[gy + dy, gx + dx]
            corr = push_pull(diff, ring)
            out[ry, rx] = out[ry + dy, rx + dx] + corr[ry - Y0, rx - X0]
            have[ry, rx] = True
            tex_px += len(ry)
        pending = retry
        if not pending:
            break
    if pending:
        left = todo & ~have
        sm = push_pull(out, have)
        out[left] = sm[left]
        fall_px = int(left.sum())
    return np.clip(out, 0, 255).astype(np.uint8), tex_px, fall_px


def poly_mask(shape: tuple, spec: str) -> tuple:
    pts, _, mode = spec.partition(":")
    xy = [tuple(float(v) for v in p.split(",")) for p in pts.split(";") if p.strip()]
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(xy, fill=255)
    return np.array(im) > 0, mode


def part_mask(rgb: np.ndarray, m: np.ndarray, boxes: list, polys: list) -> np.ndarray:
    f = rgb.astype(np.float32) / 255
    mx, mn = f.max(axis=2), f.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    shapes = []
    for box in boxes:
        x0, y0, x1, y1 = (int(v) for v in box[:4])
        sel = np.zeros_like(m)
        sel[y0:y1, x0:x1] = True
        shapes.append((sel, box[4] if len(box) > 4 else ""))
    for p in polys:
        shapes.append(poly_mask(m.shape, p))
    part = np.zeros_like(m)
    for sel, mode in shapes:
        if mode == "not":
            continue
        box_sel = sel
        if mode in ("lowsat", "lowsatfill"):
            sel = sel & (sat < 0.14) & (mx > 0.3)
        elif mode == "dark":
            sel = sel & (mx < 0.42)
        if mode:
            sel = ndimage.binary_closing(ndimage.binary_opening(sel, iterations=1), iterations=3)
            if mode == "lowsatfill":  # the dark recesses of an ornament inside its bright metal
                sel = ndimage.binary_fill_holes(ndimage.binary_closing(sel, iterations=6)) & box_sel & (sat < 0.22)
            sel = ndimage.binary_dilation(sel, iterations=3)  # the part's dark outline rim
        part |= sel
    for sel, mode in shapes:
        if mode == "not":
            part &= ~sel
    return part & m


def warp_to_base(rgb: np.ndarray, outline: np.ndarray, body: np.ndarray, bmask: np.ndarray) -> tuple:
    """Elastic conform: move the drawing's own outline onto the base outline. Each base outline pixel is paired with
    the nearest pixel of the drawing's outline; the displacement (at most WARP_IN px where the base reaches further,
    WARP_OUT px where the drawing reaches further; larger gaps are left to the fill) is spread smoothly inward and
    fades to zero WARP_FADE px inside, so the interior paint stays as drawn and the drawn rim stroke becomes the new
    edge (no ghost edge, no smear). Returns (warped rgb, pixels that sample the drawn body, record)."""
    H, W = bmask.shape
    bedge = bmask & ~ndimage.binary_erosion(bmask)
    medge = outline & ~ndimage.binary_erosion(outline)
    _, idx = ndimage.distance_transform_edt(~medge, return_indices=True)
    ys, xs = np.where(bedge)
    dy = (idx[0][ys, xs] - ys).astype(np.float32)
    dx = (idx[1][ys, xs] - xs).astype(np.float32)
    mag = np.hypot(dy, dx)
    cap = np.where(outline[ys, xs], WARP_OUT, WARP_IN)
    ok = mag <= cap
    field = np.zeros((H, W, 2), np.float32)
    kn = np.zeros((H, W), bool)
    field[ys[ok], xs[ok], 0] = dy[ok]
    field[ys[ok], xs[ok], 1] = dx[ok]
    kn[ys, xs] = True
    kn |= bmask & (ndimage.distance_transform_edt(bmask) > WARP_FADE)
    f = push_pull(field, kn)
    f[~bmask] = 0
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    sy, sx = gy + f[..., 0], gx + f[..., 1]
    out = np.stack([ndimage.map_coordinates(rgb[..., c].astype(np.float32), [sy, sx], order=1, mode="nearest")
                    for c in range(3)], axis=-1)
    valid = ndimage.map_coordinates(body.astype(np.float32), [sy, sx], order=1, mode="constant") > 0.99
    moved = np.hypot(f[..., 0], f[..., 1])
    rec = {"edge_px_paired": int(ok.sum()), "edge_px_too_far": int((~ok).sum()),
           "max_shift_px": round(float(moved.max()), 1), "px_moved_over_1": int((moved > 1).sum())}
    return np.clip(out, 0, 255).astype(np.uint8), valid & bmask, rec


def align(view_rgb: np.ndarray, edit_rgb: np.ndarray, ctx: np.ndarray) -> tuple:
    """Integer shift (dy, dx) within +-12 px that best matches the edit to the view on the context pixels."""
    cy, cx = np.where(ctx)
    if len(cy) > 60000:
        sel = np.linspace(0, len(cy) - 1, 60000).astype(int)
        cy, cx = cy[sel], cx[sel]
    H, W = ctx.shape
    best = None
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            sy, sx = cy - dy, cx - dx
            ok = (sy >= 0) & (sy < H) & (sx >= 0) & (sx < W)
            err = float(np.abs(edit_rgb[sy[ok], sx[ok]] - view_rgb[cy[ok], cx[ok]]).mean())
            if best is None or err < best[0]:
                best = (err, dy, dx)
    err, dy, dx = best
    sh = np.zeros_like(edit_rgb)
    sh[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = \
        edit_rgb[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return sh, dy, dx, err


def conform(masters: Path, base: Path, view: str, v: bool, boxes: list, polys: list, outs: list, keep_above: float,
            note: str, edit: str, keeps: list, warp: bool = True) -> dict:
    src = masters / view
    pre = masters / "raw" / "preconform" / view
    pre.parent.mkdir(parents=True, exist_ok=True)
    if not pre.exists():
        Image.open(src).save(pre)
    img = load(pre)
    bimg = load(base / view)
    rgb, a = img[..., :3], img[..., 3]
    ba = bimg[..., 3]
    m = a >= 128
    b = ba >= 128
    rows = np.where(b.any(axis=1))[0]
    top, bottom = int(rows[0]), int(rows[-1]) + 1
    keep_rows = np.zeros_like(b)
    if keep_above:
        keep_rows[: top + int(keep_above * (bottom - top))] = True
    for p in keeps:
        keep_rows |= poly_mask(b.shape, p)[0]
    part = part_mask(rgb, m, boxes, polys) if (v and (boxes or polys)) else np.zeros_like(m)
    if v:
        unc = masters / "unconformed"
        unc.mkdir(exist_ok=True)
        Image.open(pre).save(unc / view)
        Image.fromarray((part * 255).astype(np.uint8)).save(masters / "raw" / f"conform_part_mask_{view}")
    painted_out = np.zeros_like(m)
    for p in outs:
        painted_out |= poly_mask(m.shape, p)[0]
    painted_out &= m
    body = m & ~part & ~painted_out
    orig_rgb = rgb
    warp_rec = {}
    if warp:
        rgb, valid, warp_rec = warp_to_base(rgb, m, body, b)
        known = valid & (ba > 0)
    else:
        # the master's own outline rim next to a gap it leaves in the base silhouette is not kept (no ghost edge)
        rim = m & ~ndimage.binary_erosion(m, iterations=RIM_PX)
        near_gap = ndimage.binary_dilation((ba > 0) & ~m, iterations=RIM_PX + 3)
        known = body & (ba > 0) & ~(rim & near_gap)
    todo = (ba >= 8) & ~known
    faint = (ba > 0) & (ba < 8) & ~known
    dist, idx = ndimage.distance_transform_edt(~known, return_indices=True)
    lab, n = ndimage.label(todo)
    wide = np.zeros_like(todo)
    codex = np.zeros_like(todo)
    if n:
        ids = np.arange(1, n + 1)
        maxd = np.asarray(ndimage.maximum(dist, lab, ids))
        area = np.asarray(ndimage.sum(todo, lab, ids))
        wide = np.isin(lab, ids[maxd > NEAR_PX])
        codex = np.isin(lab, ids[(maxd > CODEX_D) | ((maxd > 8) & (area > CODEX_AREA))]) & ~keep_rows
    near = todo & ~wide
    out_rgb = rgb.copy()
    out_rgb[near | faint] = rgb[idx[0], idx[1]][near | faint]
    tex_px = fall_px = 0
    if wide.any():
        filled, tex_px, fall_px = texture_fill(out_rgb, known | near, wide)
        out_rgb[wide] = filled[wide]
    if codex.any():
        mark = np.dstack([out_rgb, ba]).copy()
        mark[codex] = (255, 0, 255, 255)
        mark[..., 3] = np.maximum(mark[..., 3], np.where(codex, 255, 0)).astype(np.uint8)
        Image.fromarray(mark.astype(np.uint8), "RGBA").save(masters / "raw" / f"conform_gaps_{view}")
        Image.fromarray((codex * 255).astype(np.uint8)).save(masters / "raw" / f"conform_codex_mask_{view}")
    edit_rec = {}
    if edit:
        edit, _, region = edit.partition("@")
        skip_lowsat = region.endswith("!lowsat")  # an edit that drew the removed metal part back: take only its colour
        region = region.removesuffix("!lowsat")
        use = codex.copy()
        if region:  # one or more polygons, separated by "|"
            sel = np.zeros_like(codex)
            for p in region.split("|"):
                sel |= poly_mask(codex.shape, p)[0]
            use &= sel
        e = load(Path(edit))
        e = np.array(Image.fromarray(e).resize((rgb.shape[1], rgb.shape[0]), Image.LANCZOS))[..., :3].astype(np.float32)
        ctx = known & ~ndimage.binary_dilation(codex, iterations=8)
        sh, dy, dx, err = align(out_rgb.astype(np.float32), e, ctx)
        if skip_lowsat:
            emx = sh.max(axis=2) / 255.0
            esat = (sh.max(axis=2) - sh.min(axis=2)) / np.maximum(sh.max(axis=2), 1)
            metal = ndimage.binary_dilation((esat < 0.14) & (emx > 0.3), iterations=4)
            use &= ~metal
        w = ndimage.gaussian_filter(ndimage.binary_dilation(use, iterations=3).astype(np.float32), 1.5)
        w = np.clip(w * 1.6, 0, 1)[..., None]
        out_rgb = (out_rgb.astype(np.float32) * (1 - w) + sh * w).clip(0, 255).astype(np.uint8)
        edit_rec = {"from_edit": edit, "edit_region": region or "codex mask", "edit_px": int(use.sum()),
                    "edit_skips_lowsat": skip_lowsat,
                    "shift": [dy, dx], "context_error": round(err, 1)}
    out_a = ba.copy()
    out_rgb = np.where(keep_rows[..., None], orig_rgb, out_rgb)
    out_a = np.where(keep_rows, np.where(part, 0, a), out_a)  # a kept region still loses the new parts
    out_rgb[out_a == 0] = 0
    out = np.dstack([out_rgb, out_a]).astype(np.uint8)
    tmp = src.with_suffix(".tmp.png")
    Image.fromarray(out, "RGBA").save(tmp)
    os.replace(tmp, src)
    fill_map = np.zeros(b.shape + (3,), np.uint8)
    fill_map[known & (ba > 0)] = (70, 70, 70)
    fill_map[near] = (255, 220, 0)
    fill_map[wide] = (0, 200, 0)
    Image.fromarray(fill_map).save(masters / "raw" / f"conform_fill_{view}")

    sil = (b & ~keep_rows).sum()
    added = b & ~keep_rows & ~body
    dropped_body = m & ~part & ~b & ~keep_rows
    part_out = part & ~b
    lab, n = ndimage.label(dropped_body)
    largest = {}
    if n:
        sizes = ndimage.sum(dropped_body, lab, range(1, n + 1))
        k = int(np.argmax(sizes)) + 1
        ys, xs = np.where(lab == k)
        largest = {"px": int(sizes[k - 1]), "pct": round(100 * float(sizes[k - 1]) / sil, 2),
                   "band": band_of(float(ys.mean()), top, bottom),
                   "box": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]}
    rec = {"source": f"raw/preconform/{view}", "kind": "v" if v else "r", "fill_rule": "texture copy, 2026-12-10",
           "added_pct": round(100 * float(added.sum()) / sil, 2),
           "dropped_pct": round(100 * float(dropped_body.sum()) / sil, 2),
           "largest_dropped": largest,
           "fill_px": {"nearest": int(near.sum()), "texture": int(tex_px), "fallback_smooth": int(fall_px)},
           "fill_map": f"raw/conform_fill_{view}"}
    if outs:
        rec["paint_out"] = outs
    rec["codex_region_px"] = int(codex.sum())
    rec["warp"] = warp_rec if warp else "off"
    if codex.any():
        rec["codex_mask"] = f"raw/conform_codex_mask_{view}"
        rec["gaps_marked"] = f"raw/conform_gaps_{view}"
    rec.update(edit_rec)
    if keeps:
        rec["keep_polys"] = keeps
    if v:
        rec.update({"part_masked_pct": round(100 * float((part & b).sum()) / sil, 2),
                    "part_outside_pct": round(100 * float(part_out.sum()) / sil, 2),
                    "unconformed": f"unconformed/{view}", "part_mask": f"raw/conform_part_mask_{view}",
                    "part_boxes": boxes, "part_polys": polys})
    if keep_above:
        rec["keep_above"] = keep_above
    flags = []
    if rec["added_pct"] > FLAG_PCT:
        flags.append(f"added {rec['added_pct']} % > {FLAG_PCT} %")
    if rec["dropped_pct"] > FLAG_PCT:
        flags.append(f"dropped {rec['dropped_pct']} % > {FLAG_PCT} %")
    if largest and largest["pct"] > PIECE_PCT:
        flags.append(f"dropped piece {largest['pct']} % in {largest['band']} {largest['box']}")
    if fall_px:
        flags.append(f"{fall_px} px smooth fallback")
    if codex.any() and not edit:
        flags.append(f"{int(codex.sum())} px need a Codex region repaint (texture copy is only a placeholder)")
    rec["flags"] = flags
    if note:
        rec["feature_note"] = note
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--masters", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--views", nargs="+", required=True)
    ap.add_argument("--v", action="store_true")
    ap.add_argument("--part-box", action="append", default=[])
    ap.add_argument("--part-poly", action="append", default=[])
    ap.add_argument("--paint-out", action="append", default=[])
    ap.add_argument("--keep-above", type=float, default=0.0)
    ap.add_argument("--note", action="append", default=[])
    ap.add_argument("--from-edit", action="append", default=[])
    ap.add_argument("--keep-poly", action="append", default=[])
    ap.add_argument("--no-warp", action="store_true")
    a = ap.parse_args()
    masters, base = Path(a.masters), Path(a.base)
    notes = dict(n.split("=", 1) for n in a.note)
    edits = dict(n.split("=", 1) for n in a.from_edit)
    path = masters / "outline_fit.json"
    rec = json.loads(path.read_text()) if path.exists() else {}
    views = {v["view"]: v for v in rec.get("views", [])}
    for view in a.views:
        r = conform(masters, base, view, a.v, [p.split(",") for p in a.part_box], a.part_poly, a.paint_out,
                    a.keep_above, notes.get(view, ""), edits.get(view, ""), a.keep_poly, not a.no_warp)
        views.setdefault(view, {"view": view})["conform"] = r
        lg = r["largest_dropped"]
        extra = f" part masked {r['part_masked_pct']} % outside {r['part_outside_pct']} %" if a.v else ""
        print(f"{view}: added {r['added_pct']} % dropped {r['dropped_pct']} %{extra}; fill {r['fill_px']}; largest "
              f"dropped {lg.get('px', 0)} px {lg.get('band', '')} {lg.get('box', '')}; flags {r['flags'] or 'none'}")
    rec["views"] = list(views.values())
    path.write_text(json.dumps(rec, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
