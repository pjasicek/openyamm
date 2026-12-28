"""film.py <glb> <clip> <out.jpg> [k=a:b:step | k=1,2,3] [v=eye,front,right,left,q1,q2,back,top] [hit=20] [h=360] [w=400] [per=8] [H=1.9] [y=.72] [z=0] [mp4=1]
Strip of one clip, one row per view, keys at 30 per second. mp4=1 writes a film of all views at normal speed and then at one fifth."""
import subprocess
from ren import *
a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=') for x in sys.argv[1:] if '=' in x); fig = Fig(a[0]); clip, out = a[1], a[2]; T = fig.world(clip)[0][-1]; n = round(T * 30) + 1; hit = int(o.get('hit', -1)); h, w = int(o.get('h', 360)), int(o.get('w', 400)); H = float(o.get('H', 1.9)); y, z = float(o.get('y', .72)), float(o.get('z', .1))
ks = o.get('k', '::2'); ks = list(range(n))[slice(*[int(q) if q else None for q in ks.split(':')])] if ':' in ks else [int(q) for q in ks.split(',')]
C = dict(eye=victim(H=H * 1.12, target=(0, y - .06, z)), front=cam(0, 6, (0, y, z), H), right=cam(-90, 4, (0, y, z), H), left=cam(90, 4, (0, y, z), H), q1=cam(-45, 6, (0, y, z), H), q2=cam(45, 6, (0, y, z), H), back=cam(180, 6, (0, y, z), H), top=cam(-90, 60, (0, y, z), H)); vs = o.get('v', 'eye,right').split(',')
if o.get('mp4'):
    tmp = P / 'work/film/claude/frames'; tmp.mkdir(parents=True, exist_ok=True); w -= w % 2; h -= h % 2; fr = []
    for k in range(n):
        X, N = fig.pose(fig.at(clip, k / 30)); row = [label(shot(X, N, fig.F, fig.col, C[v], (w, h), 1), f'{v} {k} {k / 30:.2f}', k == hit) for v in vs]; im = Image.new('RGB', (w * len(vs), h)); [im.paste(r, (i * w, 0)) for i, r in enumerate(row)]; fr.append(np.asarray(im).tobytes())
    seq = fr + fr + [f for f in fr for _ in range(5)]; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w * len(vs)}x{h}', '-r', '30', '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '20', out], stdin=subprocess.PIPE); p.stdin.write(b''.join(seq)); p.stdin.close(); p.wait(); print(out, n, 'frames'); sys.exit(p.returncode)
from PIL import ImageDraw as _I
def ground(im, v):                                              # floor=1: the floor as a line in the level views
    if not o.get('floor') or C[v]['persp'] or v not in ('right', 'left'): return im
    e = {'right': 0, 'left': 0}.get(v); yy = h / 2 + y / H * h * np.cos(np.radians(6 if v in ('front', 'back', 'q1', 'q2') else 4 if e is None else 0)); _I.Draw(im).line([(0, yy + .5), (w, yy + .5)], fill=(150, 40, 40)); return im
if o.get('floor'): C['right'], C['left'] = cam(-90, 0, (0, y, z), H), cam(90, 0, (0, y, z), H)
P_ = {k: fig.pose(fig.at(clip, k / 30)) for k in ks}; per = int(o.get('per', 8)); rows = []
for v in vs:
    for i in range(0, len(ks), per): rows.append([label(ground(shot(*P_[k], fig.F, fig.col, C[v], (w, h)), v), f'{v}  k{k}  {k / 30:.2f} s' + ('  HIT' if k == hit else ''), k == hit) for k in ks[i:i + per]])
sheet(rows, out)
