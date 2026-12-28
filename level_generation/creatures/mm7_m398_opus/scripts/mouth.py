"""After the freeze, added at the end of the mesh (nothing else moves): a dark ground behind the teeth and under the tongue's place, so that no sky shows through the open mouth. 30 triangles, part Lining.mouth, UVs inside the helmet's
lining. mouth.py go (once). Work on the copies frozen/rig.npz and frozen/geo_Head.npz; the first state stays in frozen/before_mouth/."""
import hashlib, shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; F = P / 'work/frozen'; B = F / 'before_mouth'
if sys.argv[1:] != ['go']: sys.exit('mouth.py go')
if not B.exists(): B.mkdir(); [shutil.copy2(F / n, B / n) for n in ('rig.npz', 'geo_Head.npz')]
g = dict(np.load(B / 'rig.npz')); q = dict(np.load(B / 'geo_Head.npz')); V = g['v']; pp = [str(x) for x in g['parts']]; names = [str(x) for x in g['names']]; H, J = names.index('B_Head'), names.index('B_Jaw')
sk = q['f'][q['part'] == pp.index('Skull')]
def up(x, y):      # lowest skull base above the point
    a, b, c = V[sk[:, 0]], V[sk[:, 1]], V[sk[:, 2]]; o = np.array([x, y, 1.485]); d = np.array([0, 0, 1.]); e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(np.abs(det) < 1e-14, 1, det); s = o - a; u = (s * h).sum(1) / det; w_ = np.cross(s, e1); w = w_[:, 2] / det; t = (e2 * w_).sum(1) / det; k = (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 0); return 1.485 + t[k].min()
rows = [(-.046, None, -.048, .060, 0.), (-.050, 1.476, -.049, .060, 1.), (-.078, 1.461, -.042, .056, 1.), (-.109, 1.459, -.018, .036, 1.)]; v, w = [], []
for y, z, a, b, jw in rows:
    for x in np.linspace(a, b, 4): v.append([x, y, up(x, y) + .004 if z is None else z]); r = np.zeros(len(names)); r[H], r[J] = 1 - jw, jw; w.append(r)
v, w = np.array(v), np.array(w); f = []
for i in range(3):
    for j in range(3): a, b, c, d = i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4; f += [[a, d, c], [a, c, b]]      # seen from the front and above
f += [[t[0], t[2], t[1]] for t in f[:6]] + [[4, 7, 15], [4, 15, 12]]; f = np.array(f)      # the back of the upright part and the underside of the floor
fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None]; print('first face looks', fn[0].round(2), 'floor', fn[14].round(2), 'back', fn[18].round(2), 'under', fn[-1].round(2))
n0, k0 = len(V), len(pp); lh = np.flatnonzero(q['part'] == pp.index('Lining.helm')); uv = q['uv'][lh]; e1_, e2_ = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; ar = np.abs(e1_[:, 0] * e2_[:, 1] - e1_[:, 1] * e2_[:, 0]); T = uv[np.argmax(ar)]; c0 = T.mean(0); bu = np.array([(i % 4) / 3 for i in range(16)]); bv = np.array([(i // 4) / 3 for i in range(16)]); vu = c0 + .25 * ((bu - .5)[:, None] * (T[1] - T[0]) + (bv - .5)[:, None] * (T[2] - T[0]))
k = len(f); g['v'] = np.r_[V, v]; g['w'] = np.r_[g['w'], w]; g['f'] = np.r_[g['f'], f + n0]; g['parts'] = np.r_[g['parts'], ['Lining.mouth']]; g['part'] = np.r_[g['part'], np.full(16, k0)]; g['mat'] = np.r_[g['mat'], np.full(k, g['mat'][np.flatnonzero(g['part'][g['f'][:-k, 0]] == pp.index('Lining.helm'))[0]])]; g['soft'] = np.r_[g['soft'], np.ones(k, bool)]
q['v'] = g['v']; q['f'] = np.r_[q['f'], f + n0]; q['uv'] = np.r_[q['uv'], vu[f]]; q['n'] = np.r_[q['n'], np.repeat(fn[:, None], 3, 1)]; q['part'] = np.r_[q['part'], np.full(k, k0)]; q['lin'] = np.r_[q['lin'], np.ones(k, bool)]; q['fid'] = np.r_[q['fid'], np.arange(len(g['f']) - k, len(g['f']))]
for d, n in ((g, 'rig.npz'), (q, 'geo_Head.npz')): np.savez(F / n, **d)
b = dict(np.load(F / 'geo_Body.npz')); print('body v', b['v'].shape, 'triangles', len(g['f'])); shutil.copy2(F / 'rig.npz', P / 'work/rig.npz')
s = ''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.name}\n' for x in sorted(F.glob('*.npz')) if not x.name.startswith('geo')); (F / 'sums.txt').write_text(s)
