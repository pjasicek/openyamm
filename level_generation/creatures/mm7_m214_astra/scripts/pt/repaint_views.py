"""Paint, step 1: the frozen mesh in the sets of sets.py, straight views, flat material colours and the baked normals, for the picture model to paint over. repaint_views.py [set ...] -> work/pt/in/<set>_<view>.png (1254 square). No Blender.
Hair is shown as one soft mass (lock normals at 45 %, relief at 40 %): with hard lock edges the painter outlines every lock and the head looks like an artichoke."""
import sys
import bvh, raster
from sets import *
from PIL import Image
from scipy import ndimage
S_ = 1254; O = OUT / 'in'; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055); img = lambda f: np.asarray(Image.open(f).convert('RGB'), 'f4') / 255
SKIN, GREEN, LEATHER, STEEL, WOOD = (206, 152, 126), (54, 122, 58), (110, 76, 46), (158, 160, 166), (118, 82, 48)
COL = dict(face=SKIN, trunk=SKIN, eye=(216, 210, 200), hair=(214, 214, 216), vest=GREEN, trousers=(48, 108, 56), pocket=(52, 114, 60), fur=(226, 224, 218), cord=(92, 60, 36), pin=STEEL, tooth=(224, 214, 190), quiver=LEATHER, pouch=(100, 66, 40), shaft=(150, 112, 70), fletch=(196, 194, 200), feather=(176, 176, 190), string=(200, 190, 164), bow_wood=WOOD, bow_horn=(206, 192, 160), bow_bronze=(160, 120, 62), bow_wrap=(74, 48, 32), live_shaft=(150, 112, 70), live_fletch=(196, 194, 200), live_nock=(206, 192, 160), live_copper=(168, 104, 68)); COL.update({f'{a}{s}': c for s in 'LR' for a, c in (('arm', SKIN), ('hand', SKIN), ('foot', SKIN), ('guard', (128, 90, 54)))})
def look(t, uv):
    """bilinear, uv with v down"""
    h, w = t.shape[:2]; x, y = np.clip(uv[:, 0] * w - .5, 0, w - 1.001), np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (t[j, i] * (1 - a) + t[j, i + 1] * a) * (1 - b) + (t[j + 1, i] * (1 - a) + t[j + 1, i + 1] * a) * b
def depth(s, view, L, size, ss_=1):
    """-> per picture point: geo face (-1 none), corner weights, item"""
    q = ALL_; n = S_ * ss_; y, x = np.mgrid[:n, :n] + .5; X, Y = ((x / n - .5) * size).ravel(), ((.5 - y / n) * size).ravel(); face = np.full(n * n, -1, 'i4'); W = np.zeros((n * n, 3), 'f4'); item = np.full(n * n, -1, 'i2')
    for i, ((m, _), l) in enumerate(zip(SETS[s]['items'], L[view])):
        wx = np.ptp(q['v'][np.unique(q['f'][m])] @ l['r']) * l['k'] / 2 + .01 * min(1, size); k = np.abs(X - l['o']) < wx; idx = np.flatnonzero(m); T = bvh.Tree(q['v'], q['f'][idx]); o = l['c'] + ((X[k] - l['o']) / l['k'])[:, None] * l['r'] + (Y[k] / l['k'])[:, None] * l['u'] + 3 * l['d']; _, h, b = T.trace(o, np.tile(-l['d'], (k.sum(), 1)), 6., 1); f = np.where(h >= 0, idx[np.maximum(h, 0)], -1); p = np.flatnonzero(k)[h >= 0]; face[p] = f[h >= 0]; W[p] = b[h >= 0]; item[p] = i
    return face, W, item
if __name__ == '__main__':
    O.mkdir(exist_ok=True); NMAP = {k: img(OUT / f'{k}_normal.png') for k in SETS_}; COLS = np.array([COL[n] for n in NAMES]) / 255.
    for s in sys.argv[1:] or SETS:
        L, size = layout(s); q = ALL_
        for view in L:
            face, W, item = depth(s, view, L, size, 2); m = face >= 0; i = face[m]; b = W[m]; uv3 = q['uv'][i] * [1, -1] + [0, 1]; uv = (uv3 * b[..., None]).sum(1); N = nrm((q['n'][i] * b[..., None]).sum(1)); soft = s == 'hair'; N = nrm(.45 * N + .55 * nrm((e_ := (q['v'][q['f'][i]] * b[..., None]).sum(1)) - EYE * [0, 1, 1] - [0, .07, .01])) if soft else N; z = np.where(q['at'][i][:, None] == 0, look(NMAP['Head'], uv), look(NMAP['Body'], uv)) * 2 - 1; z = z * [.4, .4, 1] if soft else z; e = q['v'][q['f'][i]]
            M = np.stack([e[:, 1] - e[:, 0], e[:, 2] - e[:, 0], N], 1); B = np.zeros((len(i), 3, 2)); B[:, 0] = uv3[:, 1] - uv3[:, 0]; B[:, 1] = uv3[:, 2] - uv3[:, 0]; M[np.abs(np.linalg.det(M)) < 1e-16] = np.eye(3); G = np.linalg.solve(M, B); G /= np.maximum(np.linalg.norm(G, axis=1).max(1), 1e-9)[:, None, None]; N = nrm(G[..., 0] * z[:, :1] - G[..., 1] * z[:, 1:2] + N * np.maximum(z[:, 2:], .05))
            r, u, d = (np.stack([l[k] for l in L[view]])[item[m]] for k in 'rud'); sun = nrm(-.45 * r + .65 * u + .8 * d); c = lin(COLS[q['grp'][i]]) * (.42 + .16 * (N * u).sum(1) + .62 * np.maximum((N * sun).sum(1), 0))[:, None]; p = np.tile([.045, .075, .16], (len(m), 1)); p[m] = c; p = p.reshape(S_, 2, S_, 2, 3).mean((1, 3)); Image.fromarray((enc(np.clip(p, 0, 1)) * 255 + .5).astype('u1')).save(O / f'{s}_{view}.png')
        print('SET', s, 'size', round(size, 3), 'px per mm', round(S_ / size / 1000, 2), [int(m.sum()) for m, _ in SETS[s]['items']], flush=True)
