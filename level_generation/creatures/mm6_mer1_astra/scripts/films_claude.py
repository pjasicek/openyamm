"""films_claude.py: attack films and strips for STOP A, drawn from the exported GLB with back faces culled. Writes review/claude/stopA/attack_*.{mp4,jpg}, clips.jpg."""
import sys, subprocess; sys.argv = sys.argv[:1]
from boards import *
import re
P_ = D.parent if (D := Path(__file__).resolve().parent) else None; OUT = P_ / 'review/claude/stopC1'
src_ = (D / 'fixclips.py').read_text().split('def local(M)')[0]; ns = {}; exec(src_, ns); OLD = ns['world']('Attack'); NEW = matrices('Attack'); HIT_N, HIT_O = 17, 23
def cell(m, z, S, text=''):
    w = scene(m); im = pic(draw(w, 0, res=S, at=(0, 0, 1.25), size=2.2, persp=2.4) if z == 'v' else draw(w, z, res=S, at=(0, -.17, 1.0), size=2.35)); ImageDraw.Draw(im).text((6, 5), text, font=font(max(13, S // 24)), fill='wheat'); return im
def sheet(rows, f):
    S = rows[0][0].width; o = Image.new('RGB', (S * max(map(len, rows)), S * len(rows)), BG); [o.paste(im, (x * S, y * S)) for y, r in enumerate(rows) for x, im in enumerate(r)]; o.save(f, quality=90); print(f, o.size)
def movie(frames, f, times):
    W_, H_ = frames[0].size; W_, H_ = W_ // 2 * 2, H_ // 2 * 2; q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_}x{H_}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', str(f)], stdin=subprocess.PIPE)
    for i in times: q.stdin.write(frames[i].crop((0, 0, W_, H_)).tobytes())
    q.stdin.close(); assert q.wait() == 0; print(f, W_, H_, len(times))
V6 = [(0, 'front'), (-45, 'his right, three-quarter'), (45, 'his left, three-quarter'), (-90, 'his right side'), (90, 'his left side'), ('v', "victim's eye")]; n = len(NEW); times = (list(range(n)) + [n - 1] * 8) * 3 + [i for i in range(n) for _ in range(5)]
F = []
for i, m in enumerate(NEW):
    o = Image.new('RGB', (1260, 840)); [o.paste(cell(m, z, 420, f'{t}  {i}' + ('  HIT' if i == HIT_N else '')), (k % 3 * 420, k // 3 * 420)) for k, (z, t) in enumerate(V6)]; F.append(o)
movie(F, OUT / 'attack_six_views.mp4', times)
no = len(OLD); idx = [(min(i, no - 1), min(i, n - 1)) for i in range(no + 6)]; F = []
for a, b in idx:
    o = Image.new('RGB', (1680, 480)); [o.paste(cell(m, z, 480 if False else 420, t), (k * 420, 30)) for k, (m, z, t) in enumerate(((OLD[a], 'v', f'before {a}' + (' HIT' if a == HIT_O else '')), (NEW[b], 'v', f'now {b}' + (' HIT' if b == HIT_N else '')), (OLD[a], -90, f'before {a}'), (NEW[b], -90, f'now {b}')))]; F.append(o)
k = len(idx); movie(F, OUT / 'attack_old_new.mp4', list(range(k)) * 3 + [i for i in range(k) for _ in range(5)])
for z, t in (('v', 'victim'), (-90, 'side')): c = [cell(NEW[i], z, 330, f'{i}' + ('  HIT' if i == HIT_N else '')) for i in range(4, 28)]; sheet([c[a:a + 8] for a in range(0, 24, 8)], OUT / f'attack_every_frame_{t}.jpg')
R = []
for r, l, az in (('Standing', [0, 15, 30, 45, 60, 75, 90, 105], 0), ('Fidget', [0, 13, 26, 38, 50, 62, 75, 88], 35), ('Walk2', [0, 4, 8, 12, 16, 20, 24, 28], -90), ('Jog', [0, 2, 5, 8, 10, 12, 15, 18], -90), ('Hit', [0, 2, 4, 8, 12, 16, 20, 26], 35), ('Death', [6, 12, 18, 23, 27, 31, 35, 60], -90)): M = matrices(r); R.append([cell(M[i], az, 330, f'{r} {i}') for i in l])
sheet(R, OUT / 'clips.jpg')
