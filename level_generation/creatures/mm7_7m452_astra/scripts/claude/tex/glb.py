"""glb.py: small viewer for any creature GLB, shaded like the game's model shader (engine tangents, ORM with specular mask, region ramps). Fig(path, prop, node).view(...) -> float picture. Positions are turned to z up, front = -y."""
import io, json, math, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from tx import rast, un, axes
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); LU = np.array([.2126, .7152, .0722])
lin = lambda v: np.where(v > .04045, ((v + .055) / 1.055) ** 2.4, v / 12.92); srgb = lambda v: np.where(v > .0031308, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055, 12.92 * v)
class Glb:
    level = 0
    def __init__(s, p): b = Path(p).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; s.im = {}; s.path = p
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = NC[a['type']]; d = np.dtype(CT[a['componentType']]); st = v.get('byteStride') or c * d.itemsize; r = np.ndarray((a['count'], c), d, s.b, o, (st, d.itemsize)); r = np.array(r)
        return r / {'u1': 255., '<u2': 65535.}.get(CT[a['componentType']], 1.) if a.get('normalized') else r
    def tex(s, i):
        k = s.j['textures'][i]; k = k.get('source', next((x.get('source') for x in k.get('extensions', {}).values()), None))
        if k not in s.im:
            q = s.j['images'][k]; v = s.j['bufferViews'][q['bufferView']] if 'bufferView' in q else None; a = np.asarray(Image.open(io.BytesIO(s.b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) if v else Path(s.path).parent / q['uri']), 'f4') / 255; s.im[k] = a if a.ndim == 3 else a[..., None].repeat(3, 2)
        return s.im[k]
    def prims(s):
        if s.level:                                       # a far level: its mesh in the place of the near one
            b = [m for m in s.j['meshes'] if m['name'].endswith(f'_LOD{s.level}')]; i, n = next((i, n) for i, n in enumerate(s.j['nodes']) if 'mesh' in n); return [(i, n.get('skin'), p) for p in b[0]['primitives']]
        out = []; nm = lambda n: (n.get('name', '') + s.j['meshes'][n['mesh']].get('name', '')).upper()
        for i, n in enumerate(s.j['nodes']):
            if 'mesh' in n and not any(k in nm(n) for k in ('LOD1', 'LOD2', 'LOD3', 'SHADOW', 'ICOSPHERE')) and not n.get('extras', {}).get('lod', 0): out += [(i, n.get('skin'), p) for p in s.j['meshes'][n['mesh']]['primitives']]
        return out
    def pose(s, clip, t):
        N = s.j['nodes']; T = np.array([n.get('translation', [0, 0, 0]) for n in N], float); Q = np.array([n.get('rotation', [0, 0, 0, 1]) for n in N], float); S = np.array([n.get('scale', [1, 1, 1]) for n in N], float)
        for a in s.j.get('animations', []):
            if a['name'] != clip: continue
            for c in a['channels']:
                q = a['samplers'][c['sampler']]; x, y = s.acc(q['input'])[:, 0], s.acc(q['output']).astype(float); u = np.clip(t, x[0], x[-1]); k = int(np.clip(np.searchsorted(x, u) - 1, 0, max(len(x) - 2, 0))); k2 = min(k + 1, len(x) - 1); f = 0 if k2 == k else (u - x[k]) / (x[k2] - x[k]); A, B = y[k], y[k2]; i, w = c['target']['node'], c['target']['path']
                if w == 'rotation': B = B if A @ B >= 0 else -B; Q[i] = un(A * (1 - f) + B * f)
                elif w == 'translation': T[i] = A * (1 - f) + B * f
                elif w == 'scale': S[i] = A * (1 - f) + B * f
        L = np.zeros((len(N), 4, 4)); x, y, z, w = Q.T; L[:, :3, :3] = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1) * S[:, None]; L[:, :3, 3] = T; L[:, 3, 3] = 1; G = [None] * len(N); ch = {c for n in N for c in n.get('children', [])}
        for i, n in enumerate(N):
            if 'matrix' in n: L[i] = np.array(n['matrix']).reshape(4, 4).T
        def go(i, m): G[i] = m @ L[i]; [go(c, G[i]) for c in N[i].get('children', [])]
        [go(i, np.eye(4)) for i in range(len(N)) if i not in ch]; return np.array(G)
