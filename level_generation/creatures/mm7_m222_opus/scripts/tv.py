"""Textured pictures of the frozen mesh without Blender or game: rays, the game's normal map frame, one sun and sky light. tv.scene(maps) loads work/maps (or any dict of arrays), .draw(az, el, at, size, res, light, only, pose) -> picture.
tv.py out.png normal|paint [parts,..]: four views of the figure. Faces are seen from the front only."""
import os, sys
import numpy as np
from pathlib import Path
from PIL import Image
import bvh, raster
P = Path(__file__).resolve().parents[1]; FZ = Path(os.environ.get('M222_MESH', P / 'work/frozen')); Image.MAX_IMAGE_PIXELS = None; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
img = lambda f: np.asarray(Image.open(f).convert('RGB'), 'f4') / 255
def axes(az, el): a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); return r, np.cross(d, r), d
def look(t, uv):
    """bilinear, uv with v down"""
    h, w = t.shape[:2]; x, y = np.clip(uv[:, 0] * w - .5, 0, w - 1.001), np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (t[j, i] * (1 - a) + t[j, i + 1] * a) * (1 - b) + (t[j + 1, i] * (1 - a) + t[j + 1, i + 1] * a) * b
class Scene:
    """tex: {Head: dict(col, nor, orm), Body: ...} arrays 0..1; missing ones are plain."""
    def __init__(s, tex, only=None, extra=None):
        g = np.load(FZ / 'rig.npz'); s.W = g['W']; s.V = g['V']; s.names = [str(x) for x in g['parts']]; s.tex = tex; f, uv, n, t, pt = [], [], [], [], []
        for k, w in enumerate(('Head', 'Body')): q = np.load(FZ / f'geo_{w}.npz'); m = np.ones(len(q['f']), bool) if only is None else np.isin(np.array(s.names)[q['part']], only); f.append(q['f'][m]); uv.append(q['uv'][m] * [1, -1] + [0, 1]); n.append(q['n'][m]); t.append(np.full(m.sum(), k)); pt.append(q['part'][m])
        s.f, s.uv, s.n, s.t, s.pt = map(np.concatenate, (f, uv, n, t, pt)); s.leaf = np.zeros(len(s.pt), bool)
    def draw(s, az, el=0, at=(0, 0, .9), size=1.9, res=900, ss=2, sun=(-.5, .55, .65), amb=.42, pose=None, w=None, bg=.30, flat=False):
        r, u, d = axes(az, el); V, n = s.V, s.n
        if pose is not None: R, X, H = pose; V = np.einsum('vj,jab,vjb->va', s.W, R, s.V[:, None] - H[None], optimize=True) + s.W @ X; M = np.einsum('vj,jab->vab', s.W, R); n = nrm(np.einsum('fkab,fkb->fka', M[s.f], s.n))
        W_, H_ = int((w or res) * ss), res * ss; y, x = np.mgrid[:H_, :W_] + .5; o = np.asarray(at) + ((x - W_ / 2) / H_ * size).reshape(-1, 1) * r + ((H_ / 2 - y) / H_ * size).reshape(-1, 1) * u + 3 * d; key = (id(pose), len(s.f))
        if getattr(s, 'key', 0) != key: s.key = key; f = s.f; back = f[s.leaf][:, ::-1]; s.T = bvh.Tree(V, np.vstack([f, back])); s.ix = np.r_[np.arange(len(f)), np.nonzero(s.leaf)[0]]; s.rev = np.r_[np.zeros(len(f), bool), np.ones(len(back), bool)]
        else: bvh.C.build(len(s.T.f), bvh.p_(s.T.t))
        _, h, b = s.T.trace(o, np.tile(-d, (len(o), 1)), 6., 1); m = h >= 0; b = b[m]; rv = s.rev[h[m]]; b[rv] = b[rv][:, ::-1]; i = s.ix[h[m]]; uv = (s.uv[i] * b[..., None]).sum(1); N = nrm((n[i] * b[..., None]).sum(1)); N = np.where(((N @ d) < 0)[:, None] & rv[:, None], -N, N); c = np.full((m.sum(), 3), .55); z = np.tile([0, 0, 1.], (m.sum(), 1)); orm = np.tile([0, .7, 0.], (m.sum(), 1))
        for k, name in enumerate(('Head', 'Body')):
            q = s.t[i] == k; t = s.tex.get(name, {})
            if 'col' in t: c[q] = look(t['col'], uv[q])
            if 'nor' in t: z[q] = look(t['nor'], uv[q]) * 2 - 1
            if 'orm' in t: orm[q] = look(t['orm'], uv[q])
        z[:, 2] = np.sqrt(np.maximum(1 - (z[:, :2] ** 2).sum(1), 0)); e1 = V[s.f[i, 1]] - V[s.f[i, 0]]; e2 = V[s.f[i, 2]] - V[s.f[i, 0]]; M = np.stack([e1, e2, N], 1); B = np.zeros((len(i), 3, 2)); B[:, 0] = s.uv[i, 1] - s.uv[i, 0]; B[:, 1] = s.uv[i, 2] - s.uv[i, 0]; M[np.abs(np.linalg.det(M)) < 1e-16] = np.eye(3); g = np.linalg.solve(M, B); g /= np.maximum(np.linalg.norm(g, axis=1).max(1), 1e-9)[:, None, None]
        N = nrm(g[..., 0] * z[:, :1] - g[..., 1] * z[:, 1:2] + N * z[:, 2:]); L = nrm(sun[0] * r + sun[1] * u + sun[2] * d); C = lin(c)
        if flat: out = C
        else: nl = np.maximum(N @ L, 0); hv = nrm(L + d); a = np.maximum(orm[:, 1], .05) ** 2; nh = np.maximum(N @ hv, 0); D = a ** 2 / (np.pi * ((nh ** 2) * (a ** 2 - 1) + 1) ** 2); sp = .04 * D * .25 * nl * 3 * np.maximum(orm[:, 0], 0); out = C * (amb * (.75 + .25 * N[:, 2:]) + 1.0 * nl[:, None]) + sp[:, None]
        p = np.full((len(m), 3), lin(np.float64(bg))); p[m] = out; p = p.reshape(res, ss, -1, ss, 3).mean((1, 3)); return (enc(np.clip(p, 0, 1)) * 255 + .5).astype('u1')
