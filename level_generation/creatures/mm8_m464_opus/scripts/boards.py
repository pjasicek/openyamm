"""The pictures for STOP A -> review/stopA/. boards.py [turn head hands traj strips]"""
import sys
from PIL import Image, ImageDraw
from geo import *
O = P / 'review/stopA'; C = P.parent / 'mm8_m464_claude'; which = sys.argv[1:] or ['turn', 'head', 'hands', 'traj']; HI = Mesh()
def u8(a): return (np.clip(a, 0, 1) * 255).astype('u1')
def lab(im, t): ImageDraw.Draw(im).text((8, 6), t, fill=(255, 235, 140)); return np.asarray(im)
if {'turn', 'head', 'hands'} & set(which):
    for x in ('garments', 'skin', 'boots', 'hair', 'head'):
        for n, v in Mesh.load(P / 'work' / (x + '.npz')).p.items():
            if not (x == 'head' and n in ('Skin', 'Hand.L', 'Hand.R')): HI.p[n] = v
    LO = Mesh.load(P / 'work/low.npz')
def master(f, h):
    im = Image.open(f).convert('RGB'); a = np.asarray(im).astype(int); bg = a[4:12, 4:12].reshape(-1, 3).mean(0); m = np.abs(a - bg).sum(-1) > 60; y = np.nonzero(m.sum(1) > 6)[0]; x = np.nonzero(m.sum(0) > 6)[0]; return im, (x[0], y[0], x[-1], y[-1])
