#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (elf A cap repaint, L7's request): paint one view of the Corrupted Elf tier A head with its
new hair cap, from the fix 1 head master, onto L7's cap renders (same cameras).

- Cap mask: the flat render's cream pixels. Garment mask: big dark parts low in the image (render: L7's pre-painted
  render, master: the fix 1 master), with small holes filled (piping).
- The master is warped by a thin-plate spline: the render's outer cap outline (above --ymax) pulls the nearest master
  head outline point whose outward normal agrees (within --maxd px); the face is held still by zero-shift anchors
  every 32 px in --anchor boxes; --pairs adds exact feature pairs "mx,my>rx,ry;...".
- Composite: garment from L7's paint; everywhere else the warped master's hair, skin and ears. Pixels with no master
  head paint (slivers, cap hair hanging below the master's hair at the back) are filled: near ones from the nearest
  master pixel, far ones by mirroring the hair above them in the same column (strands run down).
- Alpha = the flat render's alpha, exactly.

    l1_elf_a_cap_paint.py --view 01_front --out out.png --debug dbg.png [--anchor "x0,y0,x1,y1;..."]
                          [--pairs "..."] [--ymax 900] [--maxd 90] [--step 10] [--smooth 3]
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l1_exec_head_warp import parse_pairs  # noqa: E402

C = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
E = f"{C}/rob_corrupted_elf_claude"
PAINT = f"{E}/work/heads/cap_views_v2/paint"
FLAT = f"{E}/work/heads/cap_views_v2/flat"
MASTER = f"{E}/references_hd/heads/masters/a/head"
CREAM = np.array([229.0, 210.0, 175.0])


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def garment(rgb, mask, ycut, thr=95, min_area=3000, hole_max=2500):
    """Big dark components whose centre lies below ycut, small holes (piping, seams) filled. Strips under 7 px wide
    inside the figure (dark hair shadows beside the face that touch the collar) are dropped; rims on the outline
    stay."""
    lum = ndimage.gaussian_filter(rgb.mean(-1), 2.5)
    d = ndimage.binary_closing(mask & (lum < thr), iterations=3) & mask
    lab, n = ndimage.label(d)
    keep = np.zeros_like(d)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() < min_area:
            continue
        if sl[0].start + np.nonzero(comp)[0].mean() < ycut:
            continue
        keep[sl] |= comp
    holes = ndimage.binary_fill_holes(keep) & ~keep
    hl, hn = ndimage.label(holes)
    if hn:
        sizes = ndimage.sum(holes, hl, range(1, hn + 1))
        keep |= np.isin(hl, [i + 1 for i, s in enumerate(sizes) if s <= hole_max])
    opened = ndimage.binary_opening(keep, iterations=3)
    rim = ndimage.binary_dilation(~mask, iterations=5)
    keep = opened | (keep & rim)
    return keep & mask


def edges(mask):
    e = mask & ~ndimage.binary_erosion(mask)
    soft = ndimage.gaussian_filter(mask.astype(np.float32), 3.0)
    gy, gx = np.gradient(soft)
    return e, gx, gy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--view", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--debug", required=True)
    ap.add_argument("--anchor", default="")
    ap.add_argument("--pairs", default="")
    ap.add_argument("--ymax", type=float, default=900)
    ap.add_argument("--maxd", type=float, default=90)
    ap.add_argument("--step", type=float, default=10)
    ap.add_argument("--smooth", type=float, default=3.0)
    ap.add_argument("--gcut", type=float, default=760, help="garment components have their centre below this y")
    ap.add_argument("--mthr", type=float, default=100,
                    help="smoothed luminance under which master pixels may be garment")
    ap.add_argument("--bcut", type=float, default=760, help="below this y, body pixels take master skin only")
    ap.add_argument("--ear-boxes", default="", help="boxes of the cap ear flaps: fill pixels there get smooth skin")
    args = ap.parse_args()
    v = args.view

    P = load(f"{PAINT}/{v}.png")
    F = load(f"{FLAT}/{v}.png")
    M = load(f"{MASTER}/{v}.png")
    H, W = F.shape[:2]
    fa = F[..., 3] > 127
    cap = fa & (np.abs(F[..., :3] - CREAM).max(-1) < 20)
    cap = ndimage.binary_closing(cap, iterations=2) & fa
    G = None  # set after the warp
    ma = M[..., 3] > 127
    MG = ndimage.binary_dilation(garment(M[..., :3], ma, args.gcut, thr=args.mthr), iterations=3) & ma  # + piping

    # Target points: the render's outer outline where it is cap, above ymax.
    te, tgx, tgy = edges(fa)
    yy, xx = np.mgrid[0:H, 0:W]
    tsel = te & ndimage.binary_dilation(cap, iterations=3) & (yy < args.ymax)
    tys, txs = np.nonzero(tsel)
    keep = {}
    for i, (x, y) in enumerate(zip(txs, tys)):
        keep.setdefault((int(x // args.step), int(y // args.step)), i)
    idx = np.array(sorted(keep.values()), int)
    tp = np.stack([txs[idx], tys[idx]], 1).astype(np.float64)
    tn = -np.stack([tgx[tys[idx], txs[idx]], tgy[tys[idx], txs[idx]]], 1)
    tn /= np.maximum(np.linalg.norm(tn, axis=1, keepdims=True), 1e-6)
    # Master head outline (no garment edges).
    me, mgx, mgy = edges(ma)
    msel = me & ~ndimage.binary_dilation(MG, iterations=4)
    mys, mxs = np.nonzero(msel)
    mp = np.stack([mxs, mys], 1).astype(np.float64)
    mn = -np.stack([mgx[mys, mxs], mgy[mys, mxs]], 1)
    mn /= np.maximum(np.linalg.norm(mn, axis=1, keepdims=True), 1e-6)
    tree = cKDTree(mp)
    manual = parse_pairs(args.pairs) if args.pairs else []
    contour = []
    for p, n in zip(tp, tn):
        if any(np.hypot(p[0] - b[0], p[1] - b[1]) < 15 for _, b in manual):
            continue
        d, j = tree.query(p, k=16, distance_upper_bound=args.maxd)
        for dist, k in zip(np.atleast_1d(d), np.atleast_1d(j)):
            if not np.isfinite(dist):
                break
            if float(np.dot(mn[k], n)) > 0.6:
                contour.append(((float(mp[k][0]), float(mp[k][1])), (float(p[0]), float(p[1]))))
                break

    anchors = [(0.0, 0.0), (W - 1.0, 0.0), (0.0, H - 1.0), (W - 1.0, H - 1.0)]
    boxes = [tuple(int(t) for t in s.split(",")) for s in args.anchor.split(";") if s.strip()]
    for x0, y0, x1, y1 in boxes:
        for y in range(y0, y1 + 1, 32):
            for x in range(x0, x1 + 1, 32):
                if ma[min(y, H - 1), min(x, W - 1)]:
                    anchors.append((float(x), float(y)))
    pairs = manual + contour
    ctrl = np.array([b for _, b in pairs] + anchors, np.float64)
    disp = np.array([(m[0] - b[0], m[1] - b[1]) for m, b in pairs] + [(0.0, 0.0)] * len(anchors), np.float64)
    smooth = np.array([0.0] * len(manual) + [args.smooth] * len(contour) + [0.0] * len(anchors))
    rbf = RBFInterpolator(ctrl, disp, kernel="thin_plate_spline", smoothing=smooth)
    s = 4
    gy, gx = np.mgrid[0:H:s, 0:W:s]
    d = rbf(np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float64)).reshape(gy.shape + (2,))
    dx = ndimage.zoom(d[..., 0], (H / d.shape[0], W / d.shape[1]), order=1)[:H, :W]
    dy = ndimage.zoom(d[..., 1], (H / d.shape[0], W / d.shape[1]), order=1)[:H, :W]

    pm = M.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    stack = np.concatenate([pm, (MG.astype(np.float32) * 255.0)[..., None]], -1)
    yf, xf = np.mgrid[0:H, 0:W].astype(np.float32)
    wv = np.stack([ndimage.map_coordinates(stack[..., c], [yf + dy, xf + dx], order=1, mode="constant", cval=0.0)
                   for c in range(5)], -1)
    wa = wv[..., 3]
    wrgb = np.where(wa[..., None] > 0.5, wv[..., :3] * 255.0 / np.maximum(wa[..., None], 1e-3), 0.0)
    good = (wa > 200) & (wv[..., 4] < 64)        # master head paint (not garment) after the warp
    # Low on the cap (hair over the collar), dark master paint is garment the detection missed (leather): refill.
    wlum = ndimage.gaussian_filter(wrgb.mean(-1), 2.0)
    good &= ~(cap & (ndimage.gaussian_filter(wrgb.mean(-1), 6.0) < 100) & (yy > args.gcut))

    src_ok = ndimage.binary_erosion(good, iterations=2)     # no antialiased rims as fill sources
    # Which render pixels take the master: all of the cap; on the body (no cap), the master's skin and face
    # anywhere, its hair only above --gcut (scalp under the cap's edge; lower down the body is garment); body skin
    # the master has no skin for (a neck under its higher collar) is filled; the rest keeps L7's paint (garment).
    rr, gg = wrgb[..., 0], wrgb[..., 1]
    mskin = good & (rr - gg > 40) & (rr > 150)
    mskin = ndimage.binary_fill_holes(ndimage.binary_closing(mskin, iterations=4)) & good
    pskin = ndimage.binary_opening((P[..., 0] - P[..., 1] > 35) & (P[..., 0] > 150), iterations=2)
    body = fa & ~cap
    use_m = cap | (body & mskin) | (body & good & (yy < args.bcut))
    near_m = ndimage.distance_transform_edt(~use_m) < 80
    body_fill = body & ~use_m & pskin & near_m
    G = fa & ~use_m & ~body_fill
    # Inside the head, the master's own rims (against its transparent background or its garment) are refilled too.
    need = (use_m | body_fill) & ~src_ok
    out = wrgb.copy()
    hair_src = (src_ok & cap & ~ndimage.binary_dilation(mskin, iterations=3)
                & (ndimage.gaussian_filter(wrgb.mean(-1), 5.0) > 115))

    def fill(sel, src):
        """Mirror across the nearest clean source point (keeps strand texture instead of smearing it); pixels over
        40 px from any source mirror the hair above them in their column instead."""
        if not sel.any() or not src.any():
            return 0, 0
        dist, (iy, ix) = ndimage.distance_transform_edt(~src, return_indices=True)
        ys, xs = np.nonzero(sel)
        qy, qx = iy[ys, xs], ix[ys, xs]
        filled = np.zeros(ys.shape, bool)
        for f in (1.0, 0.5, 0.0):
            sy = np.clip(np.round(qy + f * (qy - ys)), 0, H - 1).astype(int)
            sx = np.clip(np.round(qx + f * (qx - xs)), 0, W - 1).astype(int)
            ok = ~filled & src[sy, sx]
            out[ys[ok], xs[ok]] = wrgb[sy[ok], sx[ok]]
            filled |= ok
        far = np.zeros_like(sel)
        far[ys, xs] = dist[ys, xs] > 40
        # Far pixels: a hair swatch (the densest 120x200 box of source, low in the hair), tiled with mirror repeats,
        # so strands stay vertical and neighbouring columns differ.
        if not far.any():
            return 0, 0
        bw, bh = 120, 200
        ii = np.pad(hair_src.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        cnt = ii[bh:, bw:] - ii[:-bh, bw:] - ii[bh:, :-bw] + ii[:-bh, :-bw]   # box with top-left (y, x)
        ys0 = np.arange(cnt.shape[0])[:, None]
        score = np.where(cnt >= 0.8 * bw * bh, ys0, -1)                          # lowest dense hair box
        if score.max() < 0:
            return int(far.sum()), 0
        y0, x0 = np.unravel_index(int(np.argmax(score)), score.shape)
        fy, fx = np.nonzero(far)

        def mirror(v, n):
            k = np.abs(v) % (2 * n)
            return np.where(k < n, k, 2 * n - 1 - k)

        s_y = y0 + mirror(fy - y0, bh)
        s_x = x0 + mirror(fx - x0, bw)
        out[fy, fx] = wrgb[s_y, s_x]
        print(f"      swatch {x0},{y0} {bw}x{bh} for {fy.size} far px")
        return int(far.sum()), int(fy.size)

    low_cap = need & cap & (yy > args.gcut)       # cap hair hanging over the collar: hair sources only
    f1 = fill(need & ~low_cap, src_ok)
    f2 = fill(low_cap, hair_src)
    print(f"   fill: {int(need.sum())} px ({int(low_cap.sum())} low cap from hair only); far/column-mirrored "
          f"{f1[0]}/{f1[1]} and {f2[0]}/{f2[1]}")
    # Cap hair under a hair source in the same column (gaps beside the locks, hair hanging lower than the master's):
    # mirror the strands straight up, which reads as hair hanging down instead of patches.
    idx = np.where(hair_src, yy, -1)
    last = np.maximum.accumulate(idx, axis=0)
    vsel = need & cap & (last >= 0) & (yy - last < 300) & (yy - last > 0)
    vy, vx = np.nonzero(vsel)
    l0 = last[vy, vx]
    d = vy - l0
    s_y = l0 - (d % 160)
    ok = (s_y >= 0) & hair_src[np.clip(s_y, 0, H - 1), vx]
    s_y = np.where(ok, s_y, l0)
    out[vy, vx] = wrgb[s_y, vx]
    print(f"   vertical hair: {int(vsel.sum())} px")
    if need.any():
        # Ear flaps of the cap: smooth ear skin spread from the skin around (normalized convolution).
        for x0, y0, x1, y1 in (tuple(int(t) for t in s.split(",")) for s in args.ear_boxes.split(";") if s.strip()):
            box = np.zeros_like(need)
            box[y0:y1, x0:x1] = True
            r, g = wrgb[..., 0], wrgb[..., 1]
            skin = src_ok & box & (r - g > 38) & (r > 150)
            # fill pixels, and flap pixels beyond the unwarped master that took hair (braid ends) in the warp
            tgt = (need | (cap & ~ma & ((r - g <= 38) | (r <= 150)))) & box
            acc = np.zeros((H, W, 3), np.float32)
            wsum = np.zeros((H, W), np.float32)
            for sig in (3, 6, 12, 24, 48):
                wgt = ndimage.gaussian_filter(skin.astype(np.float32), sig)
                col = np.stack([ndimage.gaussian_filter(wrgb[..., c] * skin, sig) for c in range(3)], -1)
                upd = (wsum < 1e-4) & (wgt > 1e-3)
                acc[upd] = col[upd] / wgt[upd, None]
                wsum[upd] = 1.0
            done = tgt & (wsum > 0)
            out[done] = acc[done]
            print(f"   ear box {x0},{y0},{x1},{y1}: {int(skin.sum())} skin source px, {int(done.sum())} px smoothed")
    head = (fa & ~G).astype(np.float32)
    head = np.maximum(ndimage.gaussian_filter(head, 1.2), cap.astype(np.float32)) * fa
    rgb = out * head[..., None] + P[..., :3] * (1.0 - head[..., None])
    res = np.concatenate([np.clip(np.round(rgb), 0, 255), F[..., 3:4]], -1).astype(np.uint8)
    res[F[..., 3] == 0] = 0
    Image.fromarray(res).save(args.out)
    sh = np.hypot(dx, dy)[fa]
    print(f"{args.out}: {len(manual)} feature + {len(contour)} contour pairs, {len(anchors)} anchors; shift max "
          f"{sh.max():.1f} px; cap {int(cap.sum())} px, render garment {int(G.sum())} px, master garment "
          f"{int(MG.sum())} px, filled {int(need.sum())} px")

    dbg = Image.new("RGBA", (W, H), (150, 150, 150, 255))
    dbg.alpha_composite(Image.fromarray(res))
    arr = np.asarray(dbg).copy()
    arr[fa & ~ndimage.binary_erosion(fa, iterations=2)] = (255, 0, 0, 255)
    arr[G & ~ndimage.binary_erosion(G, iterations=2)] = (255, 255, 0, 255)
    arr[need & ~ndimage.binary_erosion(need, iterations=1)] = (255, 0, 255, 255)
    capdbg = args.debug.replace(".png", "_cap.png")
    carr = res.copy()
    carr[cap & ~ndimage.binary_erosion(cap, iterations=1)] = (0, 255, 0, 255)
    cbg = Image.new("RGBA", (W, H), (150, 150, 150, 255))
    cbg.alpha_composite(Image.fromarray(carr))
    cbg.convert("RGB").save(capdbg)
    wmg = wv[..., 4] >= 64
    arr[wmg & ~ndimage.binary_erosion(wmg, iterations=1)] = (0, 255, 255, 255)
    dbg = Image.fromarray(arr)
    dr = ImageDraw.Draw(dbg)
    for m, b in contour:
        dr.line([m, b], fill=(0, 0, 255, 255), width=1)
    for m, b in manual:
        dr.line([m, b], fill=(0, 255, 0, 255), width=2)
    for x, y in anchors[4:]:
        dr.point((x, y), fill=(0, 255, 0, 255))
    for x0, y0, x1, y1 in boxes:
        dr.rectangle([x0, y0, x1, y1], outline=(0, 200, 0, 255))
    dbg.convert("RGB").save(args.debug)


if __name__ == "__main__":
    main()
