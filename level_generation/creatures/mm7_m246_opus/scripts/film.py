"""Film strips without Blender. film.py <out name> <clip> [n=10] [at=t0,t1,..] [rows=front,right,handf,handr,...] [S=220]; hand rows follow a hand:
r|l + f front, r right, l left, b back, t top. tq=35, body rows: front,left,right,back,tq,tqr,top."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image, ImageDraw
A = [x for x in sys.argv[1:] if '=' not in x]; K = dict(x.split('=') for x in sys.argv[1:] if '=' in x); c = np.load(P / 'work/clips.npz'); BODY = {'front': (0, 4), 'left': (90, 4), 'right': (-90, 4), 'back': (180, 4), 'tq': (35, 8), 'tqr': (-35, 8), 'btq': (145, 8), 'top': (20, 50)}; HV = {'f': (0, 5), 'r': (-90, 5), 'l': (90, 5), 'b': (180, 5), 't': (-20, 65), 'q': (-45, 20)}
def strip(clip, out, n=10, at=None, rows='front,right,rf,rr', S=220, size=2.35):
    R, p = c[clip + '|R'], c[clip + '|p']; fr = [min(len(R) - 1, round(float(x) * 30)) for x in at.split(',')] if at else np.unique(np.linspace(0, len(R) - 1, n).round().astype(int)); rows = rows.split(','); im = np.zeros((len(rows) * S, len(fr) * S, 3), 'f4')
    for i, f in enumerate(fr):
        b, s = skin(R[f], p[f]); q = p[f, ix['B_Pelvis']]
        for r, w in enumerate(rows):
            if w in BODY: az, el = BODY[w]; o, z = [q[0], q[1], 1.0], size
            else: az, el = HV[w[1]]; o, z = p[f, ix['B_R_Hand' if w[0] == 'r' else 'B_L_Hand']], .62
            im[r * S:(r + 1) * S, i * S:(i + 1) * S] = render(b, s, az, el, o, z, S)
    im = Image.fromarray((im * 255).astype('u1')); d = ImageDraw.Draw(im); [d.text((i * S + 4, 3), f'{clip} {f / 30:.2f}s f{f}', fill=(255, 255, 160)) for i, f in enumerate(fr)]; im.save(P / f'review/{out}.png'); print(P / f'review/{out}.png', im.size)
if __name__ == '__main__':
    o = A[0]; a = {k: int(v) if k in ('n', 'S') else float(v) if k == 'size' else v for k, v in K.items()}
    for x in A[1:]: strip(x, o if len(A) == 2 else f'{o}_{x}', **a)
