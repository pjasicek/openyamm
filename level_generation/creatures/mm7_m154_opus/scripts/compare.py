"""Pictures of STOP A: review/a_master.png and a2_master.png (turnaround of the game and of the detailed mesh over the HD masters), review/a_sil.png (outlines at 200 and 96 px); prints triangles per part."""
from pathlib import Path
import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; M = P.parent / 'mm7_m154_claude/references_hd'; t = Image.open(P / 'review/a_turn.png').convert('RGB'); w = t.width // 4; H = 1000
top = [t.crop((i * w, 0, i * w + w, t.height)) for i in range(4)]; bg = np.array(top[0].getpixel((3, 3)))
def box(im, thr=40): a = np.abs(np.asarray(im.convert('RGB')).astype(int) - np.array(im.convert('RGB').getpixel((3, 3)))).sum(2) > thr; y = np.nonzero(a.sum(1) > 2)[0]; x = np.nonzero(a.sum(0) > 2)[0]; return x[0], y[0], x[-1] + 1, y[-1] + 1
def fit(im): c = im.convert('RGB').crop(box(im)); s = min(H / c.height, 1000 / c.width); return c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
for src, dst in (('a_turn', 'a_master'), ('a2_turn', 'a2_master')):      # the game mesh, and the detailed mesh that is baked
    if not (P / f'review/{src}.png').exists(): continue
    t = Image.open(P / f'review/{src}.png').convert('RGB'); top = [t.crop((i * w, 0, i * w + w, t.height)) for i in range(4)]; o = Image.new('RGB', (4000, 2 * H + 60), (90, 96, 102))
    for i, n in enumerate(('01_front', '03_left', '02_back', '00_three_quarter')):
        for r, im in enumerate((fit(top[i]), fit(Image.open(M / (n + '.png'))))): o.paste(im, (i * 1000 + (1000 - im.width) // 2, r * (H + 40) + 10 + H - im.height))
    o.save(P / f'review/{dst}.png')
a = Image.open(P / 'review/a_attack.png').convert('RGB'); n = 12; cw = a.width // n; rows = 3; ch = a.height // rows; f = Image.new('L', (12 * 220, 3 * 330), 255)
for r in range(3):
    for i in range(n):
        c = np.asarray(a.crop((i * cw, r * ch, i * cw + cw, r * ch + ch))).astype(int); m = Image.fromarray((np.abs(c - bg).sum(2) < 26).astype('uint8') * 255)
        for h, x, y in ((200, 5, 5), (96, 130, 220)): q = m.resize((round(m.width * h / m.height), h), Image.LANCZOS); f.paste(q, (i * 220 + (0 if h == 200 else 60), r * 330 + (0 if h == 200 else 215)))
f.save(P / 'review/a_sil.png'); g = np.load(P / 'work/rig.npz'); pt = g['part'][g['f'][:, 0]]; print({str(x): int((pt == i).sum()) for i, x in enumerate(g['parts'])}, len(pt))
