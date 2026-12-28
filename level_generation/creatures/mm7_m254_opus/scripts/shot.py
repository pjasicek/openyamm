"""Clay pictures without Blender: ray-cast with a key light, sky light with soft occlusion, material colours. import shot; shot.view(meshes, cam, ...) or: shot.py out.png part,part,... view=front box=x0,x1,z0,z1 low=1 h=1200"""
import sys
from nb import *
from PIL import Image
COL = {'gold': (.42, .42, .42), 'clothA': (.10, .28, .20), 'clothB': (.03, .10, .07), 'collar1': (.09, .075, .06), 'cuff': (.10, .085, .075), 'ivory': (.62, .60, .55), 'rimg': (.52, .40, .20), 'plate1': (.42, .44, .47), 'mail': (.15, .155, .165), 'web': (.11, .115, .12), 'scale': (.03, .24, .08), 'crest': (.04, .28, .10), 'bronze': (.30, .19, .08), 'cord': (.02, .02, .02), 'beard': (.42, .19, .06), 'legsteel': (.42, .44, .47), 'sblade': (.13, .115, .10), 'tunic': (.105, .095, .055), 'rim': (.17, .085, .045), 'stud': (.75, .55, .12), 'plate': (.075, .070, .050), 'steel': (.30, .31, .33), 'dark': (.07, .072, .08), 'horn': (.45, .40, .29), 'copper': (.50, .20, .10), 'belt': (.05, .042, .038), 'bplate': (.80, .60, .36), 'strap': (.045, .042, .045), 'pants': (.055, .20, .075), 'boot': (.060, .056, .058), 'fur': (.36, .19, .075), 'sole': (.02, .014, .012),
       'glove': (.10, .09, .05), 'gstud': (.75, .55, .12), 'skin': (.46, .23, .14), 'lip': (.42, .185, .125), 'brow': (.12, .055, .025), 'hair': (.21, .088, .034), 'eye': (.8, .8, .78), 'iris': (.16, .24, .30), 'pupil': (.01, .01, .01), 'collar': (.10, .10, .11), 'blade': (.62, .64, .68), 'grip': (.12, .05, .03), 'guard': (.45, .20, .10), 'scab': (.03, .028, .03), 'body': (.40, .30, .24), 'shirt': (.06, .058, .05)}
