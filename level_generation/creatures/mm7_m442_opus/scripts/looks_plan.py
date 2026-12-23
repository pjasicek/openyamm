"""The nine native looks: palette index of every sprite pixel, which colours change between the looks (= regions), and the colour of each region by brightness quantile.
Writes work/looks.json ({look: {R,G: 16 sRGB stops by quantile}}, fixed colours) and work/tmp/looks_native.png."""
import json; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m442/native'; T = P.parents[2] / 'assets_dev/worlds/mm7/textures'; L = dict(zip('aa ab ac ba bb bc ca cb cc'.split(), (139, 141, 145, 146, 147, 148, 149, 390, 391)))
pal = {k: np.frombuffer((T / f'pal{n}.act').read_bytes()[:768], 'u1').reshape(256, 3).astype(int) for k, n in L.items()}
ims = {f.stem: np.asarray(Image.open(f).convert('RGBA')).astype(int) for f in sorted(N.glob('*.png'))}; px = np.concatenate([a[a[..., 3] > 0][:, :3] for a in ims.values()]); u, cnt = np.unique(px, axis=0, return_counts=True)
hit = {k: np.isin((u * [65536, 256, 1]).sum(1), (p * [65536, 256, 1]).sum(1)) @ cnt / cnt.sum() for k, p in pal.items()}; ref = max(hit, key=hit.get); print('sprites drawn in', ref, L[ref], {k: round(v, 3) for k, v in hit.items()})
d = np.abs(u[:, None] - pal[ref][None]).sum(2); near = d.argmin(1); ix = {tuple(c): int(i) for c, i in zip(u, near)}; print('far colours', int((d.min(1) > 12).sum()))
H = np.zeros(256); np.add.at(H, near, cnt); al = np.stack([pal[k] for k in L]); used = np.nonzero(H > 0)[0]; spread = al.max(0) - al.min(0)
print('index range: pixels, colours in', ref, 'and spread between the looks')
for a in range(0, 256, 8):
    q = [i for i in used if a <= i < a + 8]
    if q: w = H[q] / H[q].sum(); print(f'{a:3d}', int(H[q].sum()), 'mean', (w @ pal[ref][q]).round().astype(int), 'spread', (w @ spread[q]).round().astype(int), ' '.join(f'{k}:' + ','.join(str(int(x)) for x in w @ pal[k][q]) for k in L))
np.savez(P / 'work/looks_index.npz', H=H, al=al, keys=list(L), **{n: np.vectorize(lambda r, g, b, a_: ix.get((r, g, b), 0) if a_ else -1)(*[im[..., c] for c in range(4)]) for n, im in ims.items() if n in ('m442sa0', 'm442sa1', 'm442sa2', 'm442sa4')})
z = np.load(P / 'work/looks_index.npz'); W = Image.new('RGB', (9 * 300, 2 * 620), (72, 76, 84))
for j, k in enumerate(L):
    for r, n in enumerate(('m442sa0', 'm442sa2')):
        i = z[n]; o = np.full((*i.shape, 3), (72, 76, 84), 'u1'); o[i >= 0] = pal[k][i[i >= 0]]; ys, xs = np.nonzero(i >= 0); im = Image.fromarray(o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]); im = im.resize((im.width * 3, im.height * 3), Image.NEAREST); W.paste(im.crop((0, 0, min(300, im.width), 600)), (j * 300 + max(0, 150 - im.width // 2), r * 620 + 18))
    ImageDraw.Draw(W).text((j * 300 + 8, 4), f'{k} palette {L[k]}', fill=(255, 255, 255))
W.save(P / 'work/tmp/looks_native.png')
# ---- ramps: 16 stops, each the native colour of the region at a brightness quantile (.12 to .90: the darkest sprite pixels are shadow, which the game lights itself)
lum = lambda c: c @ [.2126, .7152, .0722]; out = {'regions': {'R': 'coloured cloth: vest, trousers, sash stripes, sleeve and trouser borders (palette 144-247)', 'G': 'hair: cap, side locks, pony tail (palette 120-143)'}, 'fixed': 'skin, lips, brows, eyes, linen, light borders, ribbon, leather, brass, steel', 'looks': {}}
RG = {'R': (144, 221), 'G': (120, 142)}; Q = np.linspace(.12, .90, 16)
for k in L:
    o = {}
    for n, (a, b) in RG.items():
        i = np.array([x for x in used if a <= x <= b and (n != 'R' or np.ptp(pal['ca'][x]) < 12)]);      # white cloth is grey in palette 149: anything else there is a mixed edge
        i = i[np.argsort(lum(pal[ref][i]))]; c = np.cumsum(H[i]) / H[i].sum(); s = np.stack([np.interp(Q, c, pal[k][i][:, j].astype(float)) for j in range(3)], 1)
        s = np.stack([np.convolve(np.r_[[s[0, j]] * 2, s[:, j], [s[-1, j]] * 2], [.1, .2, .4, .2, .1], 'valid') for j in range(3)], 1); y = lum(s); lo = 16 + 14 * np.arange(16) / 15      # black cloth keeps its folds
        s = s + np.maximum(0, lo - y)[:, None]; o[n] = s.round(1).tolist()
    out['looks'][k] = {'palette': L[k], **o}
(P / 'work/looks.json').write_text(json.dumps(out, indent=1)); W = Image.new('RGB', (16 * 40 * 2 + 160, 9 * 44), (72, 76, 84))
for r, (k, o) in enumerate(out['looks'].items()):
    ImageDraw.Draw(W).text((8, r * 44 + 14), f'{k} palette {L[k]}', fill=(255, 255, 255))
    for g, n in enumerate('RG'):
        for j, c in enumerate(o[n]): W.paste(tuple(int(x) for x in c), (120 + g * 660 + j * 40, r * 44, 160 + g * 660 + j * 40, r * 44 + 40))
W.save(P / 'work/tmp/looks_ramps.png')
