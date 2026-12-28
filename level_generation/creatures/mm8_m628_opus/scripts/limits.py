"""limits.py: what breaks one step lower -> review/far/8_limit_lod2_1297.png, 8_limit_lod3_702.png: LOD0 | taken | one step lower (2b, 3b), largest size, enlarged. The lower steps carry the paint of 10:30, before the dark-paint change."""
from far_view import *
from PIL import ImageDraw
at, N, JX, SWJ = poser(('Standing', 'Attack', 'Run'))
for l, b, px, z, t in ((2, '2b', 220, 3, '1297'), (3, '3b', 88, 7, '702')):
    R_ = []
    for k, f, az in (('Standing', 0, 0), ('Standing', 0, 90), ('Attack', 25, 40), ('Run', 5, 90)):
        R, p = at(k, f); c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35)]); w = int(2.5 * px / 2); r = []
        for lv in (0, l, b): m = level(lv); r.append(np.asarray(Image.fromarray((enc(np.clip(picture(m, [pose(x, R, p, JX, SWJ) for x in m], az, 0, c, 2.5, w, 4)[0], 0, 1)) * 255).astype('u1')).resize((w * z,) * 2, 0)))
        R_.append(np.vstack(r))
    o = Image.fromarray(np.hstack(R_)); d = ImageDraw.Draw(o); [d.text((6, i * w * z + 4), s, fill=(120, 0, 0), font_size=22) for i, s in enumerate(('LOD0', f'LOD{l} as taken', f'{t} triangles'))]; o.save(P / f'review/far/8_limit_lod{l}_{t}.png'); print(o.size)
