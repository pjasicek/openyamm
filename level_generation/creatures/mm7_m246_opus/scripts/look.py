"""Turns neck and head as the game does (they share the turn) in the stand and the walk, and tests head, hair, goatee, helmet and plume against the
shoulder plate, vest and arms. look.py -> numbers and review/look.png (no GLB needed; look_check.py runs on the GLB later)."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from geo import *
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
c = np.load(P / 'work/clips.npz'); par = [int(x) for x in g['parent']]; n, h = ix['B_Neck'], ix['B_Head']
def below(i): o = [i]; [o.extend(below(k)) for k in range(len(par)) if par[k] == i]; return o
A = lambda *p: np.array([x.startswith(p) for x in PF]); hd = W[:, h][T].min(1) > .9
def turned(R, p, yaw, pitch):
    R, p = R.copy(), p.copy()
    for j in (n, h): q = (Ro.from_euler('z', yaw / 2, degrees=True) * Ro.from_euler('x', -pitch / 2, degrees=True)).as_matrix(); s = below(j); p[s] = p[j] + (p[s] - p[j]) @ q.T; R[s] = q @ R[s]
    return R, p
im = []
for y, e in [(0, 0), (35, 0), (-35, 0), (60, 0), (-60, 0), (60, -20), (-60, -20), (60, 20), (-60, 20), (0, 30), (0, -30), (45, 0), (-45, 0), (45, -20), (-45, -20), (45, 20), (-45, 20), (35, -20), (-35, -20), (35, 20), (-35, 20)]:
    o = []
    for k, f in (('Standing', 0), ('Walking', 8), ('Walking', 22)):
        b, s = skin(*turned(c[k + '|R'][f], c[k + '|p'][f], y, e))
        for nm, m, ob in (('hair', A('Hair'), A('Pauldron')), ('goatee', A('Goatee'), A('Pauldron', 'Vest', 'Trim')), ('face', (hd & A('Skin')) | A('Cheek', 'Helmet', 'Tusk'), A('Pauldron', 'Vest', 'Trim')), ('plume', A('Plume'), A('Pauldron', 'Vest', 'Sleeve'))):
            r, a, _ = overlap(b, T[m], b, T[ob])
            if r: o.append((k, f, nm, int(a.sum())))
        if k == 'Standing': im.append(render(b, s, y, 0, c[k + '|p'][f][h] + [0, 0, .02], .75, 300))
    print(f'yaw {y} pitch {e}:', o or 'clear')
Image.fromarray((np.concatenate([np.concatenate(im[:5], 1), np.concatenate(im[5:10], 1)]) * 255).astype('u1')).save(P / 'review/look.png')
