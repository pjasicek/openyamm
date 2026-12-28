"""look_pics.py: the worst frames of look_sweep.py as pictures (clay colours) -> review/stopB/look_sweep.png. Columns: no look, half way, the worst turn; front of the head and the side the turn goes to."""
from look_sweep import *
from geo import view
import eyeball
from PIL import Image, ImageDraw
GC = np.load(P / 'work/rig_cover.npz', allow_pickle=True); CV, FC = GC['cover_v'], GC['f']; KS = GC['parts'][GC['part'][FC[:, 0]]].astype(str); dup = lambda a: np.concatenate([a, a[CV]])
def pc(p, i, c): c = np.array(c, float); e = KS[i] == 'Eye'; c[e] = eyeball.paint(p[e]); return c
rows = []
for c, f, y, b in (('Fidget', 26, -18, 6), ('Attack', 22, 18, -6), ('Attack', 26, 18, 3), ('Attack', 32, 18, 6), ('Hit', 8, 18, 6), ('Walking', 24, 18, -3), ('Sprint', 11, 18, 6)):
    cells = []
    for k in (0, .55, 1):
        R, p = look(d[c + '|R'][f], d[c + '|p'][f], share(y * k, b * k)); X = r.skin(R[None], p[None])[0]
        for az in ((20 if y > 0 else -20, 150 if y > 0 else 210) if k != .55 else (20 if y > 0 else -20,)):
            im = view(dup(X), FC, GC['col'][GC['part']], az, 12, p[hd] - [0, 0, .08], 1.1, 420, paint=pc, rest=dup(r.V), cull=True); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1') if im.dtype != np.uint8 else im); ImageDraw.Draw(im).text((6, 6), f'{c} {f / 30:.2f}s yaw {y * k:.0f} pitch {b * k:.0f}', fill=(255, 230, 140)); cells.append(np.asarray(im))
    rows.append(np.concatenate(cells, 1))
Image.fromarray(np.concatenate(rows, 0)).save(P / 'review/stopB/look_sweep.png')
