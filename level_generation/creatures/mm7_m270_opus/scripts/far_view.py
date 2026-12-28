"""far_view.py: LOD0 or a far level (work/reduce) in any pose of clips.npz, painted, by far.c (light on the stored normal, mips, both faces for the far levels). Module for far_cmp.py; by hand:
far_view.py <out.png> px=<height of the picture's object in px, 1.9 m> zoom= levels=0,1 tier=0 size= [grey=1] spec..   spec = clip:frame:azimuth:elevation[:dx,dy,dz]. One row per level."""
import sys, ctypes
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); from quick import tiermap
import json
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; M = P / 'work/maps'; LIB = ctypes.CDLL(str(P / 'work/far.so')); un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
G = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); NM = [str(x) for x in G['names']]; CL = dict(np.load(P / 'work/clips.npz')); SI = NM.index('Staff'); AX = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); BIN = G['R'].transpose(0, 2, 1); TIER = ('m270_a', 'm270_b', 'm270_c'); _T = {}
def ramp(a, m, k):
    """a: linear base, m: mask; the game's recolour"""
    lum = a @ np.array([.2126, .7152, .0722], 'f4'); q = a.copy()
    for i, r in enumerate(json.loads((M / 'ramps.json').read_text())['ramps'][TIER[k]]): lo, hi = r['range']; x = np.clip((lum - lo) / (hi - lo), 0, 1) * 15; f = np.minimum(x.astype(int), 14); c = np.array(r['colors'], 'f4'); w = m[..., i][..., None]; q = q * (1 - w) + w * (c[f] * (1 - (x - f))[..., None] + c[f + 1] * (x - f)[..., None])
    return q
