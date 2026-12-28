"""Pictures for review/stopB/0_corrections.png: corr.py render <project root> <out.npz> (this state or a safe copy) | corr.py sheet. Each point of the review: the sprite, STOP A, now."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
if sys.argv[1] == 'render':
    sys.path.insert(0, str(Path(sys.argv[2]) / 'scripts'))
    from posed import *
    from multiprocessing import Pool
    C = dict(np.load(P / 'work/clips.npz')); st = lambda n, f: (C[n + '|R'][f], C[n + '|p'][f]); H = 300
    J = lambda p, *q: np.mean([p[ix[x]] for x in q], 0)
    def cell(a): m, kw = a; kw = dict(kw); return shot.small(shot.view(m, kw.pop('d'), **kw))
    def jobs():
        o = []
        def add(k, clip, f, d, where, wide, off=(0, 0, 0), h=H): R, p = st(clip, f); o.append((k, (meshes(R, p), dict(d=d, center=J(p, *where) + np.array(off), wide=wide, h=2 * h))))
        for d in ((-.35, -1, .45), (.25, .2, 1), (.9, -.5, .25)): add('1', 'Standing', 0, d, ('B_Neck',), .62)
        add('1', 'Attack', 17, (.5, .9, .5), ('B_Neck',), .62)
        for d in ((0, -1, .25), (1, -.35, .15)): add('2', 'Standing', 0, d, ('B_L_Foot', 'B_L_Toe0'), .36)
        add('2', 'Hit', 8, (.6, -1, .15), ('B_L_Foot', 'B_L_Toe0'), .36); add('2', 'Fidget', 40, (-.6, -1, .15), ('B_R_Foot', 'B_R_Toe0'), .36)
        for d in ((0, -1, 0), (-.7, -.7, .05), (-1, 0, 0), (.6, -.8, .3)): add('3', 'Standing', 0, d, ('B_Head',), .46, (0, -.13, 0))
        for w, d in ((('B_R_UpperArm',), (-1, .3, .2)), (('B_Neck',), (1, .4, .2)), (('B_L_Forearm',), (.8, -.7, .2)), (('B_Neck',), (-.9, .5, .4))): add('4', 'Standing', 0, d, w, .56)
        for w, d in ((('B_L_Calf',), (.3, -1, 0)), (('B_R_Calf',), (-1, -.2, 0)), (('B_Pelvis',), (-1, .4, .15)), (('B_Pelvis',), (.4, 1, .1))): add('5', 'Standing', 0, d, w, .60, (0, 0, .06 if w[0] == 'B_Pelvis' else -.10))
        for f in (9, 12, 15, 17, 19, 21): add('6', 'Attack', f, (-.5, -.87, .12), ('B_Spine1',), 1.75, (0, -.1, -.10))
        for f in (29, 30, 31, 32, 34, 37): add('7', 'Attack', f, (-.0, -1, .12), ('B_Spine1',), 2.2, (0, 0, -.10))
        for f in (21, 22, 23, 24, 25, 26): add('8', 'Attack', f, (0, -.25, 1), ('B_Spine1',), 2.1, (0, -.35, 0))
        for f in (0, 5, 10, 15): add('9', 'Running', f, (0, 1, .1), ('B_Pelvis',), 1.2, (.12, 0, -.15))
        for f in (17, 25): add('9', 'Attack', f, (0, 1, .1), ('B_Pelvis',), 1.2, (.12, 0, -.15))
        for k in ('Running', 'Sprint'):
            n = len(C[k + '|R']) - 1
            for f in (0, n // 4, n // 2): add('10', k, f, (0, -1, .05), ('B_Pelvis',), 1.2, (0, 0, -.40))
        for f in (3, 5, 8, 11, 15, 19): add('11', 'Hit', f, (0, -1, .1), ('B_Spine',), 1.8)
        for d in ((0, -.3, 1), (-.6, -.7, .5), (.6, .8, .6), (0, 1, .5)): add('12', 'Dead', 0, d, ('B_Spine1',), .95)
        return o
    if __name__ == '__main__':
        j = jobs()
        with Pool(6) as q: im = q.map(cell, [x[1] for x in j], 1)
        np.savez(sys.argv[3], im=np.stack([i[:300, :300] for i in im]), k=np.array([x[0] for x in j]))
else:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19); a, b = (np.load(HERE / f'work/tmp/corr_{x}.npz') for x in ('old', 'new')); N = Image.open
    L = HERE / 'review/lead_native'; box = lambda f, b_: N(L / f).convert('RGB').crop(b_)
    S = {'1': box('head.png', (1050, 0, 1850, 520)), '2': box('stand.png', (0, 480, 860, 646)), '3': box('head.png', (2700, 0, 3428, 520)), '4': box('head.png', (0, 540, 2400, 1072)), '5': box('stand.png', (0, 200, 860, 646)), '6': box('attack_quarter.png', (300, 0, 906, 537)), '7': box('attack_quarter.png', (0, 545, 1788, 1113)), '8': box('attack_quarter.png', (912, 0, 1293, 537)), '9': box('walk_side.png', (0, 0, 1929, 505)), '10': box('walk_front.png', (0, 0, N(L / 'walk_front.png').width, N(L / 'walk_front.png').height // 2)), '11': box('hit.png', (0, 0, 1845, 1150)), '12': box('death_side.png', (0, N(L / 'death_side.png').height * 2 // 3, N(L / 'death_side.png').width // 2 + 80, N(L / 'death_side.png').height))}
    T = {'1': 'Neck, collar, arm holes: no gap', '2': 'Toes flat, heel round', '3': 'Nose, snout, whiskers, lids', '4': 'Fur clumps break the outline', '5': 'Hems uneven, pouch without points', '6': 'Wind-up keeps moving (f9 .. 21)', '7': 'After the hit it runs on (f29 .. 37)', '8': 'Blow from above (f21 .. 26)', '9': 'Tail swings (Running, Attack f17, f25)', '10': 'Running and Sprint, feet apart', '11': 'Hit: jolt, sword aside', '12': 'Corpse: lapel and trousers'}
    rows = []; W_ = 330 + 2 * (6 * 204 + 14)
    for k in T:
        R = Image.new('RGB', (W_, 204 if (a['k'] == k).sum() == 6 else 304), (30, 32, 36)); s = S[k].copy(); s.thumbnail((322, R.height - 30)); R.paste(s, (4, 26)); d = ImageDraw.Draw(R); d.text((4, 2), f'{k}. {T[k]}', fill=(255, 235, 150), font=ImageFont.truetype(F.path, 16)); x = 330
        for z, t in ((a, 'STOP A'), (b, 'now')):
            im = z['im'][z['k'] == k]; h = 200 if len(im) == 6 else 300
            for q in im: R.paste(Image.fromarray(q).resize((h, h), 3), (x, 2)); x += h + 4
            d.text((x - len(im) * (h + 4) + 6, 4), t, fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0)); x = 330 + 6 * 204 + 14
        rows.append(R)
    o = Image.new('RGB', (W_, sum(r.height + 6 for r in rows))); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height + 6
    f = HERE / 'review/stopB/0_corrections.png'; o.save(f); print(f, o.size)
