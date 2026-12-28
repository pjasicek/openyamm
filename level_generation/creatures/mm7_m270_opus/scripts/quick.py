"""Fast painted pictures of the rig without Blender (quick.c). quick.py <out.png> <spec> ... cols= res= tier=0|1|2|clay state=<folder> clips=<npz> part=A,B no=A,B ; spec = clip:frames:azimuth/elevation:x,y,z|joint[+x,y,z]:size
frames: 3 | 0-20 | 0-40/4 | all. The camera follows a named joint; with ~joint it follows only in the plane x, y of that joint. Import: scene(), shot()."""
import sys, ctypes, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; LIB = ctypes.CDLL(str(P / 'work/quick.so')); kw = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x) if __name__ == '__main__' else {}
def tiermap(maps, k):
    m = np.asarray(Image.open(maps / 'm270_region_mask.png').convert('RGB').resize((2048, 2048)), 'f4') / 255; a = np.asarray(Image.open(maps / 'm270_basecolor.png').convert('RGB'), 'f4') / 255
    if k is None: return (a * 255).astype('u1')
    a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); lum = a @ np.array([.2126, .7152, .0722], 'f4'); R = json.loads((maps / 'ramps.json').read_text())['ramps'][('m270_a', 'm270_b', 'm270_c')[k]]; q = a.copy()
    for i, r in enumerate(R): lo, hi = r['range']; s = m[..., i] > 0; x = np.clip((lum[s] - lo) / (hi - lo), 0, 1) * 15; f = np.minimum(x.astype(int), 14); c = np.array(r['colors'], 'f4'); w = m[..., i][s, None]; q[s] = q[s] * (1 - w) + w * (c[f] * (1 - (x - f))[:, None] + c[f + 1] * (x - f)[:, None])
    return (np.where(q < .0031308, 12.92 * q, 1.055 * q ** (1 / 2.4) - .055).clip(0, 1) * 255 + .5).astype('u1')
