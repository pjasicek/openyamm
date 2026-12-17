#!/usr/bin/env python3
"""Crossbowman A head masters: grade the skin (face, ears, neck) to the fixed body masters' light skin (coordinator
2026-12-11; Maestro xm1004 is light-skinned; reviewers r1-r3 failed the dark face as a wrong identity).

Target: the Lab mean and spread of the skin pixels in the body master's face crop (references_hd/01_front.png, box
420,95,560,235). Per head view (references_hd/head/0[1-4]_*.png): a soft skin mask (hue -15..45 deg, saturation
0.15..0.85, value 0.12..0.98, opaque; dilated 2 px, Gaussian feather 3 px), and inside it a Lab transfer of the
view's skin statistics to the target (L mean and std, a/b mean and std), blended by the mask. Hood, helmet, eyes,
brows and outline (alpha) are untouched. Writes references_hd/head/clean/<view>.png (prep_head_masters reads clean/
first) and review/head/skin_grade_a.png (before | after per view, with the body master's face crop).
Usage: head_skin_grade.py"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

_M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
_W = np.array([0.95047, 1.0, 1.08883])


class color:
    """sRGB (0..1) <-> CIE Lab (D65), no skimage here."""

    @staticmethod
    def rgb2lab(rgb):
        lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        xyz = lin @ _M.T / _W
        f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
        return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

    @staticmethod
    def lab2rgb(lab):
        fy = (lab[..., 0] + 16) / 116
        fx = fy + lab[..., 1] / 500
        fz = fy - lab[..., 2] / 200
        f = np.stack([fx, fy, fz], -1)
        xyz = np.where(f > 0.206893, f ** 3, (f - 16 / 116) / 7.787) * _W
        lin = np.clip(xyz @ np.linalg.inv(_M).T, 0, None)
        return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)

P = Path(__file__).resolve().parents[1]
HEAD = P / 'references_hd' / 'head'
OUT = HEAD / 'clean'
REV = P / 'review' / 'head'
VIEWS = ['01_front', '02_back', '03_left', '04_right']


def skin_mask(rgba):
    a = rgba.astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    hue = np.where(hue > 180, hue - 360, hue)
    m = (al > 0.5) & (hue > -15) & (hue < 45) & (sat > 0.15) & (sat < 0.85) & (mx > 0.12) & (mx < 0.98)
    return m


def soft(m, al):
    m = ndimage.binary_opening(m, iterations=1)
    m = ndimage.binary_dilation(m, iterations=2)
    s = ndimage.gaussian_filter(m.astype(np.float32), 3.0)
    return np.clip(s, 0, 1) * (al > 127)


def main():
    body = np.asarray(Image.open(P / 'references_hd' / '01_front.png').convert('RGBA'))[95:235, 420:560]
    bm = skin_mask(body)
    blab = color.rgb2lab(body[..., :3] / 255.0)[bm]
    tmean, tstd = blab.mean(0), blab.std(0)
    # lightness: halfway between the face (shaded by the helmet brim in the body master) and the bare right hand (box
    # 40,560,260,760), so the head reads as the light skin of the body master's hands and forearms
    hand = np.asarray(Image.open(P / 'references_hd' / '01_front.png').convert('RGBA'))[560:760, 40:260]
    hlab = color.rgb2lab(hand[..., :3] / 255.0)[skin_mask(hand)]
    print('face L', round(float(tmean[0]), 2), 'hand L', round(float(hlab[:, 0].mean()), 2))
    tmean[0] = 0.5 * (tmean[0] + hlab[:, 0].mean())
    print('target Lab mean', tmean.round(2), 'std', tstd.round(2), 'px', int(bm.sum()))

    OUT.mkdir(exist_ok=True)
    REV.mkdir(parents=True, exist_ok=True)
    rows = []
    for v in VIEWS:
        src = np.asarray(Image.open(HEAD / f'{v}.png').convert('RGBA'))
        m = skin_mask(src)
        w = soft(m, src[..., 3])
        lab = color.rgb2lab(src[..., :3] / 255.0)
        if m.sum() < 0.03 * (src[..., 3] > 127).sum():
            print(v, 'skin px', int(m.sum()), '-> unchanged')
            out = src.copy()
        else:
            smean, sstd = lab[m].mean(0), lab[m].std(0)
            ratio = np.where(sstd > 1e-3, tstd / np.maximum(sstd, 1e-3), 1.0)
            ratio[0] = float(np.clip(ratio[0], 0.75, 1.15))
            new = (lab - smean) * ratio + tmean
            mixed = lab * (1 - w[..., None]) + new * w[..., None]
            rgb = np.clip(color.lab2rgb(mixed), 0, 1)
            out = src.copy()
            out[..., :3] = np.round(rgb * 255).astype(np.uint8)
            alab = color.rgb2lab(out[..., :3] / 255.0)[m]
            print(v, 'skin px', int(m.sum()), 'Lab before', smean.round(1), 'after', alab.mean(0).round(1))
        Image.fromarray(out, 'RGBA').save(OUT / f'{v}.png')
        pair = Image.new('RGB', (2 * 627, 627), (128, 128, 128))
        for i, im in enumerate((src, out)):
            t = Image.fromarray(im, 'RGBA').resize((627, 627), Image.LANCZOS)
            pair.paste(t, (i * 627, 0), t)
        rows.append(pair)
    crop = Image.fromarray(body, 'RGBA').resize((int(300 * 627 / 240), 627), Image.LANCZOS)
    sheet = Image.new('RGB', (2 * 627 + crop.width, 627 * len(rows)), (128, 128, 128))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * 627))
    sheet.paste(crop, (2 * 627, 0), crop)
    sheet.save(REV / 'skin_grade_a.png')
    print('WROTE', OUT, REV / 'skin_grade_a.png')


if __name__ == '__main__':
    main()
