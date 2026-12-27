"""strip.py <work/npz> <out.png> <clip,..> [n=12] [views=front,left] [res=230] [size=2.0] [follow=B_R_Hand] [frames=a-b] [persp=0] [cols=n]: film strips of the skinned game mesh, frame numbers on them."""
import sys
from PIL import Image, ImageDraw
import rt
from geo import *
V = dict(front=(0, 0), left=(90, 0), right=(-90, 0), back=(180, 0), tq=(-35, 5), tql=(35, 5), top=(0, 60))
a = sys.argv; o = dict(x.split('=', 1) for x in a[4:]); r = rt.Rig('work/rig.npz'); d = np.load(P / f'work/{a[1]}.npz'); col = r.g['col'][r.g['part']]; F = r.g['f']; n = int(o.get('n', 12)); res = int(o.get('res', 230)); size = float(o.get('size', 1.85)); rows = []; SK = o.get('skip', ''); F = F[~np.isin([str(x).split('.')[0] for x in r.g['parts'][r.g['part'][F[:, 0]]]], SK.split(','))]; PT_ = tint(None, kinds=r.g['parts'][r.g['part'][F[:, 0]]], cloth=True)
import knife as KN
KG = list(KN.parts(False).values()); KNF = 'noknife' not in o; nv = len(r.V)
if KNF:
    fk, ck = [], []
    for x, f_, c_ in KG: f_ = tri(f_); fk.append(f_ + nv); ck.append(np.tile(c_, (len(f_), 1))); nv += len(x)
    col = np.asarray(col); vc = col.shape[0] == len(r.V); F0 = len(F); F = np.vstack([F] + fk); col = np.vstack([col] + [np.tile(c_, (len(x), 1)) for x, f_, c_ in KG]); REST = np.vstack([r.g['v']] + [KN.tucked(x) for x, _, _ in KG]); PT_ = tint(None, kinds=np.r_[r.g['parts'][r.g['part'][F[:F0, 0]]].astype(str), np.full(len(F) - F0, 'Knife')], cloth=True)
else: REST = r.g['v']
LIN = np.r_[np.array(['lining' in str(x) for x in r.g['parts'][r.g['part'][r.g['f'][:, 0]]]])[~np.isin([str(x).split('.')[0] for x in r.g['parts'][r.g['part'][r.g['f'][:, 0]]]], SK.split(','))], np.zeros(len(F), bool)][:len(F)]
for c in (sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}) if a[3] == 'all' else a[3].split(',')):
    KX = np.vstack([kx for kx, _, _ in KG]); R, p = d[c + '|R'], d[c + '|p']; f0, f1 = map(int, o['frames'].split('-')) if 'frames' in o else (0, len(R) - 1); fr = np.unique(np.linspace(f0, f1, n).round().astype(int)); X = r.skin(R[fr], p[fr]); X = np.concatenate([X, np.einsum('nab,vb->nva', d[c + '|KR'][fr], KX) + d[c + '|Kp'][fr][:, None]], 1) if KNF else X
    for v in o.get('views', 'front,left').split(','):
        cells = []; az, el = V[v] if v in V else map(float, v.split(':'))
        for i, f in enumerate(fr):
            at = p[f, r.ix[o['follow']]] if 'follow' in o else (p[f, 0] * [1, 1, 0] + [0, 0, .82]) if 'walk' in o else np.array([p[0, 0, 0], p[0, 0, 1], .82]); im = view(X[i], drawn(X[i], F, LIN, az, el, at, float(o.get('persp', 0))), col, az, el, at, size, res, persp=float(o.get('persp', 0)), wh=float(o.get('wh', .8)), cull='cull' in o, paint=PT_, rest=REST); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im); g.text((4, 3), f'{c} {f}' if i == 0 else str(f), fill=(255, 235, 140)); cells.append(np.asarray(im))
        rows.append(np.concatenate(cells, 1))
w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows], 0)).save(P / a[2]); print(P / a[2])
