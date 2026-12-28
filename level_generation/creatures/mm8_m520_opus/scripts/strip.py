"""strip.py <work/npz> <out.png> <clip,..|all> [n=12] [views=front,left] [res=230] [size=2.0] [follow=B_R_Hand] [frames=a-b] [persp=0] [z=.82] [wh=.8] [skip=Hide,..]: film strips of the skinned game mesh with the boulder, frame numbers on them."""
import sys
from PIL import Image, ImageDraw
import rt, eyeball
from geo import *
V = dict(front=(0, 0), left=(90, 0), right=(-90, 0), back=(180, 0), tq=(-35, 5), tql=(35, 5), top=(0, 60), low=(20, -25))
a = sys.argv; o = dict(x.split('=', 1) for x in a[4:]); r = rt.Rig('work/rig.npz'); d = np.load(P / f'work/{a[1]}.npz'); col = r.g['col'][r.g['part']]; F = r.g['f']; n = int(o.get('n', 12)); res = int(o.get('res', 230)); size = float(o.get('size', 1.95)); rows = []; F = F[~np.isin([str(x) for x in r.g['parts'][r.g['part'][F[:, 0]]]], o.get('skip', '').split(','))]
KS = r.g['parts'][r.g['part'][F[:, 0]]].astype(str); REST = r.g['v']; jb = r.ix.get('Boulder'); BM = None
if (P / 'work/boulder.npz').exists() and jb is not None: bv, bf, bc = Mesh.load(P / 'work/boulder_draw.npz').p['Boulder']; bf = tri(bf); BM = bv
if BM is not None: F = np.vstack([F, bf + len(r.V)]); KS = np.r_[KS, np.full(len(bf), 'Boulder')]; REST = np.vstack([REST, bv + [0, 0, 9]]); col = np.vstack([col, np.tile(bc, (len(bv), 1))])
def PT(p, i, c): c = np.array(c, float); e = KS[i] == 'Eye'; c[e] = eyeball.paint(p[e]); return c
for c in (sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}) if a[3] == 'all' else a[3].split(',')):
    R, p = d[c + '|R'], d[c + '|p']; f0, f1 = map(int, o['frames'].split('-')) if 'frames' in o else (0, len(R) - 1); fr = np.unique(np.linspace(f0, f1, n).round().astype(int)); X = r.skin(R[fr], p[fr]); vis = d[c + '|vis'] if c + '|vis' in d.files else np.zeros(len(R))
    if BM is not None: X = np.concatenate([X, np.einsum('nab,vb->nva', R[fr][:, jb], bv) * np.reshape(vis[fr], (-1, 1, 1)) + p[fr][:, jb][:, None]], 1)
    for v in o.get('views', 'front,left').split(','):
        cells = []; az, el = V[v] if v in V else map(float, v.split(':'))
        for i, f in enumerate(fr):
            z_ = float(o.get('z', .82)); at = p[f, r.ix[o['follow']]] if 'follow' in o else (p[f, 0] * [1, 1, 0] + [0, 0, z_]) if 'walk' in o else np.array([p[0, 0, 0], p[0, 0, 1] + float(o.get('dy', 0)), z_]); G_ = F if vis[f] > .5 else F[KS != 'Boulder']; im = view(X[i], G_, col, az, el, at, size, res, persp=float(o.get('persp', 0)), wh=float(o.get('wh', .8)), cull='cull' in o, paint=PT, rest=REST); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im); g.text((4, 3), f'{c} {f} {f / 30:.2f}' if i == 0 else f'{f} {f / 30:.2f}', fill=(255, 235, 140)); cells.append(np.asarray(im))
        k = int(o.get('cols', 99)); rows += [np.concatenate(cells[q:q + k], 1) for q in range(0, len(cells), k)]
w = max(x.shape[1] for x in rows); out = Path(a[2]) if a[2].startswith('/') else P / a[2]; Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows], 0)).save(out); print(out)
