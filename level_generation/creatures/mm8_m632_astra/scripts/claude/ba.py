"""One JPEG per fault, state before my work (left) and now (right), same clip, camera and clay: ba.py <F-name> <clip> <t,..> <joint or x,y,z mm> <size mm> <az:el,..> [res] [turn=yaw,pitch] -> review/claude/fixes/<name>_before.jpg, _after.jpg
Several times or views are put side by side. Coordinates: x his left, y forward, z up."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from fk import G
from rast import portrait, vnorm
from PIL import Image
P = Path(__file__).resolve().parents[2]; O = P / 'review/claude/fixes'; O.mkdir(exist_ok=True)
SETS = dict(before=(P / 'work/before_claude/mm8_m632.glb', P / 'work/before_claude/mm8_m632_crossbow_astra.glb'), after=(P / 'export/mm8_m632.glb', P / 'export/mm8_m632_crossbow_astra.glb'))
def half(y, p):
    y, p = np.radians([y, p]); s, c = np.sin, np.cos; r = np.array([[c(y), s(y) * s(p), s(y) * c(p)], [0, c(p), -s(p)], [-s(y), c(y) * s(p), c(y) * c(p)]]); u, _, v = np.linalg.svd(np.eye(3) + r); return u @ v
class M:
    def __init__(s, key):
        a, b = SETS[key]; s.g = G('', a); s.b = G('', b); s.V, s.J, s.W, s.F, s.w = [], [], [], [], {}; n = 0; lod = lambda g: [m for m in g.j['meshes'] if not any(k in (m.get('name') or '') for k in ('LOD', 'Shadow', 'lod', 'shadow'))][0]['primitives']
        for p in lod(s.g): t = p['attributes']; v = s.g.acc(t['POSITION']).astype(float); s.V.append(np.c_[v, np.ones(len(v))]); s.J.append(s.g.acc(t['JOINTS_0']).astype(int)); s.W.append(s.g.acc(t['WEIGHTS_0']).astype(float)); s.F.append(s.g.acc(p['indices']).reshape(-1, 3).astype(int) + n); n += len(v)
        s.V, s.J, s.W = map(np.vstack, (s.V, s.J, s.W)); s.bv = []
        for p in lod(s.b)[:1]: v = s.b.acc(p['attributes']['POSITION']).astype(float); s.bv.append(np.c_[v, np.ones(len(v))]); s.F.append(s.b.acc(p['indices']).reshape(-1, 3).astype(int) + n); n += len(v)
        s.bv = np.vstack(s.bv); s.F = np.vstack(s.F); k = s.g.j['skins'][0]; s.names = [s.g.n[i]['name'] for i in k['joints']]; s.ib = s.g.acc(k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        q = np.r_[s.V[:, :3], s.bv[:, :3] + 50]; _, u = np.unique(q.round(5), axis=0, return_inverse=True); s.weld = u.ravel()
    def at(s, clip, t, turn=(0, 0)):
        if clip not in s.w: s.w[clip] = s.g.world(clip)
        ts, w = s.w[clip]; i = abs(ts - t).argmin(); z = {k: w[k][i].copy() for k in s.names}
        if any(turn):
            r = half(*turn)
            for k in ('B_Neck', 'B_Head'):
                o = z[k][:3, 3].copy()
                for h in ((k, 'B_Head') if k == 'B_Neck' else (k,)): z[h][:3, :3] = r @ z[h][:3, :3]; z[h][:3, 3] = o + r @ (z[h][:3, 3] - o)
        A = np.stack([z[k] for k in s.names]) @ s.ib; v = np.einsum('vk,vkab,vb->va', s.W, A[s.J][..., :3, :], s.V); v = np.vstack([v, s.bv @ w['Crossbow'][i][:3].T]); return v[:, [0, 2, 1]] * [1, -1, 1], {k: w[k][i][:3, 3][[0, 2, 1]] * [1, -1, 1] for k in w}
def shot(m, clip, t, at, size, az, el, res, turn=(0, 0), persp=4):
    v, j = m.at(clip, t, turn); c = j[at] if at in j else np.array([float(x) for x in at.split(',')]) * [.001, -.001, .001]; f = m.F; fw = m.weld[f]; vv = np.zeros((m.weld.max() + 1, 3)); vv[m.weld] = v; n = vnorm(vv, fw)[m.weld]
    return portrait(v, f, np.full((len(f), 3), .58), az, el, c, size / 1000, res, ss=2, n=n, persp=persp)
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=') for x in sys.argv[1:] if '=' in x); turn = tuple(float(x) for x in kw.get('turn', '0,0').split(',')); res = int(A[6]) if len(A) > 6 else 460
    for key in kw.get('only', 'before,after').split(','):
        m = M(key); cells = [shot(m, A[1], t, A[3], float(A[4]), *map(float, q.split(':')), res, turn) for t in map(float, A[2].split(',')) for q in A[5].split(',')]; Image.fromarray((np.clip(np.hstack(cells), 0, 1) * 255).astype('u1')).save(O / f'{A[0]}_{key}.jpg', quality=90)
