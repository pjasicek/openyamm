"""Pictures of the third round (F32 on): studs, speed of the blow, hem in the bake, painted sets -> review/claude/fixes/F<n>_{before,after}.jpg"""
from posed import *
from tint import colours
O = P / 'review/claude/fixes'; WD = P / 'work/t'
def save(ims, name, h=460): ims = [i.convert('RGB') for i in ims]; ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; s = Image.new('RGB', (sum(i.width for i in ims), h)); x = 0; [(s.paste(i, (sum(q.width for q in ims[:k]), 0))) for k, i in enumerate(ims)]; s.save(O / f'{name}.jpg', quality=82)
for k, f in (('before', 'work/d/M440_before_studs.npz'), ('after', 'work/c/M440.npz')):
    d = dict(np.load(P / f)); v = pose(d, 'Standing', 0); p, r = clip('Standing'); n = fit.turned(d['n'], d['j'], d['w'], r[0]); save([draw(v, d['f'], az, p[0][J.index(b)] * 1000 + A(o), w, (640, 560), frgb=colours(d['mat'], .45), nrm=n) for az, b, o, w in ((0, 'B_Spine1', (0, 0, 0), 620), (-30, 'B_Head', (0, 90, 40), 460))], 'F32_' + k)
d = dict(np.load(P / 'work/c/M440.npz')); w = lambda t: np.interp(t, [0, .40, .575, .71, .955, 1.09, 1.6], [0, .40, .55, .66, .955, 1.10, 1.6])          # old time -> new time (inverse of the warp in fit.py)
for k in ('before', 'after'):
    ims = []
    for t in (.72, .77, .82, .87, .92):
        i = round((w(t) if k == 'before' else t) * 60); p, r = clip('Attack'); v = pose(d, 'Attack', i); cv, cf = club('Attack', i); n = np.vstack([fit.turned(d['n'], d['j'], d['w'], r[i]), normals(cv, cf)[0]]); im = draw(np.vstack([v, cv]), np.vstack([d['f'], cf + len(v)]), 70, A([0, 900, 200.]), 2600, (420, 420), nrm=n); ImageDraw.Draw(im).text((8, 6), f'{t:.2f} s', fill=(120, 0, 0), font_size=22); ims.append(im)
    save(ims, 'F33_' + k, 380)
q = Image.open(WD / 'in1.png'); c = q.width / 1800; save([q.crop(tuple(int(x * c) for x in b)) for b in ((450, 450, 897, 897), (900, 450, 1347, 897))], 'F34_before'); save([Image.open(WD / f'in/skirt_{v}.png') for v in ('front', 'left')], 'F34_after')
REF = P / 'references_repaint'
save([Image.open(WD / f'rejected/legs_{v}.png') for v in ('left', 'back')], 'F35_before'); save([Image.open(REF / f'legs_{v}.png') for v in ('left', 'back')], 'F35_after')
save([Image.open(WD / 'before_paint/face_front.png'), Image.open(WD / 'before_paint/horns_front.png')], 'F36_before'); save([Image.open(REF / 'face_front.png'), Image.open(REF / 'horns_front.png')], 'F36_after')
names = [f'F{n}_{k}.jpg' for n in range(32, 37) for k in ('before', 'after')]; s = Image.new('RGB', (1900, 1900), (40, 40, 40))
for i, n in enumerate(names): im = Image.open(O / n); im.thumbnail((940, 370)); ImageDraw.Draw(im).text((6, 340 if im.height > 360 else im.height - 26), n, fill=(255, 220, 0), font_size=20); s.paste(im, (950 * (i % 2), 380 * (i // 2)))
s.save(P / 'review/claude/before_after_3.png')
