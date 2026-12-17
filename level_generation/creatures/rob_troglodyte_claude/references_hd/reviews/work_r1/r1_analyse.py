"""Reviewer 1: per tier, per view: alpha stats, raw fit to the base master (no shift), band fit, overlays, sheets."""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
NATIVE = ROOT + '/rise_of_baa/native'
VIEWS = ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']

SETS = {
    'rob_troglodyte_claude': ('rob_troglodyte_claude/references_hd/base_masters',
                              [('A', '', 'xm1214'), ('B', 'tier_b', 'xm1215'), ('C', 'tier_c', 'xm1216')]),
    'rob_crimson_lord_claude': ('mm7_m422_claude/references_hd', [('A', '', 'xm1218')]),
    'rob_ancient_vampire_claude': ('mm9_nosferatu_claude/references_hd', [('A', '', 'xm1219')]),
    'rob_wraith_claude': ('mm7_m430_claude/references_hd',
                          [('A', '', 'xm1223'), ('B', 'tier_b', 'xm1224'), ('C', 'tier_c', 'xm1225')]),
    'rob_gorgon_claude': ('mm7_m282_claude/references_hd',
                          [('A', '', 'xm1100'), ('B', 'tier_b', 'xm1101'), ('C', 'tier_c', 'xm1102')]),
}


def load(p):
    return np.asarray(Image.open(p).convert('RGBA'))


def band_stats(bm, mm, landscape):
    """Split along the long axis of the base bbox into five bands; report out/in pixel counts and p99 distance."""
    ys, xs = np.nonzero(bm)
    res = {}
    dist_out = ndimage.distance_transform_edt(~bm)  # distance of master-only pixels from base
    dist_in = ndimage.distance_transform_edt(~mm)  # distance of base-only pixels from master
    if landscape:
        lo, hi = xs.min(), xs.max()
        coord = np.arange(bm.shape[1])[None, :].repeat(bm.shape[0], 0)
    else:
        lo, hi = ys.min(), ys.max()
        coord = np.arange(bm.shape[0])[:, None].repeat(bm.shape[1], 1)
    cuts = [0, 0.15, 0.40, 0.60, 0.90, 1.0001]
    names = ['b1_head', 'b2_shoulders_arms', 'b3_waist', 'b4_legs', 'b5_feet']
    if landscape:
        names = ['x1', 'x2', 'x3', 'x4', 'x5']
    for i, n in enumerate(names):
        a = lo + cuts[i] * (hi - lo)
        b = lo + cuts[i + 1] * (hi - lo)
        sel = (coord >= a) & (coord < b)
        out = mm & ~bm & sel
        inn = bm & ~mm & sel
        res[n] = {
            'out_px': int(out.sum()), 'in_px': int(inn.sum()),
            'out_p99': float(np.percentile(dist_out[out], 99)) if out.any() else 0.0,
            'in_p99': float(np.percentile(dist_in[inn], 99)) if inn.any() else 0.0,
            'out_max': float(dist_out[out].max()) if out.any() else 0.0,
            'in_max': float(dist_in[inn].max()) if inn.any() else 0.0,
        }
    return res


def blobs(diff, min_area=150):
    lab, n = ndimage.label(diff)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        area = int((lab[sl] == i + 1).sum())
        if area >= min_area:
            out.append({'area': area, 'y0': sl[0].start, 'y1': sl[0].stop, 'x0': sl[1].start, 'x1': sl[1].stop})
    out.sort(key=lambda b: -b['area'])
    return out[:8]


def overlay(img, bm, mm):
    h, w = bm.shape
    bg = np.full((h, w, 3), 128, np.float32)
    a = img[..., 3:4].astype(np.float32) / 255
    comp = img[..., :3].astype(np.float32) * a + bg * (1 - a)
    out = comp.copy()
    mo = mm & ~bm
    bo = bm & ~mm
    out[mo] = out[mo] * 0.3 + np.array([255, 0, 255]) * 0.7
    out[bo] = out[bo] * 0.3 + np.array([0, 255, 255]) * 0.7
    edge = bm & ~ndimage.binary_erosion(bm, iterations=2)
    out[edge] = [255, 0, 0]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def on_grey(img):
    a = img[..., 3:4].astype(np.float32) / 255
    bg = np.full(img.shape[:2] + (3,), 150, np.float32)
    return Image.fromarray((img[..., :3] * a + bg * (1 - a)).clip(0, 255).astype(np.uint8))


