"""glbfilm.py: pictures of a GLB without Blender: its own maps, clips and rock, back faces left out as in the game.
from glbfilm import G, strip ; g = G(path) ; g.shot('Attack', 29, az, el, at='B_L_UpperArm' or (x,y,z), size=.8) -> float image. Units: the GLB's metres, z up, he faces -y; az +90 = his left side."""
import io, json, math, struct
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as Ro
from rast import _l, ptr
from pathlib import Path
P = Path(__file__).resolve().parents[1]; Cz = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # glTF (y up) -> z up
class G:
    def __init__(s, path, rock=None, tier=0):
        s.path = str(path); b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = s.d = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5121: ('u1', 1), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4)}; C = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
        def ac(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t, z = T[a['componentType']]; c = C[a['type']]; return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
        def img(i): v = d['bufferViews'][d['images'][d['textures'][i]['source']]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(B[o:o + v['byteLength']])).convert('RGB')).astype('f4') / 255
        s.nodes = d['nodes']; s.name = [x.get('name', '') for x in s.nodes]; s.par = np.full(len(s.nodes), -1)
        for i, x in enumerate(s.nodes):
            for c in x.get('children', []): s.par[c] = i
        s.order = []; todo = [i for i in range(len(s.nodes)) if s.par[i] < 0]
        while todo: i = todo.pop(0); s.order.append(i); todo += s.nodes[i].get('children', [])
        s.V, s.F, s.N, s.UV, s.J, s.W, s.M, s.tex = [], [], [], [], [], [], [], []; o = 0; vn = [x['name'] for x in d.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
        for k, p in enumerate(d['meshes'][0]['primitives']):
            a = p['attributes']; m = p['material']
            for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []): m = q['material'] if tier in q['variants'] else m
            v = ac(a['POSITION']).astype(float); s.V.append(v); s.F.append(ac(p['indices']).reshape(-1, 3).astype('i4') + o); s.N.append(ac(a['NORMAL']).astype(float)); s.UV.append(ac(a['TEXCOORD_0'])); s.M.append(np.full(len(s.F[-1]), k)); s.tex.append(img(d['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index'])); o += len(v)
            if 'JOINTS_0' in a: s.J.append(ac(a['JOINTS_0']).astype(int)); s.W.append(ac(a['WEIGHTS_0']).astype(float))
        s.V, s.F, s.N, s.UV, s.M = map(np.concatenate, (s.V, s.F, s.N, s.UV, s.M)); s.anim = {}
        if s.J: s.J, s.W = np.concatenate(s.J), np.concatenate(s.W); sk = d['skins'][0]; s.jn = sk['joints']; s.ib = ac(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        for a in d.get('animations', []): s.anim[a['name']] = [(c['target']['node'], c['target']['path'], ac(a['samplers'][c['sampler']]['input'])[:, 0], ac(a['samplers'][c['sampler']]['output']).astype(float)) for c in a['channels']]
        s.rock = G(rock) if rock else None
    def world(s, clip, f):
        """every node's matrix at frame f (halves too), z up"""
        t = np.array([x.get('translation', (0, 0, 0)) for x in s.nodes], float); q = np.array([x.get('rotation', (0, 0, 0, 1)) for x in s.nodes], float); sc = np.ones((len(s.nodes), 3)); T_ = f / 30
        for n, path, ti, v in s.anim[clip] if clip else []:
            i = min(max(np.searchsorted(ti, T_ + 1e-6) - 1, 0), len(ti) - 1); j = min(i + 1, len(ti) - 1); u = 0 if i == j else np.clip((T_ - ti[i]) / (ti[j] - ti[i]), 0, 1); u = 0 if path == 'scale' or u < 1e-4 else u; a, b = v[i], v[j]
            if path == 'rotation': b = -b if a @ b < 0 else b; x = a * (1 - u) + b * u; q[n] = x / np.linalg.norm(x)
            elif path == 'translation': t[n] = a * (1 - u) + b * u
            else: sc[n] = a
        L = np.repeat(np.eye(4)[None], len(q), 0); L[:, :3, :3] = Ro.from_quat(q).as_matrix() * sc[:, None]; L[:, :3, 3] = t; o = L.copy()
        for i in s.order:
            if s.par[i] >= 0: o[i] = o[s.par[i]] @ L[i]
        return o
    def pose(s, clip, f):
        w = s.world(clip, f); m = (w[s.jn] @ s.ib); X = np.einsum('vk,vkab,vb->va', s.W, m[s.J][:, :, :3], np.c_[s.V, np.ones(len(s.V))]); N = np.einsum('vk,vkab,vb->va', s.W, m[s.J][:, :, :3, :3], s.N); return X @ Cz.T, N @ Cz.T, w
    def shot(s, clip, f, az, el, at=(0, 0, 1.2), size=1., res=420, wh=1., lab=None, bg=(.36, .38, .41), ss=2, grey=False, wire=False, shift=(0, 0, 0)):
        X, N, w = s.pose(clip, f); parts = [(X, N, s.F, s.UV, s.M, s.tex)]
        if s.rock is not None:
            q = w[s.name.index('Boulder')]
            if np.abs(np.linalg.det(q[:3, :3])) > 1e-6: parts.append(((s.rock.V @ q[:3, :3].T + q[:3, 3]) @ Cz.T, s.rock.N @ q[:3, :3].T @ Cz.T, s.rock.F, s.rock.UV, s.rock.M, s.rock.tex))
        at = Cz @ w[s.name.index(at)][:3, 3] if isinstance(at, str) else np.asarray(at, float); at = at + shift; a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r); H = res * ss; Wd = int(res * wh) * ss; best = np.full(H * Wd, -1e30); im = np.empty((H * Wd, 3)); im[:] = bg
        for x, nn, fc, uv, mt, tx in parts:
            fn = np.cross(x[fc[:, 1]] - x[fc[:, 0]], x[fc[:, 2]] - x[fc[:, 0]]); fr = np.flatnonzero(fn @ d > 0); f_ = np.ascontiguousarray(fc[fr].astype('i4')); t = x - at; k = H / size; p = np.ascontiguousarray(np.stack([Wd / 2 + (t @ r) * k, H / 2 - (t @ u) * k, t @ d * -1], 1).astype('f4')); zb = np.empty(H * Wd, 'f4'); idx = np.empty(H * Wd, 'i4'); bc = np.zeros((H * Wd, 3), 'f4'); _l.rast(ptr(p), ptr(f_), len(f_), Wd, H, ptr(zb), ptr(idx), ptr(bc)); h = np.flatnonzero(idx >= 0); dep = -np.einsum('ij,ij->i', p[f_[idx[h]], 2], bc[h]); o = dep > best[h]; h = h[o]; best[h] = dep[o]; g = fr[idx[h]]; t3 = fc[g]; b = bc[h]; n = (nn[t3] * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; c = np.empty((len(h), 3)); q = (uv[t3] * b[..., None]).sum(1)
            for m in np.unique(mt): z = mt[g] == m; T = tx[m]; hh, ww = T.shape[:2]; c[z] = T[np.clip((q[z, 1] * hh).astype(int), 0, hh - 1), np.clip((q[z, 0] * ww).astype(int), 0, ww - 1)] ** 2.2
            if grey: c[:] = .32
            l1 = -r * .45 + u * .75 + d * .5; l1 /= np.linalg.norm(l1); sh = .42 + 1.05 * np.clip(n @ l1, 0, 1) + .25 * np.clip(n @ (r * .8 + d * .5), 0, 1); im[h] = np.clip(c * sh[:, None] * 1.25, 0, 1) ** (1 / 2.2)
        o = im.reshape(res, ss, Wd // ss, ss, 3).mean((1, 3))
        if lab is not None: j = Image.fromarray((o * 255).astype('u1')); ImageDraw.Draw(j).text((5, 3), str(lab), fill=(255, 255, 255), font_size=max(14, res // 22)); o = np.asarray(j) / 255
        return o
def strip(cells, cols, out):
    h, w = cells[0].shape[:2]; o = np.zeros(((len(cells) + cols - 1) // cols * (h + 2), cols * (w + 2), 3))
    for i, c in enumerate(cells): y, x = i // cols * (h + 2), i % cols * (w + 2); o[y:y + h, x:x + w] = c
    Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')).save(out, quality=92) if str(out).endswith('jpg') else Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')).save(out)