class Fig:
    def __init__(s, path, prop=None, node=None, scale=1.): s.g = Glb(path); s.p = Glb(prop) if prop else None; s.node = node; s.k = scale; s.nm = [n.get('name', '') for n in s.g.j['nodes']]
    def tris(s, clip, t, look=0):
        G = s.g.pose(clip, t); s.G = G; out = []
        for g in (s.g, s.p):
            if g is None: continue
            H = None if g is s.g else G[s.nm.index(s.node)]; Gp = G if H is None else g.pose('', 0)
            for i, sk, p in g.prims():
                a = {k: g.acc(v) for k, v in p['attributes'].items() if k in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0')}; f = g.acc(p['indices'])[:, 0].reshape(-1, 3).astype(int); v, n = a['POSITION'].astype(float), a['NORMAL'].astype(float)
                if sk is not None and 'JOINTS_0' in a: K = g.j['skins'][sk]; M = Gp[K['joints']] @ g.acc(K['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); A = np.einsum('ij,ijkl->ikl', a['WEIGHTS_0'], M[a['JOINTS_0'].astype(int)])
                else: A = np.repeat((Gp[i] if H is None else H @ Gp[i])[None], len(v), 0)
                v = (np.einsum('ijk,ik->ij', A[:, :3, :3], v) + A[:, :3, 3]) @ C * s.k; n = un(np.einsum('ijk,ik->ij', A[:, :3, :3], n) @ C); m = p.get('material', 0)
                for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []): m = q['material'] if look in q['variants'] else m
                out.append((g, g.j['materials'][m], v[f], n[f], a['TEXCOORD_0'].astype(float)[f] if 'TEXCOORD_0' in a else np.zeros((len(f), 3, 2))))
        return out
    def box(s, clip, t): v = np.vstack([x[2].reshape(-1, 3) for x in s.tris(clip, t)]); return v.min(0), v.max(0)
    def view(s, clip='Standing', t=0., az=0, el=5, at=None, size=2.2, w=500, h=700, look=0, ss=3, light='day', persp=None, only=None, sun=None, bg=(74, 80, 88)):
        """size = metres over the picture's height; at = middle (metres, z up)"""
        T = s.tris(clip, t, look); T = [T[i] for i in only] if only else T; r, u, d = A = axes(az, el); W_, H_ = w * ss, h * ss; k = H_ / size; at = np.asarray(at if at is not None else [0, 0, 1.0], float); V = np.vstack([x[2] for x in T]).reshape(-1, 3); q = (V - at) @ A.T; f_ = 1. if not persp else persp / np.maximum(persp - q[:, 2:3], .05); p = np.c_[W_ / 2 + q[:, :1] * k * f_, H_ / 2 - q[:, 1:2] * k * f_, -q[:, 2:3]]; F = np.arange(len(p)).reshape(-1, 3); a = p[F]; F = F[(a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1]) < 0]; _, idx, b = rast(p, F, W_, H_); hit = idx >= 0; face = F[idx[hit], 0] // 3; b = b[hit]; out = np.zeros((H_, W_, 3)); out[:] = lin(np.array(bg) / 255.); col = np.zeros((hit.sum(), 3)); e = np.cumsum([0] + [len(x[2]) for x in T])
        L = un((np.array(sun) if sun else np.array([-.45, .62, .64])) @ A); yy, xx = np.nonzero(hit)
        for i, (g, m, v, n, uv) in enumerate(T):
            j = np.flatnonzero((face >= e[i]) & (face < e[i + 1]))
            if not len(j): continue
            f, B = face[j] - e[i], b[j]; pb = m['pbrMetallicRoughness']; xy = np.einsum('ij,ijk->ik', B, uv[f]); ex = m.get('extras', {}); tt = v[f]; E1, E2 = tt[:, 1] - tt[:, 0], tt[:, 2] - tt[:, 0]; U1, U2 = uv[f][:, 1] - uv[f][:, 0], uv[f][:, 2] - uv[f][:, 0]; dt = U1[:, 0] * U2[:, 1] - U1[:, 1] * U2[:, 0]; dt = np.where(np.abs(dt) < 1e-14, 1e-14, dt)[:, None]; du = un((E1 * U2[:, 1:] - E2 * U1[:, 1:]) / dt); dv = un((E2 * U1[:, :1] - E1 * U2[:, :1]) / dt)
            def px(q):
                im = g.tex(q['index']); hh, ww = im.shape[:2]; x, y = xy[:, 0] % 1 * ww - .5, xy[:, 1] % 1 * hh - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]; g_ = lambda a, c: im[c % hh, a % ww]; return (g_(x0, y0) * (1 - fx) + g_(x0 + 1, y0) * fx) * (1 - fy) + (g_(x0, y0 + 1) * (1 - fx) + g_(x0 + 1, y0 + 1) * fx) * fy
            base = lin(px(pb['baseColorTexture'])[:, :3]) if 'baseColorTexture' in pb else np.ones((len(j), 3)); base = base * np.array(pb.get('baseColorFactor', [1, 1, 1, 1]))[:3]
            if 'openyamm_region_ramps' in ex:
                mk = px(ex['openyamm_region_mask']); lum = base @ LU
                for c, rp in enumerate(ex['openyamm_region_ramps']): x = np.linspace(*rp['range'], 16); q_ = np.stack([np.interp(lum, x, z) for z in np.array(rp['colors']).T], 1); base = base + (q_ - base) * mk[:, c:c + 1]
            N = un(np.einsum('ij,ijk->ik', B, n[f]))
            if 'normalTexture' in m: nm = px(m['normalTexture'])[:, :3] * 2 - 1; N = un(du * nm[:, :1] - dv * nm[:, 1:2] + N * nm[:, 2:3])
            o = px(pb['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in pb else np.ones((len(j), 3)); ro = np.clip(o[:, 1] * pb.get('roughnessFactor', 1), .08, 1); me = o[:, 2] * pb.get('metallicFactor', 1); sp = ex.get('openyamm_specular', 1.) * (o[:, 0] if ex.get('openyamm_specular_mask') else 1.); nl = np.clip(N @ L, 0, 1); Hv = un(L + d); nh, nv = np.clip(N @ Hv, 0, 1), np.clip(N @ d, .05, 1); f0 = .04 + (base - .04) * me[:, None]; a2 = ro ** 4; D_ = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2); vis = .25 / np.maximum((nl * (1 - ro / 2) + ro / 2) * (nv * (1 - ro / 2) + ro / 2), .05); up = .5 + .5 * N[:, 2:3]
            I, amb = (2.4, np.array([.30, .33, .38]) * (.55 + .45 * up) + np.array([.10, .09, .07]) * (1 - up)) if light == 'day' else (1.1, np.array([.20, .19, .18]) * (.6 + .4 * up)); c = base * (1 - me[:, None] * .75) * (nl[:, None] * I / np.pi * 1.35 + amb * 1.15) + f0 * (D_ * vis * nl * I * sp)[:, None] + base * me[:, None] * amb * .8 * sp[:, None]; col[j] = c
        out[hit] = np.clip(col, 0, 1.4); im = out.reshape(h, ss, w, ss, 3).mean((1, 3)); return Image.fromarray((np.clip(srgb(im), 0, 1) * 255 + .5).astype('u1'))
def grid(rows, out=None, bg=(74, 80, 88)):
    w = max(sum(i.width for i in r) for r in rows); o = Image.new('RGB', (w, sum(max(i.height for i in r) for r in rows)), bg); y = 0
    for r in rows:
        x = 0
        for i in r: o.paste(i, (x, y)); x += i.width
        y += max(i.height for i in r)
    if out: o.save(out)
    return o
