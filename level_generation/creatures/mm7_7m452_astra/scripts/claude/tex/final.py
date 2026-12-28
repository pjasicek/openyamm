"""final.py [five walk attack looks before]: the boards of the last round from CAND (next/ or ready/) -> review/claude/final/. The level board: far/far_board.py."""
import sys; A_ = sys.argv[1:] or ['five', 'walk', 'attack', 'looks', 'before']; sys.argv = [sys.argv[0], 'none']
from stop_b import *
import rows
O = P / 'review/claude/final'; O.mkdir(parents=True, exist_ok=True); D = P / 'work/before_last/next'; old = Fig(D / 'mm7_7m452.glb', D / 'mm7_7m452_billhook_astra.glb', 'Sword'); BG = (74, 80, 88)
def sprite(name, p):
    a = np.array(Image.open(rows.original(rows.sources['sources'][name]))); return Image.fromarray(np.dstack([rows.palette(p)[a], (a != 0).astype('u1') * 255])).crop(Image.fromarray(a).getbbox())
def nat(name, w, h, k, foot):
    s = sprite(name, 497); s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS); q = Image.new('RGB', (w, h), BG); q.paste(s, ((w - s.width) // 2, h - foot - s.height), s); return q
if 'five' in A_:
    r1, r2 = [], []
    for v, a in enumerate((0, -45, -90, -135, 180)):
        i = f.view(az=a, el=4, at=[0, 0, .98], size=2.12, w=460, h=850, look=L8, ss=2); r1.append(lab(i, f'model {a}°')); q = Image.new('RGB', (460, 850), BG); s = native(497, v, 749); r2.append(lab(on(q, s, 230 - s.width / 2, 55), f'native frame {v}'))
    grid([r1, r2], O / 'five_views.png')
if 'walk' in A_:
    k = 850 / 2.12 * .00917; w = lambda g, n, c='Walking', t=.27: lab(g.view(c, t, az=0, el=4, at=[0, 0, .98], size=2.12, w=560, h=850, look=L8, ss=2), n)
    grid([[w(old, 'before, Walking .27'), w(f, 'now, Walking .27'), lab(nat('7m452wb0', 560, 850, k, 34), 'native 7m452wb0'), w(old, 'before, Standing', 'Standing', 0), w(f, 'now, Standing', 'Standing', 0)]], O / 'walk_front.png')
    five = lambda g, n: lab(g.view(az=0, el=4, at=[0, 0, .98], size=2.12, w=150, h=200, look=L8, ss=4).resize((450, 600), Image.NEAREST), n); q = nat('7m452sa0', 150, 200, 200 / 2.12 * .00917, 8).resize((450, 600), Image.NEAREST); grid([[five(old, 'before, about 5 m, x3'), five(f, 'now'), lab(q, 'native')]], O / 'belly_at_5m.png')
if 'attack' in A_:
    F = P / 'work/film/attack_b'; F.mkdir(parents=True, exist_ok=True); fr = []; bf = []
    for i in range(49):
        im = lambda g: grid([[g.view('Attack', i / 30, az=0, el=4, at=[0, -.5, 1.05], size=2.9, w=560, h=700, look=L8, ss=2), g.view('Attack', i / 30, az=-90, el=4, at=[0, -.5, 1.05], size=2.9, w=770, h=700, look=L8, ss=2)]]); x = im(f); x.save(F / f'a_{i:03d}.png'); fr.append(x)
        if i in (26, 30, 34, 36, 38, 42): bf.append(im(old))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '2', '-framerate', '30', '-i', str(F / 'a_%03d.png'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-pix_fmt', 'yuv420p', '-crf', '17', str(O / 'attack.mp4')], check=True)
    z = lambda x, n: lab(x.resize((520, round(520 * x.height / x.width))), n); B = (26, 30, 34, 36, 38, 42); grid([[z(fr[i], f'{i / 30:.2f}') for i in (8, 14, 20, 24)], [z(fr[i], f'{i / 30:.2f}') for i in (26, 28, 30, 32)], [z(fr[i], f'{i / 30:.2f}') for i in (34, 36, 38, 42)]], O / 'attack_frames.png'); grid([[z(x, f'before {i / 30:.2f}') for x, i in zip(bf[:3], B)], [z(fr[i], f'now {i / 30:.2f}') for i in B[:3]], [z(x, f'before {i / 30:.2f}') for x, i in zip(bf[3:], B[3:])], [z(fr[i], f'now {i / 30:.2f}') for i in B[3:]]], O / 'recovery_before_now.png')
if 'looks' in A_: grid([[lab(f.view(az=a, el=4, at=[0, 0, .98], size=2.0, w=280, h=560, look=i, ss=3), f"7m452_{'abc'[i // 3]}{i % 3 + 1}") for i in range(9)] for a in (0, 180)], O / 'nine_looks.png')
