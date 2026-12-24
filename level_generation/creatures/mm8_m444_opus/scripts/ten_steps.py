"""ten_steps.py <run> [old run]: face and beard from the normal game shot at ten steps (750 units, `ingame.py --face 750`), all three tiers, as shot and enlarged, beside the native sprite -> review/B_ten_steps.png; prints the trousers', jumper's and beard's tones in both."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; run = sys.argv[1]; ft = ImageFont.load_default(24); H = 620; rows = []; N = R / 'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
def native(t, view):
    a = np.array(Image.open(N / f'm444Sa{view}.bmp')); q = np.frombuffer((R / f'assets_dev/worlds/mm8/textures/pal{dict(a=445, b=446, c=447)[t]}.act').read_bytes()[:768], 'u1').reshape(256, 3); m = a != 0; rr, cc = np.nonzero(m); im = q[a].copy(); im[~m] = (92, 98, 108); return im[rr.min():rr.max() + 1, cc.min():cc.max() + 1]
def crop(r, k):                                            # he stands in the middle of the picture; his height there is 179 units at 750
    im = Image.open(P / f'review/ingame/{r}/{k + 1:02d}-face_{k + 1}.png').convert('RGB'); return im
for k, t in enumerate('abc'):
    im = crop(run, k); w, h = im.size; hh = round(h * .245); cx = w // 2; g = im.crop((cx - round(hh * .62), h // 2 - round(hh * .32), cx + round(hh * .62), h // 2 + round(hh * 1.0))); s = native(t, 0); row = []
    row.append(('native sprite, tier ' + t.upper(), Image.fromarray(s).resize((round(s.shape[1] * H / s.shape[0]), H), 0)))
    row.append(('game, ten steps, as shot x2', g.resize((g.width * 2, g.height * 2), 0)))
    if len(sys.argv) > 2: o = crop(sys.argv[2], k); o = o.crop((cx - round(hh * .62), h // 2 - round(hh * .32), cx + round(hh * .62), h // 2 + round(hh * 1.0))); row.append(('installed model, same shot', o.resize((g.width * 2, g.height * 2), 0)))
    top = s[:round(len(s) * .36)]; row.append(('native head x6', Image.fromarray(top).resize((top.shape[1] * 6, top.shape[0] * 6), 0)))
    f = im.crop((cx - 62, h // 2 - 8, cx + 62, h // 2 + 116)); row.append(('face and beard x5', f.resize((620, 620), 0))); rows.append(row)
W = max(sum(x.width + 10 for _, x in r) for r in rows); o = Image.new('RGB', (W, (H + 40) * 3), (92, 98, 108)); d = ImageDraw.Draw(o)
for j, r in enumerate(rows):
    x = 0
    for t, im in r: o.paste(im, (x, j * (H + 40) + 36)); d.text((x + 4, j * (H + 40) + 4), t, fill='white', font=ft); x += im.width + 10
o.save(P / 'review/B_ten_steps.png'); print('WROTE', P / 'review/B_ten_steps.png', o.size)
