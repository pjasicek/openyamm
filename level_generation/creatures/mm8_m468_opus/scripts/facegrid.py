"""facegrid.py <out.png> <npz of raw|head> : the head front, profile and from below with a 10 mm grid, to read landmarks. raw = work/base.npz with a few targets."""
import sys
from geo import *
from PIL import Image, ImageDraw
def pic(v, f, col, az, el, at, size, res, out=None, step=10):
    im = view(v, f, col, az, el, at, size, res, ss=2); I = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(I); s = res / size / 1000
    h0 = at[0] if az == 0 else at[1]; c = lambda mm, o: res / 2 + (mm - o * 1000) * s
    for mm in range(-400, 401, step):
        q = c(mm, h0)
        if 0 < q < res: d.line([(q, 0), (q, res)], fill=(255, 220, 60) if mm % 50 == 0 else (90, 110, 150)); d.text((q + 1, 1), str(mm), fill='white')
    for mm in range(0, 2200, step):
        q = res / 2 - (mm - at[2] * 1000) * s
        if 0 < q < res: d.line([(0, q), (res, q)], fill=(255, 220, 60) if mm % 50 == 0 else (90, 110, 150)); d.text((1, q + 1), str(mm), fill='white')
    return Image.blend(Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')), I, .45)
if __name__ == '__main__':
    d = np.load(P / 'work/base.npz'); tn = [str(x) for x in d['tn']]; co = d['co'].astype(float)
    for a in sys.argv[2:]: k, w = a.split('='); co = co + d['T'][tn.index(k)] * float(w)
    B = np.zeros(len(co), bool); B[d['g_body']] = 1; F = tri(d['faces']); parts = [('body', (.62, .6, .57)), ('helper-l-eye', (.9, .3, .3)), ('helper-r-eye', (.9, .3, .3)), ('helper-upper-teeth', (.95, .95, .8)), ('helper-lower-teeth', (.95, .95, .8)), ('helper-tongue', (.8, .4, .4))]; Fs, Cs = [], []
    for n, c in parts: m = np.zeros(len(co), bool); m[d['g_' + n]] = 1; q = F[m[F].all(1)]; Fs.append(q); Cs.append(np.tile(c, (len(q), 1)))
    f, c = np.vstack(Fs), np.vstack(Cs); z = co[B, 2].max() - .15; print('crown', co[B, 2].max(), 'eyes', co[d['g_helper-l-eye']].min(0), co[d['g_helper-l-eye']].max(0)); hy = -.08
    ims = [pic(co, f, c, 0, 0, (0, hy, z), .34, 1000), pic(co, f, c, 90, 0, (0, hy, z), .34, 1000)]; cut = co[f].mean(1)[:, 0] > .001; ims.append(pic(co, f[cut], c[cut], -90, 0, (0, hy, z), .34, 1000))
    o = Image.new('RGB', (3000, 1000)); [o.paste(i, (k * 1000, 0)) for k, i in enumerate(ims)]; o.save(P / sys.argv[1])
