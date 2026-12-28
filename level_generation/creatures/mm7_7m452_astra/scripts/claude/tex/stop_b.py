"""stop_b.py [board ...]: the boards of STOP B from ready/*.glb -> review/claude/stop_b/. head body five three materials looks clips film pictures"""
from glb import *
from PIL import ImageDraw, ImageFont
import os, subprocess
P = Path(__file__).resolve().parents[3]; A = P.parents[2] / 'assets_source/worlds'; OUT = P / 'review/claude/stop_b'; OUT.mkdir(parents=True, exist_ok=True); sys.path.insert(1, str(P / 'scripts')); FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
def lab(im, t): ImageDraw.Draw(im).text((8, 6), t, font=FT, fill='#fcf1d8', stroke_width=2, stroke_fill='#181712'); return im
me = lambda k=1.: Fig(P / os.environ.get('CAND', 'next') / 'mm7_7m452.glb', P / os.environ.get('CAND', 'next') / 'mm7_7m452_billhook_astra.glb', 'Sword', k)
def native(p, v, h):
    import rows; s = rows.sprite(p, v); s = s.resize((round(s.width * h / s.height), h), Image.LANCZOS if h > 400 else Image.LANCZOS); return s
def on(im, s, x, y): im.paste(s, (int(x), int(y)), s); return im
PAL = (453, 454, 455, 393, 493, 494, 495, 497, 498); L8 = 7      # look 7 = 7m452_c2, the palette of the raw bitmaps
want = sys.argv[1:] or ['head', 'five', 'three', 'materials', 'looks', 'corpse', 'film']
f = me()
if 'head' in want: grid([[lab(f.view(az=a, el=3, at=[0, -.02, 1.63], size=.44, w=600, h=640, look=L8), f'{a}°') for a in r] for r in ((0, 45, 90, 135), (180, -135, -90, -45))], OUT / 'head_eight_sides.png')
if 'five' in want:
    r1, r2 = [], []
    for v, a in enumerate((0, -45, -90, -135, 180)):
        i = f.view(az=a, el=4, at=[0, 0, .98], size=2.12, w=520, h=960, look=L8, ss=2); r1.append(lab(i, f'model {a}°')); q = Image.new('RGB', (520, 960), (74, 80, 88)); s = native(497, v, 846); r2.append(lab(on(q, s, 260 - s.width / 2, 62), f'native frame {v}'))
    grid([r1, r2], OUT / 'body_five_beside_native.png')
if 'three' in want:
    o = [(me(1.0779), 'goblin c2', L8, 'Standing'), (Fig(A / 'mm6/models/mm6_dwa1.glb', A / 'mm6/models/mm6_dwa1_axe_opus.glb', 'Axe', 1.028), 'mm6_dwa1', 0, 'Standing'), (Fig(A / 'mm7/models/mm7_m406.glb', A / 'mm7/models/mm7_m406_sword.glb', 'Sword', 1.19), 'mm7_m406', 0, 'Standing'), (Fig(A / 'mm8/models/mm8_m456.glb', A / 'mm8/models/mm8_m456_sword.glb', 'Sword', 1.1176), 'mm8_m456', 0, 'Standing')]
    grid([[lab(g.view(az=a, el=4, at=[0, 0, 1.03], size=2.2, w=640, h=960, look=k, ss=2), n) for g, n, k, c in o] for a in (-30,)] + [[lab(g.view(az=a, el=4, at=[0, 0, 1.03], size=2.2, w=640, h=960, look=k, ss=2), n + ' from behind') for g, n, k, c in o] for a in (150,)], OUT / 'beside_three_accepted.png')
