"""Colours of the five native standing bitmaps per material and look (palettes 215, 216, 217): the pixels are picked in palette 216 (green and white), the same pixels are then read in all three. -> work/pt/native.json, picked areas in work/pt/native_pick.png"""
import json
from common import *
from PIL import Image
R = P.parents[2]; pal = {s: np.fromfile(R / f'assets_dev/worlds/mm7/textures/pal{p}.act', 'u1', count=768).reshape(256, 3).astype(float) for s, p in zip('abc', (215, 216, 217))}
got = {}; show = []
for i in range(5):
    a = np.asarray(Image.open(R / f'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m214sa{i}.bmp')); q = pal['b'][a]; on = a != 0; r, c, b = q.transpose(2, 0, 1); lum = q @ [.2126, .7152, .0722]; ch = np.ptp(q, 2); y = np.arange(a.shape[0])[:, None] - np.nonzero(on.any(1))[0][0]; ys = np.nonzero(on.any(1))[0]; H = np.ptp(ys) + 1; t = np.broadcast_to(y / H, a.shape); x = np.broadcast_to(np.arange(a.shape[1]), a.shape)
    m = dict(cloth=on & (c > 1.25 * r) & (c > 1.25 * b) & (lum > 14), hair=on & (ch < 14) & (lum > 60) & (t < .125), fur=on & (ch < 14) & (lum > 60) & (t > .14) & (t < .5), skin=on & (r > 1.18 * c) & (c >= .95 * b) & (r - b > 34) & (r - b < 110) & (lum > 55) & (r < 1.75 * c), leather=on & (r > 1.12 * c) & (c > 1.18 * b) & (lum > 18) & (lum < 110) & (r < 1.6 * c) & (r / np.maximum(b, 1) > 1.75))
    if i in (0, 1, 2): hx = x[m['hair']]; hx = np.median(hx) if len(hx) else 0; m['hair'] &= np.abs(x - hx) < 12
    pic = np.where(on[..., None], q * .35, 60.)
    for k, w in m.items(): got.setdefault(k, []).append(a[w]); pic[w] = dict(cloth=(0, 255, 0), hair=(255, 255, 255), fur=(255, 255, 0), skin=(255, 120, 90), leather=(90, 90, 255))[k]
    pic = pic[ys[0]:ys[-1] + 1]; pad = np.full((215, 190, 3), 60.); w = min(190, pic.shape[1]); o0 = max(0, (pic.shape[1] - 190) // 2); pad[:min(215, len(pic)), :w] = pic[:215, o0:o0 + 190]; show.append(pad)
Image.fromarray(np.hstack(show).astype('u1')).resize((190 * 5 * 2, 430), 0).save(OUT / 'native_pick.png'); out = {}
for k, v in got.items():
    v = np.concatenate(v); l = pal['b'][v] @ [.2126, .7152, .0722]; o = v[np.argsort(l)]; out[k] = {s: {n: np.median(pal[s][o[int(len(o) * lo):int(len(o) * hi)]], 0).round().astype(int).tolist() for n, lo, hi in (('dark', .05, .2), ('mid', .4, .6), ('lit', .65, .9))} for s in 'abc'}; print(k, len(v), out[k])
(OUT / 'native.json').write_text(json.dumps(out, indent=1))