def maps(folder=P / 'work/maps', stem=dict(Head='m222_head', Body='m222')): return {k: {a: img(folder / f'{s}_{b}.png') for a, b in (('col', 'basecolor'), ('nor', 'normal'), ('orm', 'orm')) if (folder / f'{s}_{b}.png').exists()} for k, s in stem.items()}
def board(rows, out): w = max(sum(i.shape[1] for i in r) for r in rows); Image.fromarray(np.vstack([np.hstack(r + ([np.full((r[0].shape[0], w - sum(i.shape[1] for i in r), 3), 77, 'u1')] if sum(i.shape[1] for i in r) < w else [])) for r in rows])).save(out); print('PICTURE', out, w)
if __name__ == '__main__':
    assert len(sys.argv) < 4 or set(sys.argv[3].split(',')) <= {str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']}, 'no such part'
    tex = {k: dict(nor=img(P / f'work/{k}_normal.png')) for k in ('Head', 'Body')} if sys.argv[2] == 'normal' else maps(); S = Scene(tex, sys.argv[3].split(',') if len(sys.argv) > 3 else None); board([[S.draw(a, 0, (0, 0, .92), 1.9, 1000, w=640) for a in (0, -45, 180, 90)], [S.draw(a, 0, (0, -.03, 1.53), .42, 640) for a in (0, -50, 180, 90)]], sys.argv[1])
