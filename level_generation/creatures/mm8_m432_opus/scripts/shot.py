"""Clay pictures without Blender: ray-cast with a key light, sky light with soft occlusion, material colours. import shot; shot.view(meshes, cam, ...) or: shot.py out.png part,part,... view=front box=x0,x1,z0,z1 low=1 h=1200"""
import sys
from nb import *
from PIL import Image
COL = {'mail': (.085, .088, .105), 'lining': (.055, .040, .030), 'skin': (.38, .125, .085), 'lip': (.30, .085, .065), 'brow': (.62, .60, .58), 'hair': (.55, .55, .57), 'eye': (.80, .82, .84), 'iris': (.62, .72, .78), 'pupil': (.02, .02, .02), 'body': (.40, .30, .24),
       'black': (.040, .042, .052), 'edge': (.13, .14, .17), 'gold': (.20, .135, .045), 'stud': (.60, .37, .09), 'rivet': (.45, .42, .34), 'dark': (.012, .012, .014), 'cloth': (.01, .30, .022), 'steel': (.21, .22, .25), 'strap': (.24, .075, .040), 'disca': (.05, .15, .075), 'discb': (.055, .27, .33), 'discr': (.10, .11, .15),
       'pants': (.030, .031, .042), 'wrap': (.075, .078, .115), 'ring': (.50, .50, .52), 'boot': (.115, .118, .135), 'cuff': (.17, .175, .20), 'lace': (.35, .35, .38), 'sole': (.02, .02, .022), 'glove': (.034, .035, .042), 'blade': (.075, .082, .13), 'blade2': (.15, .16, .25), 'guard': (.62, .37, .11), 'grip': (.030, .028, .030)}
