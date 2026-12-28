"""Bow close-ups from the raw bitmaps with a 10 px grid -> review/stop0/native_bow.png."""
from native_sheets import *
Q = [('m628af0', None, 9), ('m628ad0', None, 9), ('m628ag1', None, 9), ('m628db3', None, 9), ('m628fb0', None, 9), ('m628wd0', None, 9)]
R = {'m628af0': (100, 15, 150, 165), 'm628ad0': (90, 0, 150, 150), 'm628ag1': (130, 10, 215, 175), 'm628db3': None, 'm628fb0': (130, 45, 215, 215), 'm628wd0': None}
c = []
for n, _, z in Q:
    a = load(n); b = [int(q) for q in box(a)]; r = R[n]
    if r: r = (max(r[0], b[0]), max(r[1], b[1]), min(r[2], b[2]), min(r[3], b[3]))
    else: r = b
    im = Image.fromarray(a).crop(r); g = Image.new('RGB', im.size, (120, 120, 140)); g.paste(im, (0, 0), im); z = min(9, 1250 // im.height); g = g.resize((im.width * z, im.height * z), 0); d = ImageDraw.Draw(g)
    for x in range(r[0] // 10 * 10 + 10, r[2], 10): d.line([((x - r[0]) * z, 0), ((x - r[0]) * z, 12)], (255, 255, 0)); d.text(((x - r[0]) * z + 2, 1), str(x), (255, 255, 0))
    for y in range(r[1] // 10 * 10 + 10, r[3], 10): d.line([(0, (y - r[1]) * z), (12, (y - r[1]) * z)], (255, 255, 0)); d.text((1, (y - r[1]) * z + 1), str(y), (255, 255, 0))
    d.text((40, 14), n, (255, 255, 255)); c.append(g); print(n, b, r, z)
S = Image.new('RGB', (sum(x.width + 8 for x in c[:3]), max(x.height for x in c[:3]))); X = 0
for x in c[:3]: S.paste(x, (X, 0)); X += x.width + 8
S.save(O / 'native_bow_1.png'); S = Image.new('RGB', (sum(x.width + 8 for x in c[3:]), max(x.height for x in c[3:]))); X = 0
for x in c[3:]: S.paste(x, (X, 0)); X += x.width + 8
S.save(O / 'native_bow_2.png'); print(S.size)
