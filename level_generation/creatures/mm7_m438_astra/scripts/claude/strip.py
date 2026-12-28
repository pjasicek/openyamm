"""strip.py <clip> <out.jpg> <frames a,b,c|start:stop:step> <views eye,side,34,-34,...> <glb>[=label] ...: rows of posed frames of the new body with the club in the fist; eye = the player, 2.7 m away at 1.6 m, perspective."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from pic import *
from PIL import ImageFont
B = np.load(W / 'body.npz'); K = np.load(W / 'club.npz'); BV = B['v'] * 1000; KV = K['v'] * 1000; Wd = np.zeros((len(BV), len(NAMES))); np.put_along_axis(Wd, B['j'].astype(int), B['w'], 1); WD2 = np.array([np.bincount(a, b, len(NAMES)) for a, b in zip(B['j'], B['w'])])
def mats(g, clip):
    sk = g.j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); t, m = g.world(clip); A = np.stack([m[g.n[i]['name']] for i in sk['joints']], 1); H = np.eye(4); H[:3, :3] = C; S = np.diag([1000, 1000, 1000, 1.]); return t, S @ H @ (A @ ib) @ H.T @ np.linalg.inv(S), S @ H @ A[:, NAMES.index('Sword')] @ H.T @ np.linalg.inv(S)
def posed(M, Sw): n = B['n']; A = np.einsum('ij,jkl->ikl', WD2, M); v = np.einsum('ikl,il->ik', A[:, :3, :3], BV) + A[:, :3, 3]; nn = unit(np.einsum('ikl,il->ik', A[:, :3, :3], n)); return [(v, B['f'], B['c'], nn), (KV @ Sw[:3, :3].T + Sw[:3, 3], K['f'], K['c'], K['n'] @ Sw[:3, :3].T)]
def cell(ms, view, s=330, w=300):
    if view == 'eye': return one(ms, 0, -13, (0, 0, 1000), 2250, s, w, dist=2900)
    a = {'side': -90, 'left': 90}.get(view) or (0 if view in ('side0', 'front') else float(view)); return one(ms, a, 0, (0, -150 if view in ('side', 'left') else 0, 1020), 2330, s, w)
if __name__ == '__main__':
    clip, out, fr, views, *gs = sys.argv[1:]; views = views.split(','); rows = []; fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    for g in gs:
        g, lab = (g.split('=') + [''])[:2]; t, M, Sw = mats(G('', g), clip); F = [int(x) for x in fr.split(',')] if ',' in fr else list(range(*map(int, fr.split(':')))); F = [f for f in F if f < len(t)]; P_ = [posed(M[f], Sw[f]) for f in F]
        for v in views:
            ims = [cell(p, v) for p in P_]; im = Image.new('RGB', (300 * len(F), 330)); [im.paste(x, (300 * i, 0)) for i, x in enumerate(ims)]; d = ImageDraw.Draw(im); [d.text((300 * i + 6, 4), f'{lab} {v} f{f}', fill=(255, 210, 120), font=fo) for i, f in enumerate(F)]; rows.append(im)
    im = Image.new('RGB', (max(r.width for r in rows), 330 * len(rows))); [im.paste(r, (0, 330 * i)) for i, r in enumerate(rows)]; im.save(out, quality=90)