class Scene:
    def __init__(s, state=None, tier=0, clips=None, part=None, no=None):
        A = Path(state) if state else None; fr = A if A else P / 'work/frozen'; maps = A / 'maps' if A else P / 'work/maps'; s.g = np.load(A / 'rig.npz' if A else P / 'work/rig.npz'); s.c = np.load(clips or (A / 'clips.npz' if A else P / 'work/clips.npz')); s.NM = [str(x) for x in s.g['names']]; g = s.g; f, n, uv, t, pn = [], [], [], [], []; PN = [str(x) for x in g['parts']]
        if tier == 'clay' or not (fr / 'geo_Body.npz').exists():
            F = g['f']; V = g['v']; fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, F[:, k], fn) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; f, n, uv, t = [F], [vn[F]], [np.zeros((len(F), 3, 2))], [np.full(len(F), -1)]; pn = [g['part'][F[:, 0]]]; s.tex = []
        else:
            s.tex = [tiermap(maps, tier), np.asarray(Image.open(maps / 'm270_head_basecolor.png').convert('RGB'))]
            for i, w in enumerate(('Body', 'Head')): q = np.load(fr / f'geo_{w}.npz'); f.append(q['f']); n.append(q['n']); uv.append(q['uv'] * [1, -1] + [0, 1]); t.append(np.full(len(q['f']), i)); pn.append(q['part'])
        s.f, s.n, s.uv, s.t, s.p = map(np.concatenate, (f, n, uv, t, pn)); s.PN = PN; nm = np.array(PN)[s.p]; k = np.ones(len(nm), bool)
        if part: k &= np.array([x.startswith(tuple(part.split(','))) for x in nm])
        if no: k &= ~np.array([x.startswith(tuple(no.split(','))) for x in nm])
        s.f, s.n, s.uv, s.t, s.p = s.f[k], s.n[k], s.uv[k], s.t[k], s.p[k]; nm = nm[k]; s.glow = np.array([x.startswith('Eye') for x in nm]).astype('f4'); s.t = np.where(s.glow > 0, -1, s.t); C = dict(Skull=(.5, .42, .3), Jaw=(.5, .42, .3), Teeth=(.5, .4, .2), Bone=(.5, .42, .3), Blade=(.5, .42, .3), Hand=(.5, .42, .3), Trim=(.5, .28, .05), Crown=(.5, .28, .05), Belt=(.4, .2, .04), Skirt=(.14, .13, .2), Sleeve=(.14, .13, .2), Coif=(.14, .13, .2), Dome=(.14, .13, .2), Eye=(.9, .03, .02), Throat=(.02, .02, .02), SkirtIn=(.35, .05, .05), CoifIn=(.03, .02, .04), Niche=(.02, .02, .02), NeckPad=(.03, .03, .03), Core=(.02, .02, .02)); s.col = np.array([C.get(x.split('.')[0], (.33, .33, .36)) for x in nm], 'f4')
        q = np.load(fr / 'geo_Staff.npz'); s.S = (q['v'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T, q['f'], q['n'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T, q['uv'] * [1, -1] + [0, 1], np.array([str(x).startswith('Staff.crystal') for x in q['parts']])[q['part']]); s.staff = not part
        s.tex.append(np.asarray(Image.open(maps / 'm270_staff_basecolor.png').convert('RGB'))); s.A0 = g['R'].transpose(0, 2, 1); W = g['w']; s.top = np.argsort(-W, axis=1)[:, :4]; s.tw = np.take_along_axis(W, s.top, 1); s.tw = s.tw / s.tw.sum(1)[:, None]
    def pose(s, cl, f):
        R, p = s.c[cl + '|R'][f], s.c[cl + '|p'][f]; A = R @ s.A0; T = p - np.einsum('jab,jb->ja', A, s.g['pos']); M = np.einsum('vk,vkab->vab', s.tw, A[s.top]); return np.einsum('vab,vb->va', M, s.g['v']) + np.einsum('vk,vka->va', s.tw, T[s.top]), M, R, p
    def shot(s, cl, f, view, at, size, res=420, ss=2, X=None):
        V, M, R, p = s.pose(cl, f); V = V if X is None else X; n = np.einsum('fcab,fcb->fca', M[s.f], s.n); tri = V[s.f]; uv, t, col, gl = s.uv, s.t, s.col, s.glow
        if s.staff: i = s.NM.index('Staff'); sv, sf, sn, su, cr = s.S; k = len(s.tex) - 1; tri = np.concatenate([tri, (sv @ R[i].T + p[i])[sf]]); n = np.concatenate([n, sn @ R[i].T]); uv = np.concatenate([uv, su]); t = np.concatenate([t, np.full(len(sf), k)]); col = np.concatenate([col, np.zeros((len(sf), 3))]); gl = np.concatenate([gl, cr * .0])
        if isinstance(at, str):
            off = np.zeros(3)
            if '+' in at: at, o = at.split('+'); off = np.array(list(map(float, o.split(','))))
            at = (np.array(list(map(float, at.split(',')))) if ',' in at else p[s.NM.index(at)] if at[0] != '~' else p[s.NM.index(at[1:])] * [1, 1, 0]) + off
        az, el = (math.radians(float(x)) for x in view.split('/')); fw = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); rt = np.array([math.cos(az), math.sin(az), 0]); up = np.cross(rt, -fw) ; up = up * (1 if up[2] > 0 or abs(up[2]) < 1e-6 else -1); B = np.stack([rt, -up, -fw]); q = (tri - at) @ B.T; H = res * ss; q[..., :2] = q[..., :2] * H / size + H / 2; nn = n @ B.T
        z = np.full(H * H, 1e9, 'f4'); out = np.tile(np.array([.13, .15, .17], 'f4'), (H * H, 1)); idm = np.full(H * H, -1, 'i4'); FP = ctypes.POINTER(ctypes.c_float); IP = ctypes.POINTER(ctypes.c_int); a = lambda x, ty='f4': np.ascontiguousarray(x, ty); c = lambda x: x.ctypes.data_as(FP); q, nn, uv, col, gl, t = a(q), a(nn), a(uv), a(col), a(gl), a(t, 'i4'); tx = [a(x, 'u1') for x in s.tex]; TP = (ctypes.c_void_p * len(tx))(*[x.ctypes.data for x in tx]); ts = a([x.shape[0] for x in tx], 'i4')
        LIB.raster(len(q), c(q), c(nn), c(uv), t.ctypes.data_as(IP), c(col), c(gl), TP, ts.ctypes.data_as(IP), H, H, c(z), c(out), idm.ctypes.data_as(IP)); s.ids, s.z = idm, z; o = out.reshape(res, ss, res, ss, 3).mean((1, 3)); return Image.fromarray((np.clip(o * 1.0, 0, 1) ** (1 / 2.05) * 255).astype('u1'))
def frames(sp, n):
    if sp == 'all': return list(range(n))
    a, _, st = sp.partition('/'); a, _, b = a.partition('-'); return list(range(int(a), min(int(b or a), n - 1) + 1, int(st or 1)))
def sheet(ims, cols, labels=None):
    w, h = ims[0].size; S = Image.new('RGB', (w * cols, h * -(-len(ims) // cols)))
    for i, im in enumerate(ims):
        im = im.copy(); ImageDraw.Draw(im).text((4, 3), labels[i] if labels else '', fill=(255, 235, 120)); S.paste(im, (i % cols * w, i // cols * h))
    return S
if __name__ == '__main__':
    T = kw.get('tier', '0'); s = Scene(kw.get('state'), T if T == 'clay' else int(T), kw.get('clips'), kw.get('part'), kw.get('no')); ims, lb = [], []
    for sp in [x for x in sys.argv[2:] if '=' not in x]:
        cl, fr, view, at, size = sp.split(':')
        for f in frames(fr, len(s.c[cl + '|R'])): ims.append(s.shot(cl, f, view, at, float(size), int(kw.get('res', 420)))); lb.append(f'{cl} {f} {view}')
    sheet(ims, int(kw.get('cols', 6)), lb).save(sys.argv[1]); print('QUICK', sys.argv[1], len(ims))
