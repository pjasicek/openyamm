"""strip.py <work/npz> <out.png> <clip,..> [n=12] [views=front,left] [res=230] [size=2.0] [follow=B_R_Hand] [frames=a-b] [persp=0] [cols=n]: film strips of the skinned game mesh, frame numbers on them."""
import sys
from PIL import Image, ImageDraw
import rt
from geo import *
V = dict(front=(0, 0), left=(90, 0), right=(-90, 0), back=(180, 0), tq=(-35, 5), tql=(35, 5), top=(0, 60))
a = sys.argv; o = dict(x.split('=', 1) for x in a[4:]); r = rt.Rig('work/rig.npz'); d = np.load(P / f'work/{a[1]}.npz'); col = r.g['col'][r.g['part']]; F = r.g['f']; n = int(o.get('n', 12)); res = int(o.get('res', 230)); size = float(o.get('size', 1.85)); rows = []; SK = o.get('skip', ''); F = F[~np.isin([str(x).split('.')[0] for x in r.g['parts'][r.g['part'][F[:, 0]]]], SK.split(','))]
from paint import paint as PAINT
KS = r.g['parts'][r.g['part'][F[:, 0]]].astype(str); REST = r.g['v']; GV, GF, GC = [], [], []; ng = 0
if 'nogear' not in o:
    for nm in ('Spear', 'Buckler'):
        for k, (x, f_, c_) in Mesh.load(P / f'work/{nm.lower()}.npz').p.items(): t = tri(f_); GV.append((nm, x)); GF.append(t + len(r.V) + ng); GC.append(np.tile(c_, (len(x), 1))); ng += len(x); KS = np.r_[KS, np.full(len(t), nm)]
    F = np.vstack([F] + GF); REST = np.vstack([REST] + [x + [0, 0, 9] for _, x in GV])
col = np.vstack([np.broadcast_to(col, (len(r.V), 3))] + GC); PT_ = PAINT(KS); LIN = np.zeros(len(F), bool)
for c in (sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}) if a[3] == 'all' else a[3].split(',')):
    R, p = d[c + '|R'], d[c + '|p']; f0, f1 = map(int, o['frames'].split('-')) if 'frames' in o else (0, len(R) - 1); fr = np.unique(np.linspace(f0, f1, n).round().astype(int)); X = r.skin(R[fr], p[fr])
    if ng: X = np.concatenate([X] + [np.einsum('nab,vb->nva', R[fr][:, r.ix[nm]], x) + p[fr][:, r.ix[nm]][:, None] for nm, x in GV], 1)
    for v in o.get('views', 'front,left').split(','):
        cells = []; az, el = V[v] if v in V else map(float, v.split(':'))
        for i, f in enumerate(fr):
            at = p[f, r.ix[o['follow']]] if 'follow' in o else (p[f, 0] * [1, 1, 0] + [0, 0, .82]) if 'walk' in o else np.array([p[0, 0, 0], p[0, 0, 1], .82]); im = view(X[i], drawn(X[i], F, LIN, az, el, at, float(o.get('persp', 0))), col, az, el, at, size, res, persp=float(o.get('persp', 0)), wh=float(o.get('wh', .8)), cull='cull' in o, paint=PT_, rest=REST); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im); g.text((4, 3), f'{c} {f}' if i == 0 else str(f), fill=(255, 235, 140)); cells.append(np.asarray(im))
        rows.append(np.concatenate(cells, 1))
w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows], 0)).save(P / a[2]); print(P / a[2])
