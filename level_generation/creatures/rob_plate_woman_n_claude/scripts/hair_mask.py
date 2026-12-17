"""Hair pixels in tier A's clean masters (blond: hue 22-50 deg, saturation 0.22-0.75, value 0.25-0.95, not the
helmet's gold brim, which is more saturated and brighter). Writes references_hd/clean/hair_<view>.png (white = hair), hair_<view>.npy and alpha_<view>.npy
and a review sheet. Args: <references_hd/clean dir> <sheet png>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src = Path(sys.argv[1]); sheet = []


def hsv(rgb):
    mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn
    h = np.zeros_like(mx)
    m = d > 1e-6
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hr = m & (mx == r); hg = m & (mx == g) & ~hr; hb = m & ~hr & ~hg
    h[hr] = ((g - b)[hr] / d[hr]) % 6; h[hg] = (b - r)[hg] / d[hg] + 2; h[hb] = (r - g)[hb] / d[hb] + 4
    return h * 60, np.where(mx > 0, d / np.maximum(mx, 1e-6), 0), mx


for v in ('01_front', '02_back', '03_left', '04_right', '00_three_quarter'):
    im = np.array(Image.open(src / f'{v}.png').convert('RGBA')).astype(float) / 255
    h, s, val = hsv(im[..., :3])
    hair = (im[..., 3] > 0.5) & (h > 22) & (h < 50) & (s > 0.22) & (s < 0.75) & (val > 0.25) & (val < 0.95)
    hair = ndi.binary_opening(hair, iterations=1)
    hair = ndi.binary_closing(hair, iterations=3)
    lab, n = ndi.label(hair)
    if n:
        sz = ndi.sum(hair, lab, range(1, n + 1)); keep = np.zeros(n + 1, bool); keep[1:] = sz > 400; hair = keep[lab]
    Image.fromarray((hair * 255).astype(np.uint8)).save(src / f'hair_{v}.png')
    np.save(src / f'hair_{v}.npy', hair); np.save(src / f'alpha_{v}.npy', im[..., 3] > 0.5)   # for Blender (no PIL)
    show = (im[..., :3] * 255).astype(np.uint8).copy(); show[hair] = (show[hair] * 0.4 + np.array([255, 0, 255]) * 0.6).astype(np.uint8)
    sheet.append(Image.fromarray(show).resize((im.shape[1] // 2, im.shape[0] // 2)))
W = Image.new('RGB', (sum(i.width for i in sheet), sheet[0].height), (60, 60, 60)); x = 0
for i in sheet: W.paste(i, (x, 0)); x += i.width
W.save(sys.argv[2])
