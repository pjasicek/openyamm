"""movie.py <npz> <unused folder> <out.mp4>: the attack from the side, three-quarter and the player's eye; three times at game speed (60 fps), then once at a fifth."""
import subprocess, sys
npz, out = sys.argv[1], sys.argv[3]; sys.argv = sys.argv[:1]
from posed import *
from tint import colours
from multiprocessing import get_context
D = dict(np.load(npz)); COL = np.vstack([colours(D['mat'], .45), np.tile([.5, .46, .42], (len(np.load(P / 'work/c/Club.npz')['f']), 1))]); CL = clip('Attack'); N = len(CL[0]); HIT = 57
def frame(i):
    v = pose(D, 'Attack', i); cv, cf = club('Attack', i); n = np.vstack([fit.turned(D['n'], D['j'], D['w'], CL[1][i]), normals(cv, cf)[0]]); v = np.vstack([v, cv]); f = np.vstack([D['f'], cf + len(D['vb'])]); o = []
    for az, el, c, w, ps in ((90, 0, A([0, 1000, 250.]), 3600, 0), (40, 0, A([0, 1000, 250.]), 3400, 0), (0, 9, A([0, 1000, 0.]), 2820, 2400)):
        im = draw(v, f, az, c, w, (520, 520), elev=el, frgb=COL, persp=ps, nrm=n); ImageDraw.Draw(im).text((10, 8), f'{i / 60:.2f} s' + ('  HIT' if abs(i - HIT) < 2 else ''), fill=(200, 20, 20) if abs(i - HIT) < 2 else (30, 30, 30), font_size=22); o.append(np.asarray(im))
    return np.hstack(o)
if __name__ == '__main__':
    with get_context('fork').Pool(6) as q: im = q.map(frame, range(N), 4)
    h, w = im[0].shape[:2]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in list(range(N)) * 3 + [k for k in range(N) for _ in range(5)]: p.stdin.write(im[i].tobytes())
    p.stdin.close(); p.wait(); print(out, N, 'frames')
