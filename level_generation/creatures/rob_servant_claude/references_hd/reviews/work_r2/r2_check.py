"""Reviewer 2 checks for one R master set: alpha, cropping, IoU vs base, overlays and a comparison sheet.

usage: python3 r2_check.py <tier folder> <base folder> <native set dir> <out dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

VIEWS = ["00_three_quarter.png", "01_front.png", "02_back.png", "03_left.png", "04_right.png"]


def load(p):
    im = Image.open(p).convert("RGBA")
    return im, np.asarray(im).astype(np.int32)


def main():
    tier, base, native, out = (Path(a) for a in sys.argv[1:5])
    out.mkdir(parents=True, exist_ok=True)
    report = []
    tiles = []
    for v in VIEWS:
        im, a = load(tier / v)
        bim, b = load(base / v)
        r = {"view": v, "size": im.size, "base_size": bim.size}
        al = a[..., 3]
        m = al >= 128
        bm = b[..., 3] >= 128
        if m.shape == bm.shape:
            inter = (m & bm).sum()
            uni = (m | bm).sum()
            r["iou"] = round(float(inter / uni), 4)
            r["master_only_px"] = int((m & ~bm).sum())
            r["base_only_px"] = int((bm & ~m).sum())
            # distance of master-only pixels from base outline
            dist_out = ndimage.distance_transform_edt(~bm)
            dist_in = ndimage.distance_transform_edt(bm)
            mo = m & ~bm
            bo = bm & ~m
            r["out_p99"] = round(float(np.percentile(dist_out[mo], 99)), 1) if mo.any() else 0
            r["out_max"] = round(float(dist_out[mo].max()), 1) if mo.any() else 0
            r["in_p99"] = round(float(np.percentile(dist_in[bo], 99)), 1) if bo.any() else 0
            r["in_max"] = round(float(dist_in[bo].max()), 1) if bo.any() else 0
            # stray alpha far outside the base
            far = (al > 0) & (dist_out > 25)
            r["alpha_far_outside_px"] = int(far.sum())
            # bbox shift
            ys, xs = np.nonzero(m)
            bys, bxs = np.nonzero(bm)
            r["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
            r["base_bbox"] = [int(bxs.min()), int(bys.min()), int(bxs.max()), int(bys.max())]
            # overlay: master greyed, master-only green, base-only magenta
            rgb = a[..., :3].copy()
            ov = np.full(rgb.shape, 255, np.uint8)
            grey = (rgb.mean(axis=2) * 0.6 + 90).astype(np.uint8)
            ov[m] = np.stack([grey[m]] * 3, axis=1)
            ov[m & ~bm] = [0, 200, 0]
            ov[bm & ~m] = [230, 0, 200]
            Image.fromarray(ov).save(out / f"ov_{v}")
        semi = (al > 0) & (al < 255)
        r["semi_alpha_px"] = int(semi.sum())
        r["alpha_nonzero_px"] = int((al > 0).sum())
        edge = np.concatenate([al[0], al[-1], al[:, 0], al[:, -1]])
        r["edge_alpha_px"] = int((edge > 0).sum())
        # white halo: boundary ring of opaque pixels
        ring = m & ~ndimage.binary_erosion(m, iterations=2)
        rgbv = a[..., :3][ring]
        r["ring_white_frac"] = round(float(((rgbv > 215).all(axis=1)).mean()), 4)
        r["ring_dark_frac"] = round(float(((rgbv < 30).all(axis=1)).mean()), 4)
        # rgb under alpha 0
        z = al == 0
        r["rgb_under_zero_nonblack"] = int((a[..., :3][z].max(axis=1) > 8).sum())
        report.append(r)
        # sheet tile: base | master on grey | overlay
        tw = 340
        th = int(tw * im.size[1] / im.size[0])
        bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
        tiles.append([bim.resize((tw, th)), Image.alpha_composite(bg, im).resize((tw, th)),
                      Image.open(out / f"ov_{v}").convert("RGBA").resize((tw, th)) if (out / f"ov_{v}").exists() else bg.resize((tw, th))])
    tw, th = tiles[0][0].size
    sheet = Image.new("RGBA", (tw * 3, th * len(VIEWS)), (60, 60, 60, 255))
    for i, row in enumerate(tiles):
        for j, t in enumerate(row):
            bg = Image.new("RGBA", t.size, (128, 128, 128, 255))
            sheet.paste(Image.alpha_composite(bg, t), (j * tw, i * th))
    sheet.convert("RGB").save(out / "compare_sheet.png")
    nat = Image.open(native / "standing_views.png").convert("RGBA")
    s = max(1, 1500 // nat.size[0])
    nat = nat.resize((nat.size[0] * s, nat.size[1] * s), Image.NEAREST)
    bg = Image.new("RGBA", nat.size, (128, 128, 128, 255))
    Image.alpha_composite(bg, nat).convert("RGB").save(out / "maestro_x.png")
    att = native / "attack_front.png"
    if att.exists():
        at = Image.open(att).convert("RGBA")
        s = max(1, 600 // at.size[0])
        at = at.resize((at.size[0] * s, at.size[1] * s), Image.NEAREST)
        bg = Image.new("RGBA", at.size, (128, 128, 128, 255))
        Image.alpha_composite(bg, at).convert("RGB").save(out / "maestro_attack_x.png")
    (out / "metrics.json").write_text(json.dumps(report, indent=1))
    for r in report:
        print(json.dumps(r))


main()
