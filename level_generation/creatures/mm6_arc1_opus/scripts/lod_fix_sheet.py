"""lod_fix_sheet.py <before run> <after run> <out.png>: Attack from the side and obliquely behind, LOD1, 2, 3, before | after, four moments each (found by picture against the after run's LOD2), last row at the real size of LOD2 and LOD3."""
import sys; import numpy as np; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parents[1] / 'review/ingame'; b, a, out = sys.argv[1:]; C = {'s90': (682, 345, 902, 565), 's140': (682, 345, 902, 565)}; REF = {'s90': (6, 12, 7, 2), 's140': (3, 9, 1, 5)}; S = 320; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
film = lambda run: [Image.open(f).convert('RGB') for f in sorted((R / run).glob('clip_*.png'))]; small = lambda im, c: np.asarray(im.crop(c).resize((44, 44)), 'f4')
o = Image.new('RGB', (8 * S + 30, 6 * (S + 26) + 270), (24, 24, 28)); D = ImageDraw.Draw(o); y = 0
for s in ('s90', 's140'):
    ref = [small(film(f'{a}_{s}-2')[i - 1], C[s]) for i in REF[s]]
    for l in (1, 2, 3):
        for k, r in enumerate((b, a)):
            fs = film(f'{r}_{s}-{l}'); q = [small(f, C[s]) for f in fs]; D.text((k * (4 * S + 30) + 6, y + 2), f"{'before' if r == b else 'after'}   LOD{l}   {'side' if s == 's90' else 'obliquely behind'}", fill='white', font=F); used = set()
            for j, z in enumerate(ref): i = min((i for i in range(len(q)) if i not in used), key=lambda i: np.abs(q[i] - z).mean()); used.add(i); o.paste(fs[i].crop(C[s]).resize((S, S), 3), (k * (4 * S + 30) + j * S, y + 26))
        y += S + 26
for l, c, w in ((2, (850, 335, 1010, 535), 160), (3, (790, 335, 910, 455), 120)):
    ref = None
    for k, r in enumerate((b, a)):
        fs = film(f'{r}_far{l}'); x = k * (4 * S + 30) + (0 if l == 2 else 4 * 160 + 40); D.text((x + 6, y + 4), f"{'before' if r == b else 'after'}   LOD{l} at its real size", fill='white', font=F); q = [small(f, c) for f in fs]
        if ref is None: up = [np.asarray(f.crop(c), 'f4') for f in fs]; order = np.linspace(0, len(fs) - 1, 12).astype(int); ref = [q[i] for i in order[[1, 4, 7, 10]]]
        used = set()
        for j, z in enumerate(ref): i = min((i for i in range(len(q)) if i not in used), key=lambda i: np.abs(q[i] - z).mean()); used.add(i); o.paste(fs[i].crop(c), (x + j * w, y + 36))
o.save(out); print(out, o.size)
