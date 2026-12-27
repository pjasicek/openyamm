"""Old and new clips side by side: movie_ab.py <out.mp4> <old clips in work/, without .npz> <new> Clip:repeats ... ; each clip at game speed, then four times slower. Columns: front old, front new, side old, side new. strip=<png>: a sheet of the lower body instead (every frame), first clip only."""
import subprocess, sys; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
from multiprocessing import get_context
opt = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); A = [a for a in sys.argv[2:] if '=' not in a]; FG = [Fig(clips=A[0]), Fig(clips=A[1])]; W_, H_ = 400, 600; jobs = []
def draw(k, c, t, az, el, size=2.5, at=(0, -.15, .95), R=H_):
    G = FG[k]; f = int(t); u = t - f; X, F, col, _ = G.at(c, f, None); X = X * (1 - u) + G.at(c, f + 1, None)[0] * u if u else X; return fast.draw(X, F, 1 - (1 - col) ** 1.8, az, el, np.array(at), size, R)
def frame(j):
    c, t, slow = j; ims = [draw(k, c, t, *v)[:, (H_ - W_) // 2:(H_ + W_) // 2] for v in ((0, 3), (90, 3)) for k in (0, 1)]; im = Image.fromarray((np.concatenate(ims, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
    for i, l in enumerate(('front, OLD', 'front, NEW', 'side, OLD', 'side, NEW')): d.text((i * W_ + 8, 6), l, fill=(255, 235, 120) if i % 2 else (255, 255, 255))
    d.text((8, 22), f'{c} {t / 30:.2f} s' + ('  quarter speed' if slow else '  game speed'), fill=(255, 255, 255)); return np.asarray(im).tobytes()
if __name__ == '__main__':
    if 'strip' in opt:
        c = A[2].split(':')[0]; n = FG[0].n(c); fr = list(range(0, n, int(opt.get('step', 1)))); rows = []
        for v in ((0, 3), (90, 3)):
            for k in (0, 1): rows.append(np.concatenate([draw(k, c, f, *v, 1.5, (0, -.10, .55), 300)[:, 50:250] for f in fr], 1))
        im = Image.fromarray((np.concatenate(rows, 0) * 255).astype('u1')); d = ImageDraw.Draw(im); [d.text((i * 200 + 4, 4), f'f{f}', fill=(255, 255, 255)) for i, f in enumerate(fr)]; [d.text((4, r * 300 + 16), l, fill=(255, 235, 120)) for r, l in enumerate(('old', 'new', 'old', 'new'))]; im.save(opt['strip']); print(opt['strip'], im.size); sys.exit()
    for a in A[2:]:
        c, r = a.split(':'); n = FG[0].n(c); loop = c in ('Walking', 'Jog'); L = n - 1 if loop else n; hold = 0 if loop else 12
        jobs += ([(c, float(f), 0) for f in range(L)] + [(c, n - 1., 0)] * hold) * int(r); jobs += ([(c, f / 4, 1) for f in range(L * 4 - (0 if loop else 3))] + [(c, n - 1., 1)] * hold) * (2 if loop else 1)
    keys = sorted(set(jobs)); p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_ * 4}x{H_}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as pool: B = dict(zip(keys, pool.map(frame, keys, 4)))
    for j in jobs: p.stdin.write(B[j])
    p.stdin.close(); print('FILM', sys.argv[1], round(len(jobs) / 30, 1), 's, exit', p.wait())
