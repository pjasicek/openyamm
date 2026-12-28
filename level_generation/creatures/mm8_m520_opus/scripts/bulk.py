"""After sculpt.py and face.py: the masses set to the sprite's outline (limbtable.py): lower, broader skull, deeper back, heavier forearms and wrists, big hands. Works from work/skin_0.npz, cage_rig_0.npz, body_rig_0.npz (copies of the first result), writes skin.npz, cage_rig.npz, body_rig.npz."""
import shutil
from limb import *
W_ = P / 'work'
for n in ('skin', 'cage_rig', 'body_rig'):
    if not (W_ / f'{n}_0.npz').exists(): shutil.copy(W_ / f'{n}.npz', W_ / f'{n}_0.npz')
C = dict(np.load(W_ / 'cage_rig_0.npz')); J = dict(zip(map(str, C['bn']), C['J'])); s_, e_, w_ = (J[k] for k in ('upperarm01.L', 'lowerarm01.L', 'wrist.L')); K = [J[f'finger{i}-1.L'] for i in range(2, 6)]; FD = un(np.mean(K, 0) - w_); TD = K[0] - K[3]; TD = un(TD - FD * (TD @ FD)); AX = un(w_ - e_); LW = np.linalg.norm(w_ - e_)
def arms(p):
    """(n,3) on his left: forearm thicker towards the wrist, hand broader, thicker and a little longer"""
    x = (p - e_) @ AX; c = e_ + np.outer(np.clip(x, 0, LW), AX); on = ss(-.03, .06, x) * (np.linalg.norm(p - c, axis=1) < .16 + .12 * (x > LW)) * (p[:, 0] > .25); k = np.interp(x, [0, .35 * LW, .8 * LW, LW, LW + .03], [1.03, 1.10, 1.27, 1.33, 1.33]); rad = p - (e_ + np.outer(x, AX)); fo = p + rad * (k - 1)[:, None]
    q = p - w_; h = ss(-.012, .030, q @ FD); f, t, n = q @ FD, q @ TD, q @ np.cross(FD, TD); ha = w_ + np.outer(f * np.where(f > 0, 1.03, 1), FD) + np.outer(t * 1.40, TD) + np.outer(n * 1.44, np.cross(FD, TD)); o = fo * (1 - h)[:, None] + ha * h[:, None]; o = p + (o - p) * on[:, None] + np.outer(on * np.clip(x / LW, 0, 1) * .030, AX); o[:, 0] -= .024 * ss(.11, .24, p[:, 0]) * np.maximum(ss(1.10, 1.22, p[:, 2]), ss(.27, .33, p[:, 0])); return o
def trunk(p):
    z = p[:, 2]; o = p.copy(); hd = ss(1.655, 1.715, z); o[:, 0] *= 1 + .115 * hd; yc = -.045; o[:, 1] = yc + (p[:, 1] - yc) * (1 + np.where(p[:, 1] > yc, .16, .035) * hd); o[:, 2] = np.where(z > 1.708, 1.708 + (z - 1.708) * .84 + .08 * np.maximum(z - 1.708, 0) * np.exp(-((z - 1.73) / .02) ** 2), z)
    o[:, 0] += np.sign(p[:, 0]) * .0105 * ss(.040, .085, np.abs(p[:, 0])) * ss(1.520, 1.575, z)      # broader temples, cheeks and jaw as on the sprite; the middle of the face with the eye stays
    b = np.interp(z, [.80, .95, 1.10, 1.22, 1.36, 1.46, 1.53, 1.58], [0, .10, .11, .20, .26, .22, .08, 0]); fr = np.interp(z, [.85, 1.0, 1.15, 1.30, 1.42, 1.5], [0, .06, .06, .06, .03, 0]); y0 = -.02; far = 1 - ss(.15, .27, np.abs(p[:, 0])); d = p[:, 1] - y0; o[:, 1] += np.where(d > 0, d * b, d * fr) * far; return o
def move(p): p = np.asarray(p, float); m_ = np.where(p[:, 0] < 0, -1., 1.)[:, None] * [1, 0, 0] + [0, 1, 1]; return arms(p * m_) * m_
m = Mesh.load(W_ / 'skin_0.npz'); v, f, c = m.p['Skin']; C['J'] = move(C['J']); ns = dict(v=trunk(move(v)), f=f, C=C); [exec((P / f'scripts/{n}.py').read_text(), ns) for n in ('headform', 'handform')]; m.p['Skin'] = (ns['v'], f, c); m.save(W_ / 'skin.npz')
np.savez(W_ / 'cage_rig.npz', **C); B = dict(np.load(W_ / 'body_rig_0.npz'))
for k in ('J', 'JT'): B[k] = move(B[k])
for i, n in enumerate(map(str, B['bn'])):
    if n in ns['FK']: K_, sh = ns['FK'][n]; B['J'][i], B['JT'][i] = K_ + (B['J'][i] - K_) * sh, K_ + (B['JT'][i] - K_) * sh
np.savez(W_ / 'body_rig.npz', **B); print('BULK crown', round(float(m.p['Skin'][0][:, 2].max()), 3), 'arm m', round(float(np.linalg.norm(e_ - s_)), 3), round(float(LW), 3))