DIR = {'front': (0, -1, 0), 'back': (0, 1, 0), 'left': (1, 0, 0), 'right': (-1, 0, 0), 'q': (.7, -.72, .05), 'qr': (-.7, -.72, .05), 'qb': (.7, .72, .12), 'qbr': (-.7, .72, .12), 'top': (0, -.12, 1), 'low': (.35, -.9, -.35), 'palmL': (-.9, -.3, .1), 'palmR': (.9, -.3, .1)}
def view(ms, d, up=(0, 0, 1), box=None, h=1200, flat=False, ao=10, bg=(.42, .44, .47), plain=False, persp=None, center=None, wide=None, sharp=None):
    """ms: list of (v, f, materials or name, normals or None). d: direction to the camera. box: (left, right, bottom, top) in the picture's own axes in metres; or center + wide."""
    V, F, C, N, o = [], [], [], [], 0
    for m_ in ms:
        v, f, m = m_[:3]; T, src = tris(f if isinstance(f, np.ndarray) else pad(f)); m = np.full(len(src), m) if isinstance(m, str) else np.asarray(m)[src]; V.append(np.asarray(v, float)); F.append(T + o); C.append(np.array([COL.get(x, (.4, .4, .4)) for x in np.unique(m)])[np.unique(m, return_inverse=True)[1]]); N.append(m_[3] if len(m_) > 3 and m_[3] is not None else normals(v, T)); o += len(v)
    V, F, C, N = map(np.vstack, (V, F, C, N)); t = Tree(V, F); f_ = -unit(d); r_ = unit(np.cross(f_, up)); u_ = np.cross(r_, f_); X, Y = V @ r_, V @ u_
    if center is not None: c = np.asarray(center, float); box = (c @ r_ - wide / 2, c @ r_ + wide / 2, c @ u_ - wide / 2, c @ u_ + wide / 2)
    box = box or (X.min() - .02, X.max() + .02, Y.min() - .02, Y.max() + .02); w = int(round(h * (box[1] - box[0]) / (box[3] - box[2]))); gx, gy = np.meshgrid((np.arange(w) + .5) / w * (box[1] - box[0]) + box[0], box[3] - (np.arange(h) + .5) / h * (box[3] - box[2])); far = (V @ f_).min() - .5; O = gx.ravel()[:, None] * r_ + gy.ravel()[:, None] * u_ + far * f_; D_ = f_
    if persp:                                              # the eye, what it looks at, and the angle of view: one ray per pixel from the eye
        e_, a_, fov = persp; f_ = unit(np.subtract(a_, e_)); r_ = unit(np.cross(f_, up)); u_ = np.cross(r_, f_); k_ = np.tan(np.radians(fov) / 2); w = h; gx, gy = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); D_ = unit(f_ + (gx.ravel()[:, None] * r_ + gy.ravel()[:, None] * u_) * k_); O = np.repeat(np.asarray(e_, float)[None], len(D_), 0)
    tt, i, uv = t.rays(O, D_, 1e3); hit = i >= 0; img = np.tile(np.array(bg) * (1.05 - .18 * np.linspace(0, 1, h))[:, None, None], (1, w, 1)).reshape(-1, 3)
    if hit.any():
        dh = D_[hit] if persp else f_; p = O[hit] + dh * tt[hit][:, None]; k = i[hit]; T = F[k]; u, v = uv[hit].T; g = t.N[k]; n = unit(N[T[:, 0]] * (1 - u - v)[:, None] + N[T[:, 1]] * u[:, None] + N[T[:, 2]] * v[:, None]) if not flat else g.copy(); back = (g * dh).sum(1) > 0; n[back] = -n[back]; g = np.where(back[:, None], -g, g); bad = (n * g).sum(1) < .1; n[bad] = unit(n[bad] * .5 + g[bad]); q = p + g * 4e-4
        L = unit(r_ * -.55 + u_ * .62 - f_ * .62); L2 = unit(r_ * .8 + u_ * .1 - f_ * .3); sh = t.rays(q, L, 3., True)[1] < 0; rng = np.random.default_rng(1); occ = np.zeros(len(p))
        for _ in range(ao): r = unit(rng.normal(size=(len(p), 3))); r = unit(n + r * .98); occ += t.rays(q, r, .25, True)[1] < 0
        occ = occ / max(ao, 1) if ao else np.ones(len(p)); H = unit(L - f_); spec = np.clip(n @ H, 0, 1) ** 28 * sh * .10; c = np.full((len(p), 3), .42) if plain else np.clip(C[k], 0, 1); c = np.where(back[:, None], c * .5 + [.15, 0, .12], c) if not plain else c
        s = 1.55 * np.clip(n @ L, 0, 1) * sh + .42 * np.clip(n @ L2, 0, 1) * occ + (.50 + .22 * n @ u_) * occ; img[hit] = c * s[:, None] + spec[:, None]
    a = np.clip(img, 0, 1).reshape(h, w, 3); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); return (a * 255).astype('u1')
def small(a, k=2): H, W_ = a.shape[0] // k * k, a.shape[1] // k * k; return a[:H, :W_].reshape(H // k, k, W_ // k, k, 3).mean((1, 3)).astype('u1')
def hcat(ims, pad_=8): h = max(i.shape[0] for i in ims); return np.hstack([np.pad(i, ((0, h - i.shape[0]), (0, pad_), (0, 0)), constant_values=100) for i in ims])
def vcat(ims): w = max(i.shape[1] for i in ims); return np.vstack([np.pad(i, ((0, 8), (0, w - i.shape[1]), (0, 0)), constant_values=100) for i in ims])
def save(a, f): Image.fromarray(a).save(f); print(f, a.shape)
def parts(names, low=False): r = [final(n) for n in names]; return [(p.lv, p.lf, p.lm) if low and p.lv is not None else (p.v, p.f, p.m) for p in r]
if __name__ == '__main__':
    kv = dict(a.split('=', 1) for a in sys.argv[3:]); names = [f.stem for f in sorted((W / 'parts').glob('*.npz'))] if sys.argv[2] == 'all' else sys.argv[2].split(','); names = [n for n in names if n not in kv.get('no', '').split(',')]; ms = parts(names, int(kv.get('low', 0))); box = tuple(map(float, kv['box'].split(','))) if 'box' in kv else None
    save(hcat([small(view(ms, DIR[v], box=box, h=int(kv.get('h', 1000)) * 2, plain=bool(int(kv.get('plain', 0))), flat=bool(int(kv.get('flat', 0))), ao=int(kv.get('ao', 8)))) for v in kv.get('view', 'front').split(',')]), sys.argv[1])
