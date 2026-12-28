"""film_p.py [clip hit]: the painted candidate in films (normal speed twice, then one fifth) and in a strip of every key of the blow; review/claude/stop_b/"""
import subprocess, sys
from stop_b import *
clip, hit = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ('Attack', 20); g = cand(); T_ = g.g.world(clip)[0][-1]; n = round(T_ * 30) + 1; H = 1.95; t = (0, .80, .15)
C = dict(eye=victim(H=2.2, target=(0, .76, .15)), front=cam(0, 5, t, H), right=cam(-90, 4, t, H), left=cam(90, 4, t, H)); s = (480, 480)
F = {v: [label(g.shot(clip, k / 30, c, s, ss=1), f'{v} {k} {k / 30:.2f}' + (' HIT' if k == hit else ''), k == hit) for k in range(n)] for v, c in C.items()}
for a, b in (('eye', 'front'), ('right', 'left')):
    fr = []
    for x, y in zip(F[a], F[b]): im = Image.new('RGB', (960, 480)); im.paste(x, (0, 0)); im.paste(y, (480, 0)); fr.append(im.tobytes())
    o = OUT / f'{clip.lower()}_{a}_{b}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '960x480', '-r', '30', '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '19', str(o)], stdin=subprocess.PIPE); p.stdin.write(b''.join(fr + fr + [f for f in fr for _ in range(5)])); p.stdin.close(); assert p.wait() == 0; print(o, n, 'frames')
if clip == 'Attack':
    ks = list(range(10, 34)); sheet([[F[v][k].resize((320, 320)) for k in ks[i:i + 8]] for i in (0, 8, 16) for v in ('eye', 'right')], OUT / 'attack_every_key.jpg')
