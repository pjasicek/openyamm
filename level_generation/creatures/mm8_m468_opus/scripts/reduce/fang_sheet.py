"""fang_sheet.py <new film> <old film> <out.png>: heads at the real switch size, enlarged without smoothing: LOD0 | LOD1 before | LOD1 now, and at 220 px LOD1 now | LOD2 before | LOD2 now"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw; import numpy as np
D = Path(__file__).resolve().parents[2] / 'work/reduce/film'; new, old, out = sys.argv[1:4]; V = [('sf', 'Standing'), ('wk', 'Walking'), ('at', 'Attack'), ('ca', 'Cast'), ('sq', 'Standing 30')]; Z = 300; im = Image.new('RGB', (len(V) * Z + 130, 6 * Z)); d = ImageDraw.Draw(im)
R = [(550, 0, new, 'LOD0, 550 px'), (550, 1, old, 'LOD1 before'), (550, 1, new, 'LOD1 now'), (220, 1, new, 'LOD1 now, 220 px'), (220, 2, old, 'LOD2 before'), (220, 2, new, 'LOD2 now')]
for i, (v, t) in enumerate(V):
    for px in (550, 220):
        l0 = 0 if px == 550 else 1; m = np.asarray(Image.open(D / old / f'{v}_{px}_L{l0}_m.png').convert('L'), 'i4'); ys, xs = np.where(np.abs(m - np.median(m)) > 12); h = {'at': .2, 'ca': .24}.get(v, .19) * np.ptp(ys); top = ys.min(); c = xs[ys < top + h * .5]; cx = np.median(c)
        if v == 'ca': hx = [x for x in c if abs(x - m.shape[1] / 2) < h]; cx = np.median(hx) if hx else cx
        for j, (p, l, f, n) in enumerate(R):
            if p != px: continue
            w = h * 1.1; q = Image.open(D / f / f'{v}_{px}_L{l}.png').convert('RGB').crop((round(cx - w / 2), round(top), round(cx + w / 2), round(top + w))).resize((Z - 4, Z - 4), Image.NEAREST); im.paste(q, (130 + i * Z, j * Z)); d.text((5, j * Z + 140), n, fill=(255, 255, 0)); d.text((134 + i * Z, j * Z + 3), t, fill=(255, 255, 0))
im.save(out)