if 'materials' in want:
    d = Fig(A / 'mm6/models/mm6_dwa1.glb', A / 'mm6/models/mm6_dwa1_axe_opus.glb', 'Axe', 1.028); m = Fig(A / 'mm7/models/mm7_m406.glb', A / 'mm7/models/mm7_m406_sword.glb', 'Sword', 1.19); q = me(1.0779); V = lambda g, az, el, at, k=0, s=.36: g.view(az=az, el=el, at=at, size=s, w=600, h=600, look=k)
    c = lambda n, i: lab(i, n); G = q.tris('Standing', 0); up = lambda i: q.G[q.nm.index(i)][:3, 3] @ C * 1.0779; h1, h2 = up('B_L_Hand'), up('B_R_Hand'); sw = q.tris('Standing', 0)[-1][2].reshape(-1, 3); e = sw[np.argmin(sw[:, 0])]
    rows_ = [[c('skin, face', V(q, -20, 0, [0, -.1, 1.75], L8)), c('skin, upper arm', V(q, 75, 0, [.24, 0, 1.40], L8)), c('tooled hide', V(q, 8, 0, [0, -.1, 1.32], L8)), c('knit and hem', V(q, 5, 0, [.08, -.1, .78], L8))],
             [c('fleece', V(q, 40, 8, [.2, -.05, 1.49], L8)), c('belt and buckle', V(q, 0, -4, [-.04, -.15, 1.03], L8)), c('bracer and hand', V(q, 50, 5, h1, L8)), c('tooled boot', V(q, 60, 5, [.17, -.02, .28], L8))],
             [c('blade', V(q, -5, 8, (e + [.14, 0, -.02]), L8)), c('iron sleeve, shaft', V(q, -5, 5, (e + [.42, 0, -.08]), L8)), c('topknot', V(q, 110, 8, [0, .12, 1.88], L8)), c('back', V(q, 180, 0, [0, .1, 1.30], L8))],
             [c('mm6_dwa1 face', V(d, -20, 0, [0, -.1, 1.27])), c('mm6_dwa1 trunk', V(d, 8, 0, [0, -.1, .85])), c('mm6_dwa1 arm', V(d, 75, 0, [.28, 0, .92])), c('mm6_dwa1 boot', V(d, 40, 5, [.13, -.05, .20]))],
             [c('mm7_m406 face', V(m, -20, 0, [0, -.1, 1.87])), c('mm7_m406 trunk', V(m, 8, 0, [0, -.1, 1.50])), c('mm7_m406 arm', V(m, 75, 0, [.28, 0, 1.45])), c('mm7_m406 leg', V(m, 20, 5, [.13, -.05, .45]))]]
    grid(rows_[:3], OUT / 'materials_one_metre.png'); grid(rows_[3:], OUT / 'materials_accepted_one_metre.png')
if 'looks' in want:
    for nm, v, a in (('front', 0, 0), ('back', 4, 180)):
        r1, r2 = [], []
        for i, p in enumerate(PAL): q = Image.new('RGB', (280, 560), (74, 80, 88)); s = native(p, v, 520); r1.append(lab(on(q, s, 140 - s.width / 2, 24), f'palette {p}')); r2.append(lab(f.view(az=a, el=4, at=[0, 0, .98], size=2.0, w=280, h=560, look=i, ss=3), f"7m452_{'abc'[i // 3]}{i % 3 + 1}"))
        grid([r1, r2], OUT / f'nine_looks_{nm}.png')
if 'corpse' in want: grid([[f.view('Dead', 0, az=a, el=e, at=t, size=s, w=640, h=560, look=L8) for a, e, t, s in r] for r in (((0, 55, [0, 0, .1], 2.4), (90, 20, [0, 0, .15], 2.4), (-90, 20, [0, 0, .15], 2.4)), ((180, 25, [0, 0, .15], 2.0), (30, 60, [0, .75, .15], .8), (-60, 25, [0, 0, .15], .9)))], OUT / 'corpse.png')
if 'film' in want:
    F = P / 'work/film/attack_b'; F.mkdir(parents=True, exist_ok=True); fr = []
    for i in range(49):
        im = grid([[f.view('Attack', i / 30, az=0, el=4, at=[0, -.5, 1.05], size=2.9, w=640, h=800, look=L8, ss=2), f.view('Attack', i / 30, az=-90, el=4, at=[0, -.5, 1.05], size=2.9, w=880, h=800, look=L8, ss=2)]]); im.save(F / f'a_{i:03d}.png'); fr.append(im)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '2', '-framerate', '30', '-i', str(F / 'a_%03d.png'), '-pix_fmt', 'yuv420p', '-crf', '17', str(OUT / 'attack.mp4')], check=True); grid([[fr[i].resize((570, 300)) for i in r] for r in ((0, 8, 14, 18), (20, 22, 24, 26), (28, 32, 38, 46))], OUT / 'attack_frames.png')
