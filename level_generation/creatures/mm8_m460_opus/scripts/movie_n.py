"""Several versions of a clip side by side: movie_n.py <out.mp4> <label=clips in work/, without .npz> ... Clip:repeats ... ; upper row front, lower row side; game speed, then quarter speed. No frames on disk."""
import subprocess, sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
from multiprocessing import get_context
V = [a.split('=', 1) for a in sys.argv[2:] if '=' in a]; A = [a for a in sys.argv[2:] if '=' not in a]; FG = [Fig(clips=v[1]) for v in V]; S = 480
def draw(k, c, t, az):
    G = FG[k]; f = int(t); u = t - f; X, F, col, _ = G.at(c, f, None); X = X * (1 - u) + G.at(c, f + 1, None)[0] * u if u else X; sz, at = (2.2, (0, -.12, 1.0)) if c != 'Death' else (3.0, (0, -.25, 1.05)); return fast.draw(X, F, 1 - (1 - col) ** 1.8, az, 3, np.array(at), sz, S)
def frame(j):
    c, t, slow = j; im = Image.fromarray((np.concatenate([np.concatenate([draw(k, c, t, az) for k in range(len(V))], 1) for az in (0, 90)], 0) * 255).astype('u1')); d = ImageDraw.Draw(im); [d.text((k * S + 8, 6), v[0].upper(), fill=(255, 235, 120)) for k, v in enumerate(V)]; d.text((8, 22), f'{c} {t / 30:.2f} s' + ('  quarter speed' if slow else '  game speed'), fill=(255, 255, 255)); return np.asarray(im).tobytes()
if __name__ == '__main__':
    jobs = []
    for a in A:
        c, r = a.split(':'); n = FG[0].n(c); loop = c in ('Walking', 'Jog'); L = n - 1 if loop else n; hold = 0 if loop else 12
        jobs += ([(c, float(f), 0) for f in range(L)] + [(c, n - 1., 0)] * hold) * int(r) + ([(c, f / 4, 1) for f in range(L * 4 - (0 if loop else 3))] + [(c, n - 1., 1)] * hold) * (3 if loop else 1)
    keys = sorted(set(jobs)); p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{S * len(V)}x{S * 2}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool: B = dict(zip(keys, pool.map(frame, keys, 4)))
    for j in jobs: p.stdin.write(B[j])
    p.stdin.close(); print('FILM', sys.argv[1], round(len(jobs) / 30, 1), 's, exit', p.wait())
