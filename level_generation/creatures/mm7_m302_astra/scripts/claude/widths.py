"""widths.py <glb>: limb thickness of model and sprite at equal height, front and side, per cent of the height. Horizontal cuts, same heights for all three. Sprite pixels are sorted by colour (green sleeve, brown leather, tan trousers, skin, white fleece); model parts by tag."""
import json, colorsys
from ren import *
fig = Fig(sys.argv[1]); nat = P.parent / 'mm7_m302'; atlas = Image.open(nat / 'atlas/base_0.png').convert('RGBA'); fr = json.loads((nat / 'manifest.json').read_text())['frames']; X, N = fig.pose(fig.at('Standing', 0)); parts = np.array([str(t) for t in fig.parts]); bas = np.array([p[1:] if p[:1] in 'RL' and p[1:2].islower() else p for p in parts]); body = np.arange(len(X)) < len(fig.v); lo, top = X[body, 1].min(), X[body, 1].max(); H = top - lo
def runs(row):
    r = []; s = None
    for i, x in enumerate(list(row) + [False]):
        if x and s is None: s = i
        if not x and s is not None: r.append((s, i)); s = None
    return r
def sprite(i, kind):
    k = f'm302sa{i}'
    if kind == 'nat': im = Image.open(nat / 'native' / (k + '.png')).convert('RGBA'); q = np.array(im); q[(q == q[0, 0]).all(-1), 3] = 0; q = Image.fromarray(q)
    else: x, y, w, h = fr[k]['atlas_xywh']; q = atlas.crop((x, y, x + w, y + h))
    return np.array(q.crop(q.getbbox()))
def show(i):
    for kind in ('nat', 'hd'):
        q = sprite(i, kind); h = len(q); print(kind, 'view', i, 'pixels high', h)
        for pc_ in (82, 80, 78, 72, 68, 64, 60, 57, 54, 50, 47, 45, 43, 40, 36, 32, 28, 24, 20, 17, 14, 11, 9, 6):
            y = int(round((1 - pc_ / 100) * h - .5)); r = q[y]; on = r[:, 3] > 128; s = ''
            for a, b in runs(on):
                seg = r[a:b, :3].astype(float) / 255; c = []
                for p in seg:
                    hh, ss_, v = colorsys.rgb_to_hsv(*p); c.append('g' if .22 < hh < .55 and ss_ > .25 else 'w' if ss_ < .28 else 'b' if v < .42 else 's' if ss_ > .3 and v > .62 and hh < .08 else 't')
                c = ''.join(c); o = []; 
                for ch in c:
                    if o and o[-1][0] == ch: o[-1][1] += 1
                    else: o.append([ch, 1])
                s += f' [{a / h * 100:.1f}-{b / h * 100:.1f}: ' + ' '.join(f'{ch}{n / h * 100:.1f}' for ch, n in o if n / h > .012) + ']'
            print(f'  {pc_:3d}{s}')
def model(ax):
    print('model', 'front' if ax == 0 else 'side'); F = fig.F
    for pc_ in (82, 80, 78, 72, 68, 64, 60, 57, 54, 50, 47, 45, 43, 40, 36, 32, 28, 24, 20, 17, 14, 11, 9, 6):
        y = lo + H * pc_ / 100; s = ''
        for t in dict.fromkeys(parts):
            if t == 'club': continue
            f = F[parts[F[:, 0]] == t]; p = X[f]; d = p[:, :, 1] - y; m = (d.min(1) < 0) & (d.max(1) > 0); p, d = p[m], d[m]
            if not len(p): continue
            e = []
            for a, b in ((0, 1), (1, 2), (2, 0)): w = d[:, a] * d[:, b] < 0; u = d[w, a] / (d[w, a] - d[w, b]); e.append(p[w, a, ax] + u * (p[w, b, ax] - p[w, a, ax]))
            e = np.concatenate(e); s += f' {t} {(e.max() - e.min()) / H * 100:.1f}'
        print(f'  {pc_:3d}{s}')
if __name__ == '__main__':
    for i in (0, 2): show(i)
    model(0); model(2)
