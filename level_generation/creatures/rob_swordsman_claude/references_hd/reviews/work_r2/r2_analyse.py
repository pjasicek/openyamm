"""Reviewer 2: alpha stats, raw IoU vs base and comparison images for R master sets."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

CRE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
NATIVE = CRE / 'rise_of_baa/native'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

SETS = {
    'rob_swordsman_claude': ('mm7_m406_claude', {'': 'xm1061', 'tier_b': 'xm1062'}),
    'rob_crusader_claude': ('mm6_kni_codex', {'': 'xm1063'}),
    'rob_brute_goblin_claude': ('mm7_m246_claude', {'': 'xm1073', 'tier_b': 'xm1074'}),
    'rob_plate_woman_claude': ('mm7_m230_claude', {'': 'xm1055', 'tier_b': 'xm1056', 'tier_c': 'xm1057'}),
}


def load(p):
    im = Image.open(p)
    return im, np.asarray(im.convert('RGBA'))


def analyse(proj, base, tiers):
    work = CRE / proj / 'references_hd/reviews/work_r2'
    work.mkdir(parents=True, exist_ok=True)
    out = {}
    for tier, xm in tiers.items():
        tdir = CRE / proj / 'references_hd' / tier
        rows = []
        for v in VIEWS:
            bim, b = load(CRE / base / 'references_hd' / (v + '.png'))
            mim, m = load(tdir / (v + '.png'))
            info = {'size': mim.size, 'mode': mim.mode, 'base_size': bim.size}
            if m.shape != b.shape:
                info['shape_mismatch'] = True
                out[f'{tier or "A"}/{v}'] = info
                continue
            ma = m[..., 3]
            ba = b[..., 3]
            mm = ma > 127
            bm = ba > 127
            inter = (mm & bm).sum()
            union = (mm | bm).sum()
            info['iou_raw'] = round(float(inter / union), 4)
            info['master_only_px'] = int((mm & ~bm).sum())
            info['base_only_px'] = int((bm & ~mm).sum())
            # largest blobs of disagreement
            for name, diff in (('master_only', mm & ~bm), ('base_only', bm & ~mm)):
                opened = ndimage.binary_opening(diff, iterations=3)
                lab, n = ndimage.label(opened)
                blobs = []
                if n:
                    sizes = ndimage.sum(opened, lab, range(1, n + 1))
                    objs = ndimage.find_objects(lab)
                    for i in np.argsort(sizes)[::-1][:4]:
                        sl = objs[i]
                        blobs.append((int(sizes[i]), (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
                info[name + '_blobs'] = blobs
            info['alpha_partial_frac'] = round(float(((ma > 0) & (ma < 255)).sum() / max(1, (ma > 0).sum())), 4)
            info['alpha_unique'] = int(len(np.unique(ma)))
            info['rgb_under_zero_alpha'] = int((m[..., :3][ma == 0].max(axis=1) > 0).sum()) if (ma == 0).any() else 0
            edge = mm & ~ndimage.binary_erosion(mm, iterations=2)
            lum = m[..., :3].mean(axis=2)
            info['edge_bright_frac'] = round(float((lum[edge] > 215).sum() / max(1, edge.sum())), 4)
            ys, xs = np.nonzero(mm)
            info['bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
            ys, xs = np.nonzero(bm)
            info['base_bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
            info['touches_edge'] = bool(mm[0].any() or mm[-1].any() or mm[:, 0].any() or mm[:, -1].any())
            out[f'{tier or "A"}/{v}'] = info
            # comparison row: base | master on grey | diff overlay
            grey = np.full(m.shape, 128, np.uint8)
            grey[..., 3] = 255

            def comp(img):
                a = img[..., 3:4].astype(np.float32) / 255
                c = grey.copy()
                c[..., :3] = (img[..., :3] * a + grey[..., :3] * (1 - a)).astype(np.uint8)
                return c
            ov = comp(m)
            ov[mm & ~bm] = (0, 120, 255, 255)
            ov[bm & ~mm] = (255, 0, 0, 255)
            bedge = bm & ~ndimage.binary_erosion(bm, iterations=2)
            ov[bedge] = (255, 255, 0, 255)
            row = np.concatenate([comp(b), comp(m), ov], axis=1)
            Image.fromarray(row).resize((row.shape[1] // 2, row.shape[0] // 2), Image.LANCZOS).save(
                work / f'cmp_{tier or "A"}_{v}.png')
            rows.append(comp(m))
        if rows:
            sheet = np.concatenate(rows, axis=1)
            Image.fromarray(sheet).resize((sheet.shape[1] * 3 // 10, sheet.shape[0] * 3 // 10), Image.LANCZOS).save(
                work / f'sheet_{tier or "A"}.png')
        nat = Image.open(NATIVE / xm / 'standing_views.png').convert('RGBA')
        bg = Image.new('RGBA', nat.size, (128, 128, 128, 255))
        bg.alpha_composite(nat)
        bg.resize((nat.width * 2, nat.height * 2), Image.NEAREST).save(work / f'maestro_{tier or "A"}_{xm}.png')
        att = NATIVE / xm / 'attack_front.png'
        if att.exists():
            a = Image.open(att).convert('RGBA')
            bg = Image.new('RGBA', a.size, (128, 128, 128, 255))
            bg.alpha_composite(a)
            bg.resize((a.width * 2, a.height * 2), Image.NEAREST).save(work / f'maestro_{tier or "A"}_{xm}_attack.png')
    (work / 'stats.json').write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(proj, k, json.dumps(v))


if __name__ == '__main__':
    for proj in (sys.argv[1:] or SETS):
        base, tiers = SETS[proj]
        analyse(proj, base, tiers)
