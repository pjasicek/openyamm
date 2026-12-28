"""The clip in the game beside the three bare library shots on the same body: donorfilm.py <out.mp4> (normal speed, then one fifth) and a still strip beside it"""
import sys, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import *
from rast import view
from PIL import Image, ImageDraw
OUT = Path(sys.argv[1]); R = 400; TS = np.linspace(0, 1.9, 115); COLS = [('D', 'chosen: raise of M, recoil of R, by hand'), ('M', 'donor M'), ('R', 'donor R'), ('L', 'donor L')]
f = np.vstack([F, bf + len(V)]); vc = np.zeros((len(V) + len(bow), 3)); vc[f] = a([list(bytes.fromhex(c)) for c in np.r_[colors, bc]])[:, None, :] / 255.
def cell(t, c, name, az, p):
    m = pose('Attack', t, c); v = np.vstack([skin_pose(m), bow @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]]); im = Image.fromarray((np.clip(view(v * [1, -1, 1], f, vc, az, -2 if p else 0, a([-30, -90, 720.]), 1780, R, ss=1, persp=p, bg=(.44, .45, .46)), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((6, 4), f'{name}  {t:.3f} s' + ('   RELEASE' if abs(t - 1.05) < .004 else ''), fill=(255, 226, 60)); return np.asarray(im)
def page(t): return np.vstack([np.hstack([cell(t, c, n, az, p) for c, n in COLS]) for az, p in ((0, 2400), (-90, 0))])
if __name__ == '__main__':
    for c, _ in COLS: pose('Attack', 0, c)                      # solve the hair once before the workers start
    with ProcessPoolExecutor(8) as ex: pages = list(ex.map(page, TS))
    h, w = pages[0].shape[:2]; q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-pix_fmt', 'yuv420p', str(OUT)], stdin=subprocess.PIPE)
    for p in pages + [pages[-1]] * 20 + [p for p in pages for _ in range(5)]: q.stdin.write(p.tobytes())
    q.stdin.close(); q.wait(); ks = [round(t * 60) for t in (.15, .3, .45, .6, .9, 1.05, 1.1, 1.2, 1.35, 1.55)]
    Image.fromarray(np.vstack([np.hstack([pages[k][r * R:(r + 1) * R, i * R:(i + 1) * R] for k in ks]) for i in range(4) for r in (0, 1)])).resize((2600, 2080)).save(OUT.with_suffix('.png'))
