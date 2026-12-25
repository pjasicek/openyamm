"""Film at game speed without frames on the disk. movie.py <out.mp4> "Clip:repeat:view,view[:hold seconds]" ... [res=540] [size=2.6]; views as in film.py (az/el or a name). 30 frames a second, every clip as long as in the game."""
import subprocess, sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
from multiprocessing import get_context
G = Fig(); NAMED = {'front': (0, 3), 'tqr': (40, 5), 'left': (90, 3), 'right': (-90, 3), 'back': (180, 5), 'btq': (140, 8), 'top': (0, 80), 'high': (30, 40)}; opt = dict(a.split('=') for a in sys.argv[2:] if '=' in a); R = int(opt.get('res', 540)); size = float(opt.get('size', 2.6)); jobs = []
for a in [x for x in sys.argv[2:] if '=' not in x]:
    q = a.split(':'); n = G.n(q[0]); views = [NAMED[v] if v in NAMED else tuple(map(float, v.split('/'))) for v in q[2].split(',')]
    for _ in range(int(q[1])): jobs += [(q[0], f, views) for f in range(n)] + [(q[0], n - 1, views)] * int(float(q[3] if len(q) > 3 else .3) * 30)
def frame(j):
    c, f, views = j; X, F, col, _ = G.at(c, f, None); im = np.concatenate([fast.draw(X, F, 1 - (1 - col) ** 1.8, az, el, np.array([0, -.15, .95]), size, R) for az, el in views], 1); im = Image.fromarray((im * 255).astype('u1')); ImageDraw.Draw(im).text((6, 5), f'{c}  {f / 30:.2f} s', fill=(255, 255, 255)); return np.asarray(im).tobytes()
keys = sorted({(c, f, tuple(v)) for c, f, v in jobs}); w = R * max(len(v) for _, _, v in jobs); p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{R}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as pool: B = dict(zip(keys, pool.map(frame, [(c, f, list(v)) for c, f, v in keys], 4)))
for c, f, v in jobs: p.stdin.write(B[(c, f, tuple(v))])
p.stdin.close(); print('FILM', sys.argv[1], len(jobs) / 30, 's, exit', p.wait())
