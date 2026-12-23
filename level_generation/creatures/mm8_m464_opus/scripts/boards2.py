"""The pictures of the second look -> review/look2/. boards2.py [head turn boots hands]"""
import sys
from PIL import Image, ImageDraw
from geo import *
import rast
O = P / 'review/look2'; C = P.parent / 'mm8_m464_claude'; which = sys.argv[1:] or ['head', 'turn', 'boots', 'hands']; HI = Mesh()
for x in ('garments', 'skin', 'boots', 'hair', 'head'):
    for n, v in Mesh.load(P / 'work' / (x + '.npz')).p.items():
        if not (x == 'head' and n == 'Skin'): HI.p[n] = v
LO = Mesh.load(P / 'work/low.npz'); LO.p = {n: v for n, v in LO.p.items()}
def lab(im, t): im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')) if isinstance(im, np.ndarray) else im; ImageDraw.Draw(im).text((8, 6), t, fill=(255, 245, 160)); return np.asarray(im) / 255.
def ref(f, box, res, bg=(110, 110, 110)): i = Image.open(f).convert('RGBA'); o = Image.new('RGBA', i.size, (*bg, 255)); o.alpha_composite(i); return o.convert('RGB').crop(tuple(map(int, box))).resize(res, Image.LANCZOS)
def pic(m, az, el, at, size, res, persp=2.5, crop=None, names=None, **k): v, f, c = m.tris(names); im = rast.portrait(v, f, c, az, el, at, size, res, persp=persp, paint=tint(m, names, **k)); return im if crop is None else im[:, (res - crop) // 2:(res + crop) // 2]
if 'head' in which:
    R = 860; S = json.loads((P / 'scripts/face.json').read_text()); s = 900 * S['k']; z = S['z0'] - (470 - 556) * S['k']; f = ref(P / 'references_head/front.png', (193, 20, 1093, 920), (R, R)); l = ref(P / 'references_head/left.png', (180, 20, 1080, 920), (R, R)); t = ref(C / 'references_hd/00_three_quarter.png', (408, 62, 640, 294), (R, R))
    y = -.1495 + (630 - 244) * S['k']; V = ((0, 0, (0, -.05, z)), (-36, 0, (.004, -.045, z)), (90, 0, (0, y, z))); rows = [[lab(f, 'head master, front'), lab(t, 'body master, three-quarter (enlarged)'), lab(l, 'head master, left')]]
    for m, n, k in ((HI, 'detailed mesh, clay with irises', dict(face=False)), (LO, 'game mesh LOD0, clay with irises', dict(face=False)), (LO, 'game mesh LOD0, lips, brows and lid line tinted where the master has them', {})): rows.append([lab(pic(m, a, e, at, s, R, **k), n) for a, e, at in V])
    sheet([c for r in rows for c in r], 3, O / '1_head.png')
if 'turn' in which:
    H = 1100; W = 600; rows = []; k = None
    for f in ('01_front', '00_three_quarter', '03_left', '02_back'):
        a = np.asarray(Image.open(C / f'references_hd/{f}.png').convert('RGBA'))[..., 3] > 128; y = np.flatnonzero(a.sum(1) > 4); x = np.flatnonzero(a.sum(0) > 4); q = (y[-1] - y[0]) / 1.669 * 1.76; cx = (x[0] + x[-1]) / 2; cy = (y[0] + y[-1]) / 2; w = q * W / H; rows.append(lab(ref(C / f'references_hd/{f}.png', (cx - w / 2, cy - q / 2, cx + w / 2, cy + q / 2), (W, H)), 'master ' + f[3:].replace('_', ' ')))
    for m, n in ((HI, 'detailed mesh (embroidery comes with the paint)'), (LO, 'game mesh LOD0, colours of the detailed mesh, no normal map')): rows += [lab(pic(m, a, e, (0, y_, .8345), 1.76, H, persp=7, crop=W, face=True, cloth=m is LO), n) for a, e, y_ in ((0, 0, -.03), (-35, 3, -.03), (90, 0, -.03), (180, 0, -.03))]
    sheet(rows, 4, O / '2_turnaround.png')
if 'boots' in which:
    R = 760; rows = []; b = {'01_front': (.185, 0), '00_three_quarter': (0, -35), '03_left': (.0, 90), '02_back': (-.185, 180)}
    for f, box in (('01_front', (540, 1000, 780, 1430)), ('00_three_quarter', (520, 985, 860, 1430)), ('03_left', (440, 1000, 680, 1450)), ('02_back', (560, 1000, 800, 1450))): w = box[3] - box[1]; c = (box[0] + box[2]) / 2; rows.append(lab(ref(C / f'references_hd/{f}.png', (c - w / 2, box[1], c + w / 2, box[3]), (R, R)), 'master'))
    for m, n in ((HI, 'detailed mesh'), (LO, 'game mesh LOD0')): rows += [lab(pic(m, a, e, at, .56, R, persp=4, cloth=m is LO, names=[x for x in m.p if x[-2:] == '.L' and x.split('.')[0] in ('Boot', 'Sole', 'Heel', 'Studs', 'Laces') or x in ('Trousers', 'Stripe')] if a == 90 else None), n) for a, e, at in ((0, 0, (.17, -.03, .26)), (-35, 4, (.12, -.03, .26)), (90, 0, (.17, -.045, .26)), (180, 0, (.17, 0, .26)))]
    sheet(rows, 4, O / '3_boots.png')
if 'hands' in which:
    R = 720; rows = []
    for m, t in ((HI, 'detailed'), (LO, 'game mesh')):
        for k in 'RL':
            v = LO.p['Hand.' + k][0]; c = (v.min(0) + v.max(0)) / 2; s = 1 if k == 'L' else -1
            for az, el in ((s * 75, 10), (s * -105, 10)): rows.append(lab(pic(m, az, el, c, .20, R, names=['Hand.' + k, 'Sleeve.' + k]), f'{t}, {"right" if k == "R" else "left"} hand'))
    sheet(rows, 4, O / '4_hands.png')
