"""Fit lizard pose renders onto MM8 doll outlines (x2 space) and report coverage."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICONS = Path('/home/pjasicek/github/OpenYAMM/assets_dev/engine/icons_x2')
SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

W, H = 350, 756  # x2 doll panel

# doll types (legacy Y negated), x2 applied at composite
DOLL = {
    0: dict(rh_open=(29, 110), rh_hold=(27, 117), rh_fing=(27, 118), lh_closed=(132, 150), lh_hold=(138, 150),
            lh_open=(138, 150)),
    1: dict(rh_open=(25, 132), rh_hold=(43, 142), rh_fing=(43, 142), lh_closed=(129, 148), lh_hold=(129, 148),
            lh_open=(117, 148)),
}
CHAR = {
    'pc01': dict(type=0, body=(30, 33), lhc='pc01lho', lhh='pc01lhu', lho='pc01lhu', rhf='pc01rhb', rho='pc01rhd',
                 rhh='pc01rhu'),
    'pc02': dict(type=1, body=(60, 47), lhc='pc02lhd', lhh='pc02lhu', lho='pc02lho', rhf='pc02rhb', rho='pc02rhd',
                 rhh='pc02rhu'),
}


def load(name):
    img = Image.open(ICONS / f'{name}.png').convert('RGBA')
    a = np.array(img)
    # colour key: pure cyan / magenta-ish backgrounds are already alpha in x2 set; keep alpha
    return Image.fromarray(a)


def composite(key, weapon):
    c = CHAR[key]
    t = DOLL[c['type']]
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def put(name, pt):
        canvas.alpha_composite(load(name), (pt[0] * 2, pt[1] * 2))

    put_list = [(f'{key}bod', c['body'])]
    for n, p in put_list:
        put(n, p)
    if weapon:
        put(c['rhh'], t['rh_hold'])
        put(c['rhf'], t['rh_fing'])
    else:
        put(c['rho'], t['rh_open'])
    put(c['lho'], t['lh_open'])  # engine: leftHandOpenAsset at leftHandFingers point
    return canvas


def mask(img):
    return np.array(img)[:, :, 3] > 40


def place(src_img, scale, dx, dy):
    w = int(round(src_img.width * scale))
    h = int(round(src_img.height * scale))
    s = src_img.resize((w, h), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(s, (0, 0), (max(0, -dx), max(0, -dy))) if False else None
    canvas.paste(s, (dx, dy), s)
    return canvas


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


def fit(src_path, doll_mask, box):
    src = Image.open(src_path).convert('RGBA')
    crop = src.crop(box)
    ys, xs = np.nonzero(doll_mask)
    target_h = ys.max() - ys.min() + 1
    best = None
    for scale in np.linspace(0.55, 1.0, 46):
        sh = crop.height * scale
        small = crop.resize((max(1, int(round(crop.width * scale))), max(1, int(round(sh)))), Image.BILINEAR)
        sm = np.array(small)[:, :, 3] > 40
        for dy in range(int(ys.min()) - 40, int(ys.min()) + 41, 3):
            for dx in range(int(xs.min()) - 60, int(xs.min()) + 61, 3):
                m = np.zeros((H, W), bool)
                x0, y0 = max(dx, 0), max(dy, 0)
                x1, y1 = min(dx + sm.shape[1], W), min(dy + sm.shape[0], H)
                if x1 <= x0 or y1 <= y0:
                    continue
                m[y0:y1, x0:x1] = sm[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
                v = iou(m, doll_mask)
                if best is None or v > best[0]:
                    best = (v, scale, dx, dy)
    return best, crop, box


def refine(crop, doll_mask, best):
    v0, s0, dx0, dy0 = best
    out = best
    for scale in np.linspace(s0 - 0.012, s0 + 0.012, 13):
        small = crop.resize((int(round(crop.width * scale)), int(round(crop.height * scale))), Image.BILINEAR)
        sm = np.array(small)[:, :, 3] > 40
        for dy in range(dy0 - 3, dy0 + 4):
            for dx in range(dx0 - 3, dx0 + 4):
                m = np.zeros((H, W), bool)
                x0, y0 = max(dx, 0), max(dy, 0)
                x1, y1 = min(dx + sm.shape[1], W), min(dy + sm.shape[0], H)
                m[y0:y1, x0:x1] = sm[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
                v = iou(m, doll_mask)
                if v > out[0]:
                    out = (v, scale, dx, dy)
    return out


def overlay(doll_img, liz_img, path):
    dm = mask(doll_img)
    lm = mask(liz_img)
    rgb = np.zeros((H, W, 3), np.uint8) + 40
    rgb[dm & lm] = (150, 150, 150)
    rgb[dm & ~lm] = (60, 120, 255)   # doll only: blue
    rgb[lm & ~dm] = (255, 70, 60)    # lizard sticks out: red
    Image.fromarray(rgb).save(path)
    return int((lm & ~dm).sum()), int((dm & ~lm).sum()), int(lm.sum())


def main():
    sets = [('lizman 1', 'pc01'), ('lizman 2', 'pc01'), ('lizwoman 1', 'pc02'), ('lizwoman 2', 'pc02'),
            ('lizman 1', 'pc02'), ('lizwoman 1', 'pc01')]
    for folder, key in sets:
        d = SRC / folder
        pose = {p.stem.lower(): p for p in d.glob('*.png') if p.stem.lower().startswith('pose') or p.stem == 'Tail'}
        doll_open = composite(key, False)
        doll_open.save(OUT / f'{key}_open.png')
        composite(key, True).save(OUT / f'{key}_hold.png')
        # fit on the hands-down pose (A) against the open doll
        boxes = [Image.open(q).getbbox() for q in list(pose.values()) + [d / 'Tail.png']]
        box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        best, crop, box = fit(pose['posea'], mask(doll_open), box)
        best = refine(crop, mask(doll_open), best)
        v, scale, dx, dy = best
        tag = f"{folder.replace(' ', '')}_on_{key}"
        # transform: source px -> x2 doll px: (sx - box0)*scale + dx
        print(f'{tag}: IoU={v:.3f} scale={scale:.4f} dx={dx} dy={dy} srcbox={box}')
        for pname in ['posea', 'poseb', 'posec', 'posed', 'tail']:
            p = pose[pname] if pname != 'tail' else d / 'Tail.png'
            img = Image.open(p).convert('RGBA').crop(box)
            img = img.resize((int(round(img.width * scale)), int(round(img.height * scale))), Image.LANCZOS)
            canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            canvas.paste(img, (dx, dy), img)
            canvas.save(OUT / f'{tag}_{pname}.png')
            doll_ref = doll_open if pname == 'posea' else composite(key, True)
            out_px, in_px, liz_px = overlay(doll_ref, canvas, OUT / f'{tag}_{pname}_ovl.png')
            print(f'   {pname}: lizard outside doll {out_px} px ({100*out_px/max(1,liz_px):.1f}%), '
                  f'doll not covered {in_px} px')


main()
