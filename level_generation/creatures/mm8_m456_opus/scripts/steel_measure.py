"""steel_measure.py: the steel of the raw sprite, all three tiers. The palettes differ only where the tier's colour lies, so the same pixel in green, blue and crimson tells grey steel from sheen without guessing.
Prints, by brightness, the colour of the grey and of the sheen as r g b over luma, and saturation; writes work/steel4/sprite_sheen.png (sprite | where the sheen lies | its strength)."""
from pathlib import Path; import numpy as np; from PIL import Image
from luma import POLY, mask
P = Path(__file__).resolve().parents[1]; D = P.parent / 'mm8_m456/native_variants'; L = np.array([.2126, .7152, .0722])
def load(v): return [np.asarray(Image.open(D / f'm456{v}_45{t}.png').convert('RGBA')).astype(float) for t in '789']
def sat(c): return (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), 1)
if __name__ == '__main__':
    im = [a[75:256, 84:240] for a in load('na0')]; al = im[0][..., 3] > 0; m = mask((156, 181), list(POLY.values())) & al; c = np.stack([a[..., :3] for a in im]); gold = ((c[..., 0] - c[..., 2] > 25) & (c[..., 0] > c[..., 1] + 8)).all(0); m &= ~gold; q = c[:, m]; l = q @ L; ch = q / np.maximum(l, 1)[..., None]; d = np.sqrt(((ch - ch.mean(0)) ** 2).sum(-1)).mean(0); lm = l.mean(0); s = d > .05
    print('steel pixels', len(lm), 'with sheen', round(s.mean(), 2), 'luma p5 25 50 75 95 grey', np.percentile(lm[~s], [5, 25, 50, 75, 95]).round(), 'sheen', np.percentile(lm[s], [5, 25, 50, 75, 95]).round())
    for a, b in ((0, 45), (45, 75), (75, 110), (110, 150), (150, 190), (190, 256)):
        k = (lm >= a) & (lm < b)
        for n, z in (('grey ', k & ~s), ('sheen', k & s)):
            if z.sum() > 5: print(f'luma {a:3d}-{b:3d} {n} n {z.sum():4d}', *[f'{t} rgb/l {np.median(ch[i][z], 0).round(3).tolist()} sat med {np.median(sat(q[i][z])):.2f} p90 {np.percentile(sat(q[i][z]), 90):.2f} |' for i, t in enumerate('abc')])
    for n in POLY: k = mask((156, 181), [POLY[n]]) & al & ~gold; z = c[:, k]; y = z @ L; e = z / np.maximum(y, 1)[..., None]; e = np.sqrt(((e - e.mean(0)) ** 2).sum(-1)).mean(0); print(n, 'share with sheen %.2f, clearly %.2f, luma median %d p90 %d p10 %d' % ((e > .05).mean(), (e > .12).mean(), np.median(y), np.percentile(y, 90), np.percentile(y, 10)))
    rows = []
    for v in ('na0', 'na1', 'na2', 'na3', 'na4'):
        try: x = load(v)
        except FileNotFoundError: continue
        al = x[0][..., 3] > 0; ys, xs = np.where(al); bx = np.s_[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3]; c = np.stack([a[..., :3] for a in x])[(slice(None), *bx)]; l = np.maximum(c @ L, 6); e = c / l[..., None]; e = np.sqrt(((e - e.mean(0)) ** 2).sum(-1)).mean(0) * al[bx]
        rows.append(np.concatenate([c[0], np.repeat(np.clip(e / .35, 0, 1)[..., None], 3, 2) * 255, np.repeat((c[0] @ L * al[bx])[..., None], 3, 2)], 1))
    h = max(r.shape[0] for r in rows); o = np.concatenate([np.pad(r, ((h - r.shape[0], 0), (0, 6), (0, 0)), constant_values=90) for r in rows[:2]], 1); o2 = np.concatenate([np.pad(r, ((h - r.shape[0], 0), (0, 6), (0, 0)), constant_values=90) for r in rows[2:]], 1); w = max(o.shape[1], o2.shape[1]); o = np.concatenate([np.pad(a, ((0, 4), (0, w - a.shape[1]), (0, 0)), constant_values=90) for a in (o, o2)]); i = Image.fromarray(o.clip(0, 255).astype('u1')); i.resize((i.width * 2, i.height * 2), Image.LANCZOS).save(P / 'work/steel4/sprite_sheen.png'); print(i.size)