if 'turn' in which:
    H = 1100; W = 620; rows = []; sc = H / 1.80
    cells = []
    for f in ('01_front', '00_three_quarter', '03_left', '02_back'):
        im, b = master(C / f'references_hd/{f}.png', H); k = 1.665 * sc / (b[3] - b[1]); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); cx = round((b[0] + b[2]) / 2 * k); y0 = round(b[1] * k) - round((1.80 - 1.665) / 2 * sc); bg = im.getpixel((3, 3)); o = Image.new('RGB', (W, H), bg); o.paste(im, (W // 2 - cx, -y0)); cells.append(lab(o, 'master ' + f[3:]))
    rows.append(np.concatenate(cells, 1)); az = {'01_front': 0, '00': 35, '03': 90, '02': 180}
    for m, t in ((HI, 'detailed mesh'), (LO, 'game mesh LOD0, flat clay, no normal map')): rows.append(np.concatenate([lab(Image.fromarray(u8(m.view(a, 4 if a == 35 else 0, (0, 0, .8325), 1.80, H, wh=W / H, cull=m is LO))), t) for a in (0, -35 if '--flip' in sys.argv else 35, 90, 180)], 1))
    w = min(x.shape[1] for x in rows); Image.fromarray(np.concatenate([x[:, :w] for x in rows])).save(O / '1_turnaround.png')
if 'head' in which:
    R = 900; rows = []; rr = []
    for f in ('front', 'left'): im = Image.open(C / f'references_head/{f}.png').convert('RGB').resize((R, R), Image.LANCZOS); rr.append(lab(im, 'master ' + f))
    im = Image.open(C / 'references_hd/00_three_quarter.png').convert('RGB'); im2, b = master(C / 'references_hd/00_three_quarter.png', R); c = (b[0] + b[2]) // 2; hh = round((b[3] - b[1]) * .20); im = im.crop((c - hh // 2, b[1] - 10, c - hh // 2 + hh, b[1] - 10 + hh)).resize((R, R), Image.LANCZOS); rr.insert(1, lab(im, 'master three quarter')); rows.append(np.concatenate(rr, 1))
    for m, t in ((HI, 'detailed mesh'), (LO, 'game mesh LOD0 (irises are painted later)')): rows.append(np.concatenate([lab(Image.fromarray(u8(m.view(a, 0, (0, -.02, 1.545), .355, R, persp=1.3, cull=m is LO))), t) for a in (0, 38, 90)], 1))
    Image.fromarray(np.concatenate(rows)).save(O / '2_head.png')
if 'hands' in which:
    R = 760; rows = []
    for m, t in ((HI, 'detailed'), (LO, 'game mesh')):
        cc_ = []
        for k in 'RL':
            n = [x for x in m.p if x in ('Hand.' + k, 'Sleeve.' + k)] or [x for x in m.p if k in x and 'Hand' in x]; v = LO.p['Hand.' + k][0]; c = (v.min(0) + v.max(0)) / 2; s = 1 if k == 'L' else -1
            for az, el in ((s * 75, 10), (s * -105, 10)): cc_.append(lab(Image.fromarray(u8(m.view(az, el, c, .235, R, names=n + [x for x in m.p if 'Skin' in x], cull=False))), f'{t}, {"right" if k == "R" else "left"} hand'))
        rows.append(np.concatenate(cc_, 1))
    Image.fromarray(np.concatenate(rows)).save(O / '3_hands.png')
if 'traj' in which:
    from anim import r, ix, F, P as P_; d = np.load(P / 'work/clips.npz'); rows = []; col = r.g['col'][r.g['part']]
    for c in ('Attack', 'Hit', 'Fidget'):
        R, p = d[c + '|R'], d[c + '|p']; n = len(R); at = np.array([p[0, 0, 0], p[0, 0, 1] - .1, .98]); S, H = 2.1, 900; k = H / S; sp = {s: np.linalg.norm(np.diff(p[:, ix[f'B_{s}_Hand']], axis=0), axis=1) * 30 for s in 'LR'}; f0 = int(sp['R' if c != 'Hit' else 'L'].argmax()) + 1; X = r.skin(R[f0:f0 + 1], p[f0:f0 + 1])[0]; cells = []
        for az, nm in ((0, 'front'), (90, 'her left side')):
            im = Image.fromarray(u8(view(X, F, col * .45 + .25, az, 0, at, S, H, wh=1.0))); g = ImageDraw.Draw(im); q = lambda a: (H / 2 + ((a[0] - at[0]) if az == 0 else (a[1] - at[1])) * k, H / 2 - (a[2] - at[2]) * k)
            for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255))):
                h = p[:, ix[f'B_{s}_Finger31']]; g.line([q(a) for a in h], fill=cl, width=3)
                for f in range(n): x, y = q(h[f]); e = 4 if f != f0 else 8; g.ellipse([x - e, y - e, x + e, y + e], fill=cl if f != f0 else (255, 255, 90)); (f % (2 if n < 60 else 8) == 0) and g.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
            g.text((8, 6), f'{c} {nm}: knuckle path, red right hand, blue left; body at frame {f0} (fastest)', fill=(255, 235, 140)); cells.append(np.asarray(im))
        im = Image.new('RGB', (900, H), (30, 33, 38)); g = ImageDraw.Draw(im); g.text((8, 6), f'{c}: hand speed m/s over frames', fill=(255, 235, 140)); mx = max(v.max() for v in sp.values()) * 1.1
        for s, cl in (('R', (255, 110, 90)), ('L', (110, 170, 255))): pt = [(50 + 820 * (i + .5) / n, H - 60 - (H - 140) * v / mx) for i, v in enumerate(sp[s])]; g.line(pt, fill=cl, width=3)
        for i in range(0, n, 5 if n < 60 else 10): x = 50 + 820 * i / n; g.line([(x, H - 60), (x, H - 54)], fill=(200, 200, 200)); g.text((x - 5, H - 50), str(i), fill=(220, 220, 220))
        for v in range(0, int(mx) + 1, 2 if mx > 5 else 1): y = H - 60 - (H - 140) * v / mx; g.line([(44, y), (870, y)], fill=(60, 64, 72)); g.text((20, y - 6), str(v), fill=(220, 220, 220))
        cells.append(np.asarray(im)); rows.append(np.concatenate(cells, 1))
    Image.fromarray(np.concatenate(rows)).save(O / '5_trajectories.png')