def main():
    only = sys.argv[1:] or list(SETS)
    for proj in only:
        base_dir, tiers = SETS[proj]
        work = f'{ROOT}/{proj}/references_hd/reviews/work_r1'
        report = {}
        for tier, sub, xm in tiers:
            tdir = f'{ROOT}/{proj}/references_hd' + (f'/{sub}' if sub else '')
            ovs = []
            bs = []
            gr = []
            for v in VIEWS:
                img = load(f'{tdir}/{v}')
                base = load(f'{ROOT}/{base_dir}/{v}')
                h, w = img.shape[:2]
                al = img[..., 3]
                mm = al > 127
                bm = base[..., 3] > 127
                inter = (mm & bm).sum()
                uni = (mm | bm).sum()
                semi = ((al > 8) & (al < 247)).sum()
                rgb_under0 = int((img[..., :3][al == 0].max(axis=1) > 0).sum())
                # halo: luminance of the 1-3 px outer rim versus interior
                rim = mm & ~ndimage.binary_erosion(mm, iterations=3)
                inner = ndimage.binary_erosion(mm, iterations=8)
                lum = img[..., :3].astype(np.float32).mean(axis=2)
                # stray specks: alpha>8 components far from the main body
                lab, n = ndimage.label(al > 8)
                sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1)) if n else []
                specks = int(sum(1 for s in sizes if s < 200)) if n else 0
                ys, xs = np.nonzero(mm)
                touch = (ys.min() <= 1, ys.max() >= h - 2, xs.min() <= 1, xs.max() >= w - 2)
                landscape = w > h
                r = {
                    'size': [w, h],
                    'iou_raw': round(float(inter / uni), 4),
                    'semi_alpha_px': int(semi),
                    'semi_alpha_frac_of_body': round(float(semi / max(mm.sum(), 1)), 4),
                    'rgb_under_alpha0_px': rgb_under0,
                    'rim_lum': round(float(lum[rim].mean()), 1),
                    'inner_lum': round(float(lum[inner].mean()), 1),
                    'components': int(n), 'small_specks': specks,
                    'touches_edge_top_bottom_left_right': [bool(t) for t in touch],
                    'bbox_master': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                    'bbox_base': [int(np.nonzero(bm)[1].min()), int(np.nonzero(bm)[0].min()),
                                  int(np.nonzero(bm)[1].max()), int(np.nonzero(bm)[0].max())],
                    'bands': band_stats(bm, mm, landscape),
                    'master_only_blobs': blobs(mm & ~bm),
                    'base_only_blobs': blobs(bm & ~mm),
                }
                report[f'{tier}/{v}'] = r
                ov = overlay(img, bm, mm)
                ov.save(f'{work}/ov_{tier}_{v}')
                ovs.append(ov)
                gr.append(on_grey(img))
                bs.append(on_grey(base))
            # sheet: maestro row + masters row + overlays row
            th = 520 if w < h else 360
            def fit(im):
                s = th / im.height
                return im.resize((max(1, int(im.width * s)), th), Image.LANCZOS)
            mrow = [fit(x) for x in gr]
            orow = [fit(x) for x in ovs]
            brow = [fit(x) for x in bs]
            nat = Image.open(f'{NATIVE}/{xm}/standing_views.png').convert('RGBA')
            s = max(1, min(6, int(1400 / nat.width)))
            nat = nat.resize((nat.width * s, nat.height * s), Image.NEAREST)
            natg = on_grey(np.asarray(nat))
            att = Image.open(f'{NATIVE}/{xm}/attack_front.png').convert('RGBA')
            att = att.resize((att.width * s, att.height * s), Image.NEAREST)
            attg = on_grey(np.asarray(att))
            W = max(sum(x.width for x in mrow), natg.width + attg.width + 20) + 20
            H = natg.height + th * 3 + 70
            sheet = Image.new('RGB', (W, H), (60, 60, 60))
            sheet.paste(natg, (10, 10))
            sheet.paste(attg, (natg.width + 20, 10))
            x = 10
            for a, b, c in zip(mrow, orow, brow):
                sheet.paste(a, (x, natg.height + 20))
                sheet.paste(b, (x, natg.height + 30 + th))
                sheet.paste(c, (x, natg.height + 40 + 2 * th))
                x += a.width
            sheet.save(f'{work}/sheet_{tier}.png')
        with open(f'{work}/r1_metrics.json', 'w') as f:
            json.dump(report, f, indent=1)
        print(proj)
        for k, r in report.items():
            bands = ' '.join(f"{n}:o{b['out_p99']:.0f}/i{b['in_p99']:.0f}" for n, b in r['bands'].items())
            print(f"  {k:24s} {r['size']} iou {r['iou_raw']} semi {r['semi_alpha_frac_of_body']} "
                  f"rgb0 {r['rgb_under_alpha0_px']} rim/in {r['rim_lum']}/{r['inner_lum']} "
                  f"comp {r['components']} specks {r['small_specks']} edge {r['touches_edge_top_bottom_left_right']}")
            print(f"     {bands}")
            mb = [(b['area'], b['x0'], b['y0'], b['x1'], b['y1']) for b in r['master_only_blobs'][:4]]
            bb = [(b['area'], b['x0'], b['y0'], b['x1'], b['y1']) for b in r['base_only_blobs'][:4]]
            print(f"     master-only {mb}")
            print(f"     base-only   {bb}")


if __name__ == '__main__':
    main()