DIR = {'front': (0, -1, 0), 'back': (0, 1, 0), 'left': (1, 0, 0), 'right': (-1, 0, 0), 'q': (.7, -.72, .05), 'qr': (-.7, -.72, .05), 'qb': (.7, .72, .12), 'qbr': (-.7, .72, .12), 'top': (0, -.12, 1), 'low': (.35, -.9, -.35), 'palmL': (-.9, -.3, .1), 'palmR': (.9, -.3, .1)}
import os; CULL = os.environ.get('CULL') == '1'      # CULL=1: back faces left out as in the game, otherwise they show violet
def view(ms, d, up=(0, 0, 1), box=None, h=1200, flat=False, ao=10, bg=(.42, .44, .47), plain=False, persp=None, center=None, wide=None, sharp=None):
    """ms: list of (v, f, materials or name, normals or None). d: direction to the camera. box: (left, right, bottom, top) in the picture's own axes in metres; or center + wide."""
    V, F, C, N, o = [], [], [], [], 0
    for m_ in ms:
        v, f, m = m_[:3]; T, src = tris(f if isinstance(f, np.ndarray) else pad(f)); m = np.full(len(src), m) if isinstance(m, str) else np.asarray(m)[src]; V.append(np.asarray(v, float)); F.append(T + o); C.append(np.array([COL.get(x, (.4, .4, .4)) for x in np.unique(m)])[np.unique(m, return_inverse=True)[1]]); N.append(m_[3] if len(m_) > 3 and m_[3] is not None else normals(v, T)); o += len(v)
    V, F, C, N = map(np.vstack, (V, F, C, N)); t = Tree(V, F); f_ = -unit(d); r_ = unit(np.cross(f_, up)); u_ = np.cross(r_, f_); X, Y = V @ r_, V @ u_
    if center is not None: c = np.asarray(center, float); box = (c @ r_ - wide / 2, c @ r_ + wide / 2, c @ u_ - wide / 2, c @ u_ + wide / 2)
    box = box or (X.min() - .02, X.max() + .02, Y.min() - .02, Y.max() + .02); w = int(round(h * (box[1] - box[0]) / (box[3] - box[2]))); gx, gy = np.meshgrid((np.arange(w) + .5) / w * (box[1] - box[0]) + box[0], box[3] - (np.arange(h) + .5) / h * (box[3] - box[2])); far = (V @ f_).min() - .5; O = gx.ravel()[:, None] * r_ + gy.ravel()[:, None] * u_ + far * f_
    tt, i, uv = t.rays(O, f_, 1e3)
    for _ in range(12 if CULL else 0):                     # as the game draws: faces turned away let the ray through
        b = np.flatnonzero((i >= 0) & (t.N[i] @ f_ > 0))
        if not len(b): break
        t2, i2, uv2 = t.rays(O[b] + f_ * (tt[b] + 2e-5)[:, None], f_, 1e3); tt[b] = np.where(i2 >= 0, tt[b] + 2e-5 + t2, 1e9); i[b] = i2; uv[b] = uv2
    hit = i >= 0; img = np.tile(np.array(bg) * (1.05 - .18 * np.linspace(0, 1, h))[:, None, None], (1, w, 1)).reshape(-1, 3)
    if hit.any():
        p = O[hit] + f_ * tt[hit][:, None]; k = i[hit]; T = F[k]; u, v = uv[hit].T; g = t.N[k]; n = unit(N[T[:, 0]] * (1 - u - v)[:, None] + N[T[:, 1]] * u[:, None] + N[T[:, 2]] * v[:, None]) if not flat else g.copy(); back = g @ f_ > 0; n[back] = -n[back]; g = np.where(back[:, None], -g, g); bad = (n * g).sum(1) < .1; n[bad] = unit(n[bad] * .5 + g[bad]); q = p + g * 4e-4
        L = unit(r_ * -.55 + u_ * .62 - f_ * .62); L2 = unit(r_ * .8 + u_ * .1 - f_ * .3); sh = t.rays(q, L, 3., True)[1] < 0; rng = np.random.default_rng(1); occ = np.zeros(len(p))
        for _ in range(ao): r = unit(rng.normal(size=(len(p), 3))); r = unit(n + r * .98); occ += t.rays(q, r, .25, True)[1] < 0
        occ = occ / max(ao, 1) if ao else np.ones(len(p)); H = unit(L - f_); spec = np.clip(n @ H, 0, 1) ** 28 * sh * .10; c = np.full((len(p), 3), .42) if plain else np.clip(C[k], 0, 1); c = np.where(back[:, None], c * .5 + [.15, 0, .12], c) if not plain else c
        s = 1.55 * np.clip(n @ L, 0, 1) * sh + .42 * np.clip(n @ L2, 0, 1) * occ + (.50 + .22 * n @ u_) * occ; img[hit] = c * s[:, None] + spec[:, None]
    a = np.clip(img, 0, 1).reshape(h, w, 3); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); return (a * 255).astype('u1')
def small(a, k=2): H, W_ = a.shape[0] // k * k, a.shape[1] // k * k; return a[:H, :W_].reshape(H // k, k, W_ // k, k, 3).mean((1, 3)).astype('u1')
def hcat(ims, pad_=8): h = max(i.shape[0] for i in ims); return np.hstack([np.pad(i, ((0, h - i.shape[0]), (0, pad_), (0, 0)), constant_values=100) for i in ims])
def vcat(ims): w = max(i.shape[1] for i in ims); return np.vstack([np.pad(i, ((0, 8), (0, w - i.shape[1]), (0, 0)), constant_values=100) for i in ims])
def save(a, f): Image.fromarray(a).save(f); print(f, a.shape)
def parts(names, low=False): r = [load(n) for n in names]; return [(p.lv, p.lf, p.lm) if low and p.lv is not None else (p.v, p.f, p.m) for p in r]
if __name__ == '__main__':
    kv = dict(a.split('=', 1) for a in sys.argv[3:]); names = [f.stem for f in sorted((W / 'parts').glob('*.npz'))] if sys.argv[2] == 'all' else sys.argv[2].split(','); names = [n for n in names if n not in kv.get('no', '').split(',')]; ms = parts(names, int(kv.get('low', 0))); box = tuple(map(float, kv['box'].split(','))) if 'box' in kv else None
    save(hcat([small(view(ms, DIR[v], box=box, h=int(kv.get('h', 1000)) * 2, plain=bool(int(kv.get('plain', 0))), flat=bool(int(kv.get('flat', 0))), ao=int(kv.get('ao', 8)))) for v in kv.get('view', 'front').split(',')]), sys.argv[1])
