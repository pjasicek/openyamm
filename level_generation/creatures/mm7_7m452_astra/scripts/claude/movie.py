"""movie.py <out.mp4> <cell> <clip> <rig:bill:clips[:label]> [more sources…] [--views 0:4,45:6,...] [--path] [--slow 5] [--loops 2] [--size 2.6] [--eye]
Film of one clip: a row per source, a column per view (all sources in step), first at normal speed, then slow. az 0 front, 90 his left, 270 his right; --eye adds what the victim sees
(eye 1.45 m high, the hit distance away). --path draws the way of the hook's tip (yellow) and of both hands (red left, green right)."""
from kit import *
import subprocess
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]
def opt(k, d=None, flag=False):
    if k not in a: return False if flag else d
    i = a.index(k); v = True if flag else a[i + 1]; del a[i:i + (1 if flag else 2)]; return v
views = opt('--views', '0:4,45:6,315:6,90:4,270:4,0:75').split(','); way = opt('--path', flag=True); slow = int(opt('--slow', '5')); loops = int(opt('--loops', '2')); size = float(opt('--size', '2.7')); eye = opt('--eye', flag=True); up = float(opt('--up', '1.0')); cols = int(opt('--cols', '0')); hit = float(opt('--hit', '0'))
out, cell, clip = a[0], int(a[1]), a[2]; views += ['eye'] * bool(eye); src = []; ft = ImageFont.load_default(16)
for s in a[3:]:
    q = s.split(':'); body, bill = Rig(q[0]), Rig(q[1]); f, c = (q[2].split('@') + [clip])[:2]; r, p = clips(f)[c]; j = bill.names.index('Sword') if hasattr(bill, 'names') else 0; bn = body.names; bv = bill.v; ref = bv[bv[:, 0].argmin()] if False else None
    F = np.vstack([body.f, bill.f + len(body.v)]); col = np.vstack([colours(body), colours(bill)]); S = bn.index('Sword'); hv = bill.skin(np.stack([bill.R[i] if i < len(bill.R) else np.eye(3) for i in range(len(bill.names))]), bill.pos) if False else bill.v
    src.append((body, bill, F, col, r, p, S, q[3] if len(q) > 3 else ''))
n = len(src[0][4]); lab = {0: 'front', 45: 'left 3/4', 315: 'right 3/4', 90: 'his left', 270: 'his right', 180: 'back'}
def sword(b, r, p, S): return b.v @ r[S].T + p[S] if abs(b.v).max() < 2 and not np.any(np.abs(b.R[S] - np.eye(3)) > 9) else None
tmp = P / 'work/tmp/movie'; tmp.mkdir(exist_ok=True); nc = cols or len(views); pics = []
for i in range(n):
    rows = []
    for body, bill, F, col, r, p, S, lb in src:
        V = np.vstack([body.skin(r[i], p[i]), sword(bill, r[i], p[i], S)]); cells = []
        if not hasattr(body, 'way'):
            t = bill.v; k = np.linalg.norm(t, axis=1).argmax(); body.way = [np.stack([t[k] @ r[q, S].T + p[q, S] for q in range(n)])] + [p[:, body.names.index(f'B_{s}_Hand')] for s in 'LR']
        for v in views:
            if v == 'eye': im = fast.draw(V, F, col, 0, 2, [0, -1.2, 1.40], 2.0, cell, 2, persp=1.25)
            else: az, el = [float(x) for x in v.split(':')[:2]]; at = [0, -.25, up]; im = fast.draw(V, F, col, az, el, at, size, cell, 2, persp=7.)
            pic = Image.fromarray((im * 255).astype('u1')); d = ImageDraw.Draw(pic); d.text((5, 3), f"{lb + '  ' if lb else ''}{'from above' if v.endswith(':75') else 'eye of the victim' if v == 'eye' else lab.get(int(float(v.split(':')[0])) % 360, v)}", fill=(235, 235, 235), font=ft)
            if v == views[0]: d.text((5, cell - 24), f'{i / 30:.2f} s' + ('  HIT' if hit and abs(i / 30 - hit) < .02 else ''), fill=(255, 230, 60), font=ft)
            if way and v != 'eye':
                R_, u_, D_ = fast.view_axes(az, el); X = lambda q: (lambda w: (cell / 2 + (w @ R_) * cell / size * 7 / (7 - w @ D_), cell / 2 - (w @ u_) * cell / size * 7 / (7 - w @ D_)))(np.asarray(q) - at)
                for w, c_ in zip(body.way, ((255, 220, 40), (255, 110, 90), (90, 230, 140))): d.line([tuple(map(float, X(q))) for q in w[:i + 1]] * (2 if i == 0 else 1), fill=c_, width=2)
            cells.append(np.array(pic))
        while len(cells) % nc: cells.append(np.zeros_like(cells[0]))
        rows += [np.concatenate(cells[k:k + nc], 1) for k in range(0, len(cells), nc)]
    pics.append(np.vstack(rows))
h, w = pics[0].shape[:2]; h, w = h // 2 * 2, w // 2 * 2; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
seq = list(range(n)) * loops + [i for i in range(n) for _ in range(slow)] * (slow > 1)
for i in seq: ff.stdin.write(pics[i][:h, :w].tobytes())
ff.stdin.close(); ff.wait(); print('FILM', out, w, h, len(seq) / 30, 's')
