"""attack_review.py <old.glb> <new.glb> (clay_glb.py files: the game model has no sword in it): strips of every second frame, old above and new below, from the side and from the player's eye, and a film at game speed (then at a third of it) -> review/attack2/"""
import subprocess, sys
from glbpics import *
from PIL import Image, ImageDraw, ImageFont
O = P / 'review/attack2'; O.mkdir(parents=True, exist_ok=True); g = [G_(x) for x in sys.argv[1:3]]; H = 160 / 116.61; shot.COL.update(plate1=(.13, .14, .15), legsteel=(.12, .13, .14)); FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
eye = lambda q, t: q.persp('Attack', t, (0, -2.35, H), (0, 0, 1.05), 62, 640, 640); side = lambda q, t: q.view('Attack', t, 'left', center=(0, -.45, 1.2), wide=2.9, h=640)
def tag(a, s, hot=False): i = Image.fromarray(np.asarray(a)).resize((480, 480), Image.LANCZOS); ImageDraw.Draw(i).text((10, 8), s, font=FT, fill=(200, 30, 20) if hot else (25, 25, 25)); return np.asarray(i)
for n, v in (('side', side), ('player_eye', eye)):
    for part, fr in (('1', range(0, 23, 2)), ('2', range(24, 47, 2))):      # two sheets of twelve frames, six in a row
        fr = list(fr); shot.save(shot.vcat([shot.hcat([tag(v(q, f / 30), f'{w}  f{f}  {f / 30:.2f}' + ('  HIT' if f == 18 else ''), f == 18) for f in r], 4) for r in (fr[:6], fr[6:]) for w, q in (('old', g[0]), ('new', g[1]))]), O / f'strip_{n}_{part}.png')
shot.save(shot.vcat([shot.hcat([tag(eye(q, f / 30), f'{w}  f{f}' + ('  HIT' if f == 18 else ''), f == 18) for f in range(16, 21)], 4) for w, q in (('old', g[0]), ('new', g[1]))]), O / 'hit_player_eye.png')
def frame(t): return np.asarray(shot.vcat([shot.hcat([tag(side(q, t), w), tag(eye(q, t), f'{t:.2f}' + ('  HIT' if abs(t - .6) < .02 else ''), abs(t - .6) < .02)], 4) for w, q in (('old', g[0]), ('new', g[1]))])).astype(np.uint8)
from multiprocessing import get_context
ts = [k / 60 for _ in range(3) for k in range(97)] + [k / 180 for k in range(289)]; u = sorted({round(t * 180) for t in ts})
with get_context('fork').Pool(8) as q: c = dict(zip(u, q.map(frame, [k / 180 for k in u], 4)))
a = c[0]; h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; f = O / 'attack_old_new.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(f)], stdin=subprocess.PIPE)
for t in ts: p.stdin.write(c[round(t * 180)][:h, :w].tobytes())
p.stdin.close(); print(f, p.wait())
