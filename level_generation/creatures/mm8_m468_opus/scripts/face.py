"""Paint of the last order (28 Dec): clean() takes brown specks and red scratches off the skin and halves the veins; bare() gives the hair brows and the purple lips back to the skin; Face puts the bony ridge, the dark sockets and the pouch where the sprite has them. Everything in model space, so chart borders stay invisible."""
from geo import *
from scipy.spatial import cKDTree
L_ = np.array([.2126, .7152, .0722])
def clean(col, h, pos, k, own, T, wide):
    """k: texels to clean. Warm against the skin round it = speck or scratch: filled. The rest keeps its light and dark, the dark half as deep, the colour calm."""
    from scipy import ndimage
    lc = np.log(np.maximum(col, .012)); src = k & own; b = wide(lc, k, src, pos, .010); d = lc[k] - b; hue0 = np.median((lc - (lc @ L_)[..., None])[src], 0); warm = np.zeros(k.shape, bool); warm[k] = (d[:, 0] - d[:, 2]) > T['warm']; n = int((warm & own).sum()); warm = ndimage.binary_dilation(warm, iterations=T['grow']) & k; ok = src & ~warm
    b = wide(lc, k, ok, pos, .010); f = wide(lc, k, ok, pos, .007); v = lc[k]; w_ = warm[k]; v[w_] = f[w_]; d = v - b; l = (d @ L_)[:, None]; bl = (b @ L_)[:, None]; b = b + T['calm'] * (hue0 - (b - bl)); col[k] = np.exp(b + np.where(l < 0, T['dark'], T['light']) * l + T['hue'] * (d - l)); hh = h[k]; hh[w_] = 0; h[k] = np.where(hh < 0, hh * T['dark'], hh); print('cleaned', n, 'warm texels,', round(100 * w_.mean(), 1), '% of the skin filled')
def bare(col, h, pos, k, own, at, grow, wide, keep=0.):
    """the texels at (and grow metres round them) take the colour of the skin beyond"""
    t = cKDTree(pos[at & own][::7]); dist = np.full(k.shape, 9.); dist[k] = t.query(pos[k], distance_upper_bound=.028)[0]; near = (dist < grow) | at; f = wide(np.log(np.maximum(col, .012)), near, own & ~near & (dist < .026), pos, .009); lum = col[near] @ L_; g = np.clip(lum / np.maximum(np.median(lum), .02), .6, 1.4)[:, None] ** keep; col[near] = np.exp(f) * g; h[near] *= keep
class Face:
    def __init__(s, brow, T):      # the line of the ridge: the middle of the old brow, by distance from the middle of the face
        u, z = np.abs(brow[:, 0]), brow[:, 2]; e = np.linspace(.013, .073, 13); s.u = (e[1:] + e[:-1]) / 2; s.z = np.array([np.median(z[(u >= a) & (u < b)]) for a, b in zip(e, e[1:])]); s.T = T; print('ridge', np.c_[s.u, s.z].round(4).tolist()[::3])
    def __call__(s, c, p):
        T = s.T; u, z = np.abs(p[:, 0]), p[:, 2]; fr = ss(-.150, -.172, p[:, 1]); zb = np.interp(u, s.u, s.z) + T['line'] - T.get('frown', 0) * ss(.044, .014, u); dz = z - zb; j = .0006 * np.sin(u * 260 + 1.3)
        ridge = np.exp(-((dz - T['up']) / .0050) ** 2) * ss(.082, .060, u) * (.55 + .45 * ss(.006, .020, u)) * fr      # light on the bone
        under = ss(.0030, -.0034, dz + j) * ss(T['low'] - .0035, T['low'] + .0030, z - T['z'])      # from the ridge down to the lower lid
        r = np.hypot((u - .0405) / .0305, (z - T['z'] - .003) / .0190); sock = under * ss(1.08, .72, r); inner = ss(.036, .022, u) * ss(.010, .017, u); depth = np.clip(T['dark'] + T['inner'] * inner - T['outer'] * ss(.052, .070, u), 0, .97) * sock * fr
        eye = np.hypot((u - .0425) / .0180, (z - T['z']) / .0100); rim = ss(1.25, .85, eye) * fr * T['rim']; depth = np.maximum(depth, rim)
        pu = np.exp(-((u - .041) / .015) ** 2 - ((z - T['z'] - T['pouch_z']) / .0042) ** 2) * fr; pl = np.exp(-((u - .041) / .018) ** 2 - ((z - T['z'] - T['pouch_z'] + .0085) / .0030) ** 2) * fr
        pale = np.clip(ridge + pu, 0, 1)[:, None] * .75; c = c * (1 - pale) + (c @ L_)[:, None] * np.array([.90, 1.02, 1.09]) * pale; c = c * (1 + T['ridge'] * ridge + T['pouch'] * pu - T['fold'] * pl)[:, None]; c = np.minimum(c, .90); lum = (c @ L_)[:, None]; dk = np.array(T['colour']) / 255 * (.75 + .5 * np.clip(lum / .5, .4, 1.4)); return c * (1 - depth[:, None]) + dk * depth[:, None]
