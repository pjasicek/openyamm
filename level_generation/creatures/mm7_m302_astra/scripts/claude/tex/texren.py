"""texren.py: textured software renderer for any model of the wave (numpy): near level, base colour with the tier's ramps, normal map, roughness and highlight mask, one key and one fill light. The same light and camera for the
candidate and for accepted models. Tex(glb, look, extra=[(glb, node)]).shot(clip, second, camera, size) ; cameras as in ren.cam."""
import io, json, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(D), str(D.parent)]
from ren import *
L_ = np.array([.2126, .7152, .0722]); s2l = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
class Surf:
    def __init__(s, g, look, level=0):
        s.g = g; j = g.j; s.v, s.n, s.uv, s.f, s.m, s.j, s.w = [], [], [], [], [], [], []; o = 0; s.mats = []; s.cache = {}
        vs = [x['name'] for x in j.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]; li = vs.index(look) if look in vs else (look if isinstance(look, int) else 0)
        for p in j['meshes'][min(level, len(j['meshes']) - 1)]['primitives']:
            a = p['attributes']; x = g.acc(a['POSITION']); s.v.append(x); s.n.append(g.acc(a['NORMAL'])); s.uv.append(g.acc(a['TEXCOORD_0'])); f = g.acc(p['indices']).reshape(-1, 3).astype(int); s.f.append(f + o); o += len(x)
            m = p['material']
            for q in p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if li in q['variants']: m = q['material']
            s.m.append(np.full(len(f), len(s.mats))); s.mats.append(s.material(j['materials'][m]))
            if 'JOINTS_0' in a: s.j.append(g.acc(a['JOINTS_0']).astype(int)); s.w.append(g.acc(a['WEIGHTS_0']).astype(float))
        s.v, s.n, s.uv, s.f = np.vstack(s.v).astype(float), np.vstack(s.n).astype(float), np.vstack(s.uv).astype(float), np.vstack(s.f); s.m = np.concatenate(s.m); s.j = np.vstack(s.j) if s.j else None; s.w = np.vstack(s.w) if s.w else None
    def img(s, t, mode='RGB'):
        k = (t['index'], mode)
        if k not in s.cache:
            j = s.g.j; im = j['images'][j['textures'][t['index']]['source']]; v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); s.cache[k] = np.asarray(Image.open(io.BytesIO(bytes(s.g.b[o:o + v['byteLength']]))).convert(mode), 'f4') / 255
        return s.cache[k]
    def material(s, m):
        p = m['pbrMetallicRoughness']; x = m.get('extras', {}); c = s2l(s.img(p['baseColorTexture'])).astype('f4')
        if 'openyamm_region_ramps' in x:
            k = s.img(x['openyamm_region_mask'], 'RGBA'); H, Wd = c.shape[:2]; k = np.stack([np.asarray(Image.fromarray(k[..., i]).resize((Wd, H), 1)) for i in range(4)], -1); l = c @ L_; o = c * np.clip(1 - k[..., :len(x['openyamm_region_ramps'])].sum(-1), 0, 1)[..., None]
            for i, r in enumerate(x['openyamm_region_ramps']): q = np.array(r['colors']); xs = np.linspace(*r['range'], len(q)); o += np.stack([np.interp(l, xs, q[:, a]) for a in range(3)], -1) * k[..., i, None]
            c = o.astype('f4')
        return dict(c=c, n=s.img(m['normalTexture']) * 2 - 1 if 'normalTexture' in m else None, o=s.img(p['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in p else None, spec=x.get('openyamm_specular', 1.) if x.get('openyamm_specular_mask') else 0.)
def sample(a, uv): h, w = a.shape[:2]; x, y = uv[:, 0] * w - .5, uv[:, 1] * h - .5; i, k = np.floor(x).astype(int), np.floor(y).astype(int); u, v = (x - i)[:, None], (y - k)[:, None]; g = lambda p, q: a[np.clip(q, 0, h - 1), np.clip(p, 0, w - 1)]; return (g(i, k) * (1 - u) + g(i + 1, k) * u) * (1 - v) + (g(i, k + 1) * (1 - u) + g(i + 1, k + 1) * u) * v
class Tex:
    def __init__(s, path, look=0, extra=(), level=0):
        s.g = G('', path); s.b = Surf(s.g, look, level); k = s.g.j['skins'][0]; s.names = [s.g.n[i]['name'] for i in k['joints']]; s.ib = s.g.acc(k['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); s.x = [(Surf(G('', p), look, level), n) for p, n in extra]; s.cache = {}
    def at(s, clip, sec):
        if clip not in s.cache: s.cache[clip] = s.g.world(clip)
        t, w = s.cache[clip]; i = int(np.argmin(abs(t - sec))); return {k: m[i] for k, m in w.items()}
    def pose(s, M):
        A = np.array([M[k] for k in s.names]) @ s.ib; m = np.einsum('vk,vkab->vab', s.b.w, A[s.b.j]); V = [np.einsum('vab,vb->va', m[:, :3], np.c_[s.b.v, np.ones(len(s.b.v))])]; N = [np.einsum('vab,vb->va', m[:, :3, :3], s.b.n)]
        for q, n in s.x: a = M[n]; V.append(q.v @ a[:3, :3].T + a[:3, 3]); N.append(q.n @ a[:3, :3].T)
        return V, [unit(n) for n in N]
    def shot(s, clip, sec, c, size=(420, 520), ss=2, bg=BG, only=None, key=(-.55, .75, .62), lit=(.36, .95, .20)):
        """only(part positions in model space) -> keep vertex mask is not needed: cut with only = function of (vertices, faces) -> face mask"""
        V, Ns = s.pose(s.at(clip, sec)); w, h = size[0] * ss, size[1] * ss; Z = np.full(w * h, np.inf); img = np.tile((bg / 255) ** 2.2, (w * h, 1)); R = c['R']
        for q, v, n in zip([s.b] + [e[0] for e in s.x], V, Ns):
            x = (v - c['eye']) @ R; z = -x[:, 2]; p = x[:, :2] / np.maximum(z, .05)[:, None] * c['k'] * h if c['persp'] else x[:, :2] / c['H'] * h; p = p * [1, -1] + [w / 2, h / 2]; f, fm = q.f, q.m
            if c['persp']: k = (z[f] > .06).all(1); f, fm = f[k], fm[k]
            if only is not None: k = only(v, f); f, fm = f[k], fm[k]
            a, b, d = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]; b, d = b - a, d - a; det = b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]; lo = np.maximum(0, np.ceil(p[f].min(1))).astype(int); hi = np.minimum([w - 1, h - 1], np.floor(p[f].max(1))).astype(int); dx, dy = (hi - lo + 1).T; ids = np.flatnonzero((det < -1e-9) & (dx > 0) & (dy > 0)); T = np.full(w * h, -1); BB = np.zeros((w * h, 2)); area = dx[ids] * dy[ids]
            for bl in np.split(ids, np.flatnonzero(np.diff(np.cumsum(area) // 900000)) + 1):
                if not len(bl): continue
                m = dx[bl] * dy[bl]; i = np.repeat(bl, m); r_ = np.arange(len(i)) - np.repeat(np.cumsum(m) - m, m); px = lo[i, 0] + r_ % dx[i]; py = lo[i, 1] + r_ // dx[i]; u, t = px - a[i, 0], py - a[i, 1]; l = (u * d[i, 1] - t * d[i, 0]) / det[i]; r = (t * b[i, 0] - u * b[i, 1]) / det[i]; ok = (l >= -1e-6) & (r >= -1e-6) & (l + r <= 1 + 1e-6); i, l, r, k = i[ok], l[ok], r[ok], (py * w + px)[ok]; zz = z[f[i]]
                iz = np.stack([(1 - l - r) / zz[:, 0], l / zz[:, 1], r / zz[:, 2]], 1) if c['persp'] else np.stack([1 - l - r, l, r], 1); zd = 1 / iz.sum(1) if c['persp'] else (iz * zz).sum(1); np.minimum.at(Z, k, zd); e = Z[k] == zd; T[k[e]] = i[e]; B_ = iz / iz.sum(1)[:, None]; BB[k[e]] = B_[e][:, 1:]
            hit = np.flatnonzero(T >= 0); fi = T[hit]; t = f[fi]; B = np.c_[1 - BB[hit].sum(1), BB[hit]]; N = unit(np.einsum('va,vab->vb', B, n[t])); X = np.einsum('va,vab->vb', B, v[t]); uv = np.einsum('va,vab->vb', B, q.uv[t]); C = np.zeros((len(hit), 3)); S = np.zeros(len(hit)); Ro = np.ones(len(hit))
            e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; u1, u2 = q.uv[f[:, 1]] - q.uv[f[:, 0]], q.uv[f[:, 2]] - q.uv[f[:, 0]]; dt = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; dt = np.where(abs(dt) < 1e-14, 1e-14, dt); Ta = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / dt[:, None]; Bi = (e2 * u1[:, :1] - e1 * u2[:, :1]) / dt[:, None]      # tangent along u, bitangent along v (down in the picture)
            for i, mt in enumerate(q.mats):
                k = fm[fi] == i
                if not k.any(): continue
                C[k] = sample(mt['c'], uv[k])
                if mt['n'] is not None: nt = sample(mt['n'], uv[k]); n0 = N[k]; ta = Ta[fi[k]]; ta = unit(ta - n0 * (ta * n0).sum(1)[:, None]); bi = Bi[fi[k]]; bi = unit(bi - n0 * (bi * n0).sum(1)[:, None]); N[k] = unit(ta * nt[:, :1] - bi * nt[:, 1:2] + n0 * nt[:, 2:])
                if mt['o'] is not None: o = sample(mt['o'], uv[k]); S[k] = o[:, 0] * mt['spec']; Ro[k] = o[:, 1]
            E = unit((c['eye'] - X) if c['persp'] else np.tile(R[:, 2], (len(X), 1))); out = C * (lit[0] + .10 * N[:, 1:2])
            for d_, st in ((key, lit[1]), ((.9, .25, .1), lit[2])): l = R @ unit(np.array(d_, float)); nl = np.maximum(N @ l, 0)[:, None]; hv = unit(E + l); a_ = np.clip(Ro, .1, 1) ** 2; nh = np.maximum((N * hv).sum(1), 0); D_ = a_ ** 2 / (np.pi * ((nh ** 2 * (a_ ** 2 - 1) + 1) ** 2)); out += st * nl * (C + (.05 * S * np.minimum(D_, 40) * 1.6)[:, None])
            img[hit] = out
        zi = np.where(np.isfinite(Z), Z, 1e3).reshape(h, w); sh = np.zeros((h, w)); pm = c['H'] / h
        for r in (.006, .018, .045):
            u = max(1, int(r / pm))
            for ax in (0, 1):
                for d_ in (-u, u): dz = zi - np.roll(zi, d_, ax); sh += np.clip(dz / r - .5, 0, 1) * np.clip(1.2 - dz / .12, 0, 1)
        img = img.reshape(h, w, 3) * np.exp(-.06 * sh * (zi < 900))[..., None]; o = np.clip(img, 0, 1); im = Image.fromarray((np.where(o <= .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055) * 255).astype('u1')); return im.resize(size, Image.LANCZOS) if ss > 1 else im
