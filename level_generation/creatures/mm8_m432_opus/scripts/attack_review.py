"""attack_review.py <old clips.npz> <new clips.npz>: the Attack on the rigged game mesh, old above and new below, from the side and from the player's eye: strips of every second frame, the moment of the hit, and a film at game speed (three times), then at a third of it -> review/shoulders/. The old one is drawn without the cloth shoulders it did not have."""
import subprocess, sys
from posed import *
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import get_context
O = P / 'review/shoulders'; O.mkdir(parents=True, exist_ok=True); C_ = [{k: z[k] for k in ('Attack|R', 'Attack|p')} for z in map(np.load, sys.argv[1:3])]; HIT = 17; EYE = 160 / 143.97; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
BARE = [x for x in PARTS if not str(x).startswith('Shoulder')]
def at(c, t):                                              # between two frames as the game does it
    R, p = c['Attack|R'], c['Attack|p']; f = min(t * 30, len(R) - 1); i = min(int(f), len(R) - 2); w = f - i; q = slerpR(R[i], R[i + 1], np.full(NJ, w)); return meshes(q, p[i] * (1 - w) + p[i + 1] * w, only=BARE if c is C_[0] else None)
eye = lambda c, t: shot.view(at(c, t), (0, -1, 0), persp=((0, -2.35, EYE), (0, 0, 1.05), 66), h=560, ao=4); side = lambda c, t: shot.view(at(c, t), shot.DIR['left'], center=(0, -.40, 1.15), wide=3.1, h=560, ao=4)
def tag(a, s, hot=False): i = Image.fromarray(np.asarray(a)).resize((480, 480), Image.LANCZOS); ImageDraw.Draw(i).text((10, 8), s, font=FT, fill=(200, 30, 20) if hot else (25, 25, 25)); return np.asarray(i)
def cell(j): v, k, f = j; return tag((side, eye)[v](C_[k], f / 30), f"{('old', 'new')[k]}  f{f}  {f / 30:.2f}" + ('  HIT' if f == HIT else ''), f == HIT)
def frame(t): return np.asarray(shot.vcat([shot.hcat([tag(side(c, t), w), tag(eye(c, t), f'{t:.2f}' + ('  HIT' if abs(t - HIT / 30) < .02 else ''), abs(t - HIT / 30) < .02)], 4) for w, c in (('old', C_[0]), ('new', C_[1]))])).astype(np.uint8)
ts = [k / 60 for _ in range(3) for k in range(97)] + [k / 180 for k in range(289)]; u = sorted({round(t * 180) for t in ts})
with get_context('fork').Pool(6) as q:
    for n, v in (('side', 0), ('player_eye', 1)):
        for part, fr_ in (('1', [1, 3, 5, 7, 9, 11, 13, 14, 15, 16, 17, 18]), ('2', [19, 20, 21, 23, 25, 27, 30, 33, 36, 39, 42, 45])): J = [(v, k, f) for r in (fr_[:6], fr_[6:]) for k in (0, 1) for f in r]; X_ = q.map(cell, J); shot.save(shot.vcat([shot.hcat(X_[i:i + 6], 4) for i in range(0, 24, 6)]), O / f'strip_{n}_{part}.png')
    X_ = q.map(cell, [(1, k, f) for k in (0, 1) for f in range(15, 20)]); shot.save(shot.vcat([shot.hcat(X_[:5], 4), shot.hcat(X_[5:], 4)]), O / 'hit_player_eye.png')
    if 'nofilm' not in sys.argv: c = dict(zip(u, q.map(frame, [k / 180 for k in u], 4)))
if 'nofilm' in sys.argv: sys.exit()
a = c[0]; h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; f = O / 'attack_old_new.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(f)], stdin=subprocess.PIPE)
for t in ts: p.stdin.write(c[round(t * 180)][:h, :w].tobytes())
p.stdin.close(); print(f, p.wait())
