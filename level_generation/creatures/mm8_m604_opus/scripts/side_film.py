"""Former and new Attack side by side at true speed, twice, from the side and from the victim: side_film.py <old clips.npz> <new clips.npz> <out.mp4>. The shorter clip waits in the stand."""
import sys, subprocess
from PIL import Image, ImageDraw
import strip as S
from geo import *
import rt
r = rt.Rig('work/rig.npz'); a = sys.argv; D = [np.load(P / x) for x in a[1:3]]; N = max(len(d['Attack|R']) for d in D) + 8; res = 420; T = P / 'work/tmp/film_ab'; T.mkdir(exist_ok=True); cols = []
for d, lab in zip(D, ('former', 'new')):
    n = len(d['Attack|R']); X, F, C = S.scene(r, d, 'Attack', np.arange(n)); cells = {}
    for k, (az, el, ps) in enumerate(((-90, 4, 0), (-8, 4, 3.0))):
        for f in range(n): im = view(X[f], F, C, az, el, np.array([0, -.35, 1.1]), 3.2, res, persp=ps, wh=1., cull=True); cells[k, f] = (np.clip(im, 0, 1) * 255).astype('u1')
    cols.append((n, cells, lab))
for f in range(N):
    im = Image.fromarray(np.concatenate([np.concatenate([c[k, min(f, n - 1)] for k in (0, 1)], 1) for n, c, _ in cols], 0)); g = ImageDraw.Draw(im); [g.text((8, 6 + i * res), f'{lab}  {min(f, n - 1) / 30:.2f} s', fill=(255, 235, 140)) for i, (n, _, lab) in enumerate(cols)]; im.crop((0, 0, im.width // 2 * 2, im.height // 2 * 2)).save(T / f'f_{f:03d}.png')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '2', '-framerate', '30', '-i', str(T / 'f_%03d.png'), '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', a[3]], check=True); print('film', a[3])
