"""strip.py <work/npz> <out.png> <clip,..> [n=12 | step=1] [views=front,right] [res=300] [size=2.1] [frames=a-b] [follow=B_R_Hand] [persp=0] [cull=1] [wh=.8] [trace=1] [cols=8] [skip=Mantle] [walk=1]: film strips of the skinned game mesh with the sword; trace: path of point (red) and hands (yellow right, blue left)"""
import sys
from PIL import Image, ImageDraw
import rt
from geo import *
V = dict(front=(0, 0), left=(90, 0), right=(-90, 0), back=(180, 0), tq=(-35, 8), tql=(35, 8), top=(0, 89), victim=(0, 3))
SWM = Mesh.load(P / 'work/sword_lo.npz')
def scene(r, d, c, fr):
    """points and faces of the body with the sword, colours per vertex"""
    R, p = d[c + '|R'], d[c + '|p']; X = r.skin(R[fr], p[fr]); col = r.g['col'][r.g['part']]; F = r.g['f']; j = r.ix['Sword']; ck = np.isin([str(x).split('.')[0] for x in r.g['parts'][r.g['part'][F[:, 0]]]], ('Mantle', 'LoinF', 'LoinB')); n = len(r.V); X_, F_, C_ = [X, X], [F, F[ck][:, ::-1] + n], [col, col]; n *= 2      # cloth is drawn from both sides
    for k, (x, f, q) in SWM.p.items(): X_.append(np.einsum('nab,vb->nva', R[fr][:, j], x) + p[fr][:, j][:, None]); F_.append(tri(f) + n); n += len(x); C_.append(np.tile(q, (len(x), 1)))
    return np.concatenate(X_, 1), np.vstack(F_), np.vstack(C_)
def proj(q, az, el, at, size, res, W, persp):
    a, e = math.radians(az), math.radians(el); D = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); x = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(D, x); y = q - at; z = -(y @ D); s = res / size * (persp / np.maximum(persp + z, .05) if persp else 1); return np.stack([W / 2 + (y @ x) * s, res / 2 - (y @ u) * s], -1)
if __name__ == '__main__':
    a = sys.argv; o = dict(x.split('=', 1) for x in a[4:]); r = rt.Rig('work/rig.npz'); d = np.load(a[1] if '/' in a[1] else P / f'work/{a[1]}.npz'); n = int(o.get('n', 12)); res = int(o.get('res', 300)); size = float(o.get('size', 2.1)); wh = float(o.get('wh', .8)); rows = []; ps = float(o.get('persp', 0)); SK = o.get('skip', '').split(','); keep = ~np.isin([str(x).split('.')[0] for x in r.g['parts'][r.g['part'][r.g['f'][:, 0]]]], SK)
    for c in (sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}) if a[3] == 'all' else a[3].split(',')):
        R, p = d[c + '|R'], d[c + '|p']; f0, f1 = map(int, o['frames'].split('-')) if 'frames' in o else (0, len(R) - 1); f1 = min(f1, len(R) - 1); fr = np.arange(f0, f1 + 1, int(o['step'])) if 'step' in o else np.unique(np.linspace(f0, f1, n).round().astype(int)); X, F, C = scene(r, d, c, fr); F = np.vstack([F[:len(keep)][keep], F[len(keep):]]); tr = [p[:, r.ix['Socket_SwordTip']], p[:, r.ix['B_R_Hand']], p[:, r.ix['B_L_Hand']]]
        for v in o.get('views', 'front,right').split(','):
            cells = []; az, el = V[v] if v in V else map(float, v.split(':'))
            for i, f in enumerate(fr):
                at = p[f, r.ix[o['follow']]] if 'follow' in o else np.array([0, -.15, float(o.get('z', 1.0))]) + (p[f, 0] * [1, 1, 0] if 'walk' in o else 0); im = view(X[i], F, C, az, el, at, size, res, persp=ps, wh=wh, cull='cull' in o); im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im)
                if 'trace' in o:
                    for q, cl in zip(tr, ((255, 70, 60), (255, 220, 60), (90, 160, 255))): z = proj(q[:f + 1], az, el, at, size, res, im.size[0], ps); [g.line([tuple(z[k]), tuple(z[k + 1])], fill=cl, width=2) for k in range(int(o.get('from', f0)), f)]; [g.ellipse([z[k][0] - 2, z[k][1] - 2, z[k][0] + 2, z[k][1] + 2], fill=cl) for k in range(int(o.get('from', f0)), f + 1)]
                g.text((4, 3), f'{c} {f}' if i == 0 else str(f), fill=(255, 235, 140)); cells.append(np.asarray(im))
            K = int(o.get('cols', 99)); ROW = globals().setdefault('ROW', []); ROW += cells if len(fr) == 1 else []; rows += [np.concatenate(cells[i:i + K], 1) for i in range(0, len(cells), K)]
    rows = [np.concatenate(ROW, 1)] if 'ROW' in globals() and ROW else rows; w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows], 0)).save(P / a[2] if a[2][0] != '/' else a[2]); print(P / a[2])
