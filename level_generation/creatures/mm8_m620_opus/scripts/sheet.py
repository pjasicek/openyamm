"""STOP A sheets: masters beside the clay renders, same height.  gltf_venv python sheet.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
P = Path(__file__).resolve().parents[1]; F = ImageFont.load_default(26)
def crop(im, pad=.03):                                     # figure on a flat background
    a = np.asarray(im.convert('RGB')).astype(int); bg = np.median(np.r_[a[0], a[-1], a[:, 0], a[:, -1]], 0); m = np.abs(a - bg).sum(2) > 46; y = np.flatnonzero(m.sum(1) > 3); x = np.flatnonzero(m.sum(0) > 3); p = int(pad * (y[-1] - y[0])); return im.convert('RGB').crop((max(0, x[0] - p), max(0, y[0] - p), min(im.width, x[-1] + p), min(im.height, y[-1] + p)))
def cells(path, n): im = Image.open(path).convert('RGB'); w = im.width // n; return [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(n)]
def sheet(rows, out, H, W=None):
    rs = []
    for lab, ims in rows: ims = [i.resize((max(1, round(i.width * H / i.height)), H), Image.LANCZOS) for i in ims]; rs.append((lab, ims))
    cw = W or max(i.width for _, r in rs for i in r); n = max(len(r) for _, r in rs); o = Image.new('RGB', (cw * n, (H + 34) * len(rs)), (52, 56, 62)); d = ImageDraw.Draw(o)
    for k, (lab, r) in enumerate(rs):
        d.text((10, k * (H + 34) + 2), lab, font=F, fill=(235, 235, 235))
        for j, i in enumerate(r): i = i.crop(((i.width - cw) // 2, 0, (i.width + cw) // 2, H)) if i.width > cw else i; o.paste(i, (j * cw + (cw - i.width) // 2, k * (H + 34) + 34))
    o.save(P / 'review' / out); print(P / 'review' / out, o.size)
R, HD, V = P / 'references_hd', P / 'references_head', P / 'review'
sheet([('Master', [crop(Image.open(R / f)) for f in ('01_front.png', '00_three_quarter.png', '03_left.png', '02_back.png')]), ('Detailed model', [crop(i) for i in cells(V / 'high_body.png', 4)]), ('Game mesh', [crop(i) for i in cells(V / 'low_body.png', 4)])], 'stop_a_turnaround.png', 900, 640)
sheet([('Master', [Image.open(HD / f).convert('RGB') for f in ('00_front.png', '01_three_quarter.png', '02_profile.png', '03_back.png')]), ('Detailed model', cells(V / 'high_head.png', 5)[:5]), ('Game mesh', cells(V / 'low_head.png', 5)[:5])], 'stop_a_head.png', 620, 620)