def mips(a):
    o = [np.ascontiguousarray(a, 'f4')]
    while o[-1].shape[0] > 1: b = o[-1]; o.append(np.ascontiguousarray((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4))
    return o
def img(f): return lin(np.asarray(Image.open(f).convert('RGB'), 'f4') / 255)
def tex(key, tier):
    if (key, tier) not in _T:
        if key == '0b': a = lin(tiermap(M, tier).astype('f4') / 255), None
        elif key == '0h': a = img(M / 'm270_head_basecolor.png'); hm = M / 'm270_head_region_mask.png'; a = (ramp(a, np.asarray(Image.open(hm).convert('RGB').resize(a.shape[1::-1]), 'f4') / 255, tier) if hm.exists() else a), None
        elif key == '0e': g = img(M / 'm270_eye_glow.png'); a = g * 0 + np.array([.02, 0, 0], 'f4'), g
        elif key == '0w': a = img(M / 'm270_staff_basecolor.png'), None
        elif key == '0c': cg = np.array(json.loads((P / 'scripts/tune.json').read_text())['crystal_glow']['colour'], 'f4'); a = img(M / 'm270_staff_basecolor.png'), img(M / 'm270_crystal_glow.png') * cg
        elif key[0] == 'w': cg = np.array(json.loads((P / 'scripts/tune.json').read_text())['crystal_glow']['colour'], 'f4'); a = img(O / f'maps/{key}_basecolor.png'), img(O / f'maps/{key}_glow.png') * cg
        else: a = ramp(img(O / f'maps/{key}_basecolor.png'), np.asarray(Image.open(O / f'maps/{key}_mask.png').convert('RGB'), 'f4') / 255, tier), img(O / f'maps/{key}_glow.png')
        g = a[1]; g = np.repeat(np.repeat(g, len(a[0]) // len(g), 0), len(a[0]) // len(g), 1) if g is not None and len(g) < len(a[0]) else g
        _T[key, tier] = (mips(a[0]), mips(g) if g is not None else None)
    return _T[key, tier]
def level(l, tier=0, grey=False, staff=True):
    l = str(l); out = []; add = lambda v, f, n, uv, t, w, two, lab: out.append(dict(v=v, f=f, n=n, uv=None if uv is None else uv * [1, -1] + [0, 1], tex=None if grey or t is None else t, w=w, two=two, lab=lab))
    if l == '0':
        for g, t in (('Body', '0b'), ('Head', '0h'), ('Staff', '0w')):
            z = np.load(P / f'work/frozen/geo_{g}.npz', allow_pickle=True); pn = np.array([str(x) for x in z['parts']])[z['part']]; e = pn == 'Eye' if g != 'Staff' else np.char.startswith(pn, 'Staff.crystal')
            if g == 'Staff' and not staff: continue
            for k, t_ in ((~e, t), (e, '0e' if g == 'Head' else '0c')):
                if k.any(): add(z['v'], z['f'][k], z['n'][k], z['uv'][k], tex(t_, tier) if not grey else None, None if g == 'Staff' else G['w'], False, pn[k])
    else:
        for k in (l, 'w' + l[0]) if staff and l[0] != 's' else (l,): z = np.load(O / f'geo_{k}.npz'); ok = (O / f'maps/{k}_basecolor.png').exists() and l[0] != 's' and not grey; add(z['v'], z['f'], z['n'], np.load(O / f'uv_{k}.npz')['uv'] if ok else None, tex(k, tier) if ok else None, None if k[0] == 'w' else z['w'], k[0] != 'w', z['lab'].astype(str))
    return out
def at(k, f):
    """frame f of a clip, also half frames"""
    R, p = CL[k + '|R'], CL[k + '|p']; i = int(f)
    if f == i: return R[i], p[i]
    from scipy.spatial.transform import Rotation as Ro; j = min(i + 1, len(R) - 1); a, b = Ro.from_matrix(R[i]), Ro.from_matrix(R[j]); return (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * (f - i))).as_matrix(), p[i] * (1 - f + i) + p[j] * (f - i)
def pose(m, R, p):
    if m['w'] is None: A = R[SI]; return m['v'] @ AX.T @ A.T + p[SI], m['n'] @ AX.T @ A.T
    A = R @ BIN; T = p - np.einsum('jab,jb->ja', A, G['pos']); X = np.einsum('vj,jab->vab', m['w'], A, optimize=True); return np.einsum('vab,vb->va', X, m['v']) + m['w'] @ T, un(np.einsum('fkab,fkb->fka', X[m['f']], m['n']))
def picture(meshes, posed, az, el, c, size, px, ss=4, bg=(.32, .36, .42), z=None):
    zs = z
    H = px * ss; a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(d, r); B = np.stack([r, -u, -d]); z = np.full(H * H, 1e9, 'f4'); out = np.tile(np.array(bg, 'f4'), (H * H, 1)); lit = np.zeros(H * H, 'f4'); FP = ctypes.POINTER(ctypes.c_float)
    q_ = lambda x: x.ctypes.data_as(FP)
    for m, (x, n) in zip(meshes, posed):
        q = (x[m['f']] - c) @ B.T; q[..., :2] = q[..., :2] * H / size + H / 2; q = np.ascontiguousarray(q, 'f4'); n = np.ascontiguousarray(n @ B.T, 'f4'); uv = np.ascontiguousarray(m['uv'] if m['uv'] is not None else np.zeros((len(q), 3, 2)), 'f4'); t = m['tex']; L = len(t[0]) if t else 0; TP = (ctypes.c_void_p * max(L, 1))(*([y.ctypes.data for y in t[0]] if t else [None])); g = t[1] if t else None; g = [y for y in g] if g is not None else None
        GP = (ctypes.c_void_p * max(L, 1))(*[g[min(i, len(g) - 1)].ctypes.data for i in range(L)]) if g is not None and len(g) == L else None; ts = np.array([y.shape[0] for y in t[0]] if t else [1], 'i4'); assert g is None or GP is not None, 'glow and base differ in size'
        LIB.far_raster(len(q), q_(q), q_(n), q_(uv), int(m['two']), L, TP, GP, ts.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), H, H, q_(z), q_(out), q_(lit))
    if zs is not None: zs.append(z)
    f = lambda y, k: y.reshape(px, ss, px, ss, k).mean((1, 3)); return f(out, 3), f(lit, 1)[..., 0]
def centre(p, dead=False): r = p[NM.index('B_Pelvis')]; return np.array([r[0], r[1], .9]) if not dead else np.array([r[0], r[1], .15])
if __name__ == '__main__':
    o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); S = [a.split(':') for a in sys.argv[2:] if '=' not in a]; px, zoom, size = int(o.get('px', 220)), int(o.get('zoom', 1)), float(o.get('size', 2.1)); N = int(round(px * size / 1.9)); rows = []
    for l in o.get('levels', '0,1').split(','):
        m = level(l, int(o.get('tier', 0)), 'grey' in o); r = []
        for s in S: R, p = at(s[0], float(s[1])); c = centre(p, s[0] == 'Dead') + (np.array([float(x) for x in s[4].split(',')]) if len(s) > 4 else 0); a, _ = picture(m, [pose(x, R, p) for x in m], float(s[2]), float(s[3]), c, size, N, int(o.get('ss', 4))); im = Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).resize((N * zoom,) * 2, 0); ImageDraw.Draw(im).text((4, 3), f'LOD{l} {":".join(s[:4])}', fill=(255, 235, 120)); r.append(np.asarray(im))
        rows.append(np.hstack(r))
    Image.fromarray(np.vstack(rows)).save(sys.argv[1]); print(sys.argv[1])
