"""boards_final.py <run now> <run before>: boots and sword per tier, sprite beside model beside game -> review/final/."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw; import numpy as np
P = Path(__file__).resolve().parent.parent; I = P / 'review/ingame'; F = P / 'review/final'; NV = P.parent / 'mm6_bar1/native_variants'; now, before = sys.argv[1:3]; TI = ((663, 'A'), (664, 'B'), (665, 'C'))
def sprite(fr, p):
    a = np.asarray(Image.open(NV / f'bar1{fr}_{p}.png').convert('RGBA')).copy(); m = (a[..., 3] > 0) & ~((a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240)) & ~((a[..., 0] > 250) & (a[..., 1] < 5) & (a[..., 2] < 5)); a[..., 3] = m * 255
    ys, xs = np.nonzero(m); return Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def shot(q): im = Image.open(q).convert('RGB'); return im if im.width == 1600 else im.resize((1600, 900))
W = Image.new('RGB', (2100, 2320), (150, 156, 168)); d = ImageDraw.Draw(W); r = Image.open(P / 'work/tmp/bootsf.png').convert('RGB')
for k, (p, t) in enumerate(TI):
    c = sprite('sta0', p); c = c.crop((20, int(.68 * c.height), c.width - 20, c.height)); c = c.resize((int(c.width * 560 / c.height), 560), 0); c = c.crop((max(0, c.width // 2 - 340), 0, c.width // 2 + 340, 560)); W.paste(c, (k * 700 + 10, 24), c)
    W.paste(r.crop((0, k * 700, 700, k * 700 + 650)).resize((690, 641)), (k * 700 + 5, 610)); x = {'A': 1140, 'B': 700, 'C': 250}[t]
    for j, run in enumerate((before, now)): W.paste(shot(I / run / '01-close.png').crop((x, 720, x + 240, 900)).resize((690, 517), 3), (k * 700 + 5, 1275 + j * 522))
    for y, s in ((6, f'tier {t}: sprite'), (596, 'model (Blender)'), (1280, 'game, STOP B'), (1802, 'game, now')): d.text((k * 700 + 12, y), s, fill=(255, 255, 255) if y > 1000 else (0, 0, 0))
W.save(F / '4_boots.png')
W = Image.new('RGB', (2100, 1560), (150, 156, 168)); d = ImageDraw.Draw(W); full = shot(I / f'{now}_fullturn/01-full.png')
for k, (p, t) in enumerate(TI):
    c = sprite('sta1', p); c = c.crop((0, int(.12 * c.height), c.width, int(.62 * c.height))); s = min(690 / c.width, 700 / c.height); c = c.resize((int(c.width * s), int(c.height * s)), 0); W.paste(c, (k * 700 + 5, 24), c)
    n = {'A': 1, 'B': 2, 'C': 3}[t]; b = shot(I / f'{now}_fullturn/0{n + 1}-boots_{n}.png'); W.paste(b.crop((600, 180, 1400, 680)).resize((690, 431)), (k * 700 + 5, 745)); x = {'A': 1130, 'B': 730, 'C': 270}[t]
    W.paste(full.crop((x, 280, x + 460, 520)).resize((690, 360), 3), (k * 700 + 5, 1185))
    for y, s in ((6, f'tier {t}: sprite'), (730, 'game, close and from the front')): d.text((k * 700 + 12, y), s, fill=(0, 0, 0))
W.save(F / '7_sword.png')
