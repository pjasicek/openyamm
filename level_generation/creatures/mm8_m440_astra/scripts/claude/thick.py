"""Limb thickness beside the sprite, front and side, equal height. thick.py <out.png> [grid]. SEG: name -> view, line on the sprite and on the model (px of a 1160 px high figure)"""
import sys, json
sys.argv, args = sys.argv[:1], sys.argv[1:]
from posed import *
from tint import colours
H = 1465.; hpx = 1160; W = 1000; T = hpx + 40
def pictures(k):
    d = dict(np.load(P / 'work/c/M440.npz')); v = pose(d, 'Standing', 0); cv, cf = club('Standing', 0); n = np.vstack([fit.turned(d['n'], d['j'], d['w'], clip('Standing')[1][0]), normals(cv, cf)[0]]); av = np.vstack([v, cv]); af = np.vstack([d['f'], cf + len(v)]); col = np.vstack([colours(d['mat'], .45), np.tile([.5, .46, .42], (len(cf), 1))])
    sp = sprite(f'm440sa{k}', hpx); a = np.radians(k * 45); hx = A([np.cos(a), 0, np.sin(a)]); al = np.asarray(sp)[:, :, 3] > 128; foot = np.where(al[-120:-20].any(0))[0]; fx = (foot.min() + foot.max()) / 2; bg = Image.new('RGB', (W, T), (171, 184, 197)); bg.paste(sp, (int(W / 2 - fx), 20), sp)
    mb = v[v[:, 1] < 60] @ hx; c = hx * (mb.max() + mb.min()) / 2; c[1] = (T / 2 - 20) * H / hpx; return bg, draw(av, af, k * 45, c, W * H / hpx, (W, T), frgb=col, nrm=n)
if __name__ == '__main__':
    seg = json.loads((P / 'work/c/thick.json').read_text()) if len(args) < 2 else {}; s = Image.new('RGB', (W * 4, T), (30, 36, 45)); g = ImageDraw.Draw(s); rows = []
    for q, k in enumerate((0, 2)):
        for e, im in enumerate(pictures(k)):
            x0 = W * (2 * q + e); s.paste(im, (x0, 0))
            if len(args) > 1:
                for t in range(0, W, 100): g.line((x0 + t, 0, x0 + t, T), fill=(90, 90, 200) if t % 500 else (255, 0, 0)); g.text((x0 + t + 2, 2), str(t), fill=(0, 0, 0))
                for t in range(0, T, 100): g.line((x0, t, x0 + W, t), fill=(90, 90, 200)); g.text((x0 + 2, t + 1), str(t), fill=(0, 0, 0))
    for name, (k, a, b) in seg.items():
        L = []
        for e, l in ((0, a), (1, b)):
            x0 = W * ((0 if k == 0 else 2) + e); g.line((x0 + l[0], l[1], x0 + l[2], l[3]), fill=(255, 40, 40), width=4); w = np.hypot(l[0] - l[2], l[1] - l[3]); L.append(w); g.text((x0 + max(l[0], l[2]) + 6, (l[1] + l[3]) / 2 - 6), f'{name} {w * H / hpx:.0f}', fill=(20, 0, 120), font_size=20)
        rows.append((name, 'front' if k == 0 else 'side', L[0] * H / hpx, L[1] * H / hpx, 100 * (L[1] / L[0] - 1)))
    s.save(args[0]); [print('%-14s %-5s sprite %4.0f  model %4.0f mm  %+4.0f %%' % r) for r in rows]
