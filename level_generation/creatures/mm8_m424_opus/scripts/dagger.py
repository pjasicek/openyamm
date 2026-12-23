"""The dagger of both dark elves (m424 and m428), after the sprite: long narrow double-edged blade with a ridge, gold cross guard with turned, knobbed ends, gold
pommel, leather-wrapped grip. Same frame as the installed one: y up the blade, x towards the edges, z the flat, origin in the middle of the grip. Closed parts, wound
outwards, single-sided, own 512 texture, three smaller LODs and the tier variants m424_a/b/c. Pure numpy. Writes export/mm8_m424_dagger_opus.glb."""
import json, struct, io, math
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; N = 512; TIP = .375
R_ = {'blade0': (4, 6, 92, 500), 'blade1': (100, 6, 92, 500), 'grip': (204, 6, 148, 170), 'pommel': (204, 188, 148, 96), 'guard': (364, 6, 96, 260), 'knob': (364, 280, 96, 60)}      # x, y, w, h in the texture
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def uvr(part, u, v): x, y, w, h = R_[part]; return ((x + 1 + u * (w - 2)) / N, (y + 1 + v * (h - 2)) / N)
class Mesh:
    def __init__(s): s.v, s.n, s.t, s.f = [], [], [], []
    def tri(s, p, uv, n=None):
        p = np.asarray(p, float); g = np.cross(p[1] - p[0], p[2] - p[0]); a = np.linalg.norm(g)
        if a < 1e-12: return
        o = len(s.v); s.v += p.tolist(); s.t += list(uv); s.n += ([g / a] * 3 if n is None else [x / np.linalg.norm(x) for x in np.asarray(n)]); s.f.append((o, o + 1, o + 2))
def lathe(m, part, rows, cap0, cap1):
    """rows (R, S, 3): rings along the part, wound outwards; smooth normals; caps closed to a point."""
    R, S = rows.shape[:2]; c = rows.mean(1); q = np.concatenate([rows, rows[:, :1]], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; L /= L[-1]
    nr = np.zeros((R, S, 3))
    for i in range(R):
        for j in range(S):
            a = rows[min(i + 1, R - 1), j] - rows[max(i - 1, 0), j]; b = rows[i, (j + 1) % S] - rows[i, j - 1]; x = np.cross(b, a); nr[i, j] = x / (np.linalg.norm(x) + 1e-12)
            if nr[i, j] @ (rows[i, j] - c[i]) < 0: nr[i, j] *= -1
    nr = np.concatenate([nr, nr[:, :1]], 1)
    def T(ix):
        p = [q[i, j] for i, j in ix]; n = [nr[i, j] for i, j in ix]; g = np.cross(p[1] - p[0], p[2] - p[0]); k = 1 if g @ sum(n) > 0 else -1; o = [0, 1, 2][::k]
        m.tri([p[x] for x in o], [uvr(part, ix[x][1] / S, 1 - L[ix[x][0]]) for x in o], [n[x] for x in o])
    for i in range(R - 1):
        for j in range(S): T([(i, j), (i, j + 1), (i + 1, j + 1)]); T([(i, j), (i + 1, j + 1), (i + 1, j)])
    for on, i, d in ((cap0, 0, c[0] - c[1]), (cap1, R - 1, c[-1] - c[-2])):
        if on:
            d = d / np.linalg.norm(d)
            for j in range(S):
                p = [c[i], q[i, j], q[i, j + 1]]; n = [d, d * .6 + nr[i, j], d * .6 + nr[i, j + 1]]; w = 1 - L[i]; uv = [uvr(part, (j + .5) / S, w), uvr(part, j / S, w), uvr(part, (j + 1) / S, w)]
                o = [0, 1, 2] if np.cross(p[1] - p[0], p[2] - p[0]) @ d > 0 else [0, 2, 1]; m.tri([p[x] for x in o], [uv[x] for x in o], [n[x] for x in o])
def ring(c, x, z, rx, rz, S, sq=1.0, ph=0.0): a = np.arange(S) * 2 * math.pi / S + ph; k = lambda t: np.sign(t) * np.abs(t) ** sq; return np.asarray(c) + np.outer(k(np.cos(a)) * rx, x) + np.outer(k(np.sin(a)) * rz, z)
BLADE = ([.052, .066, .072, .150, .245, .318, .352, TIP], [.0125, .0125, .0150, .0143, .0128, .0104, .0066, 0], [.0042, .0042, .0042, .0038, .0032, .0025, .0017, 0])
def build(l):
    m = Mesh(); X, Y, Z = np.eye(3); ys = [BLADE[0], [.052, .072, .245, .345, TIP], [.052, .30, TIP], [.052, .30, TIP]][l]; hw, th = (np.interp(ys, BLADE[0], b) for b in BLADE[1:])
    for k, sz in ((0, 1), (1, -1)):                          # each flat: two faces that meet in the ridge, hard edges
        for sx in (1, -1):
            for i in range(len(ys) - 1):
                P4 = [(0, ys[i], sz * th[i]), (sx * hw[i], ys[i], 0), (sx * hw[i + 1], ys[i + 1], 0), (0, ys[i + 1], sz * th[i + 1])]; v = [1 - (y - ys[0]) / (TIP - ys[0]) for y in (ys[i], ys[i], ys[i + 1], ys[i + 1])]; h = [0, hw[i], hw[i + 1], 0]; uv = [uvr(f'blade{k}', .5 + .5 * sx * a / .0155, b) for a, b in zip(h, v)]
                for t in ((0, 1, 2), (0, 2, 3)):
                    p = np.array([P4[x] for x in t]); o = t if np.cross(p[1] - p[0], p[2] - p[0])[2] * sz > 0 else t[::-1]; m.tri([P4[x] for x in o], [uv[x] for x in o])
    # guard: a bar that swells in the middle, its arms bend towards the blade and end in knobs
    for s in (1, -1):
        c = [[(0, .0510), (.016, .0510), (.036, .0540), (.049, .0665)], [(0, .051), (.030, .0525), (.049, .0665)], [(0, .051), (.049, .064)], [(0, .051), (.049, .064)]][l]; r = np.interp([a for a, _ in c], [0, .013, .030, .042, .049], [.0088, .0080, .0050, .0044, .0050]); S = [5, 4, 3, 3][l]
        c = np.array([[s * a, b, 0] for a, b in c]); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; rows = np.array([ring(c[i], np.cross(Z, t[i]) * s, Z, r[i] * .92, r[i] * 1.12, S) for i in range(len(c))]); lathe(m, 'guard', rows, False, l > 1)
        if l < 2:
            u = t[-1]; w = np.cross(Z, u) * s; k0 = c[-1]; prof = [(-.002, .0042), (.0020, .0082), (.0075, .0078), (.0115, .0036)] if l == 0 else [(-.002, .006), (.006, .0078), (.0115, .003)]; lathe(m, 'knob', np.array([ring(k0 + u * a, w, Z, b, b, S) for a, b in prof]), False, True)
    S = [8, 6, 4, 4][l]; g = [(-.052, .0112), (-.022, .0132), (.022, .0132), (.050, .0114)] if l == 0 else [(-.052, .0115), (.004, .0136), (.050, .0114)] if l == 1 else [(-.052, .012), (.050, .012)]
    lathe(m, 'grip', np.array([ring((0, y, 0), X, Z, r, r * .87, S) for y, r in g]), False, False)
    g = [(-.050, .0105), (-.0545, .0150), (-.0640, .0152), (-.0725, .0070)] if l == 0 else [(-.050, .011), (-.060, .0156), (-.072, .007)] if l == 1 else [(-.050, .013), (-.070, .012)]
    lathe(m, 'pommel', np.array([ring((0, y, 0), X, Z, r, r * .92, S) for y, r in g[::-1]]), True, False); return m
# ---------------------------------------------------------------- texture: base colour, height -> normal, roughness and metal
B = np.zeros((N, N, 3)); B[:] = (.35, .27, .14); H = np.zeros((N, N)); RG = np.full((N, N), .5); MT = np.ones((N, N)); rng = np.random.default_rng(424)
def blur(a, k):
    for ax in (0, 1):
        a = np.apply_along_axis(lambda x: np.convolve(np.pad(x, k, 'reflect'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'), ax, a)
    return a
def area(p): x, y, w, h = R_[p]; v, u = np.mgrid[0:h, 0:w]; return (slice(y, y + h), slice(x, x + w)), np.clip((u - .5) / (w - 2), 0, 1), np.clip((v - .5) / (h - 2), 0, 1)
fine = blur(rng.normal(size=(N, N)), 1); fine /= fine.std(); soft = blur(rng.normal(size=(N, N)), 9); soft /= soft.std(); long_ = np.apply_along_axis(lambda x: np.convolve(np.pad(x, 30, 'reflect'), np.ones(61) / 61, 'valid'), 1, rng.normal(size=(N, N))); long_ /= long_.std()
for k in (0, 1):
    s, u, v = area(f'blade{k}'); a = np.abs(u - .5) * 2; y = BLADE[0][0] + (1 - v) * (TIP - BLADE[0][0]); w = np.interp(y, BLADE[0], BLADE[1]) / .0155; e = np.clip(w - a, 0, 1); base = np.array([.60, .59, .56]); side = np.where(u > .5, 1.0, .80) if k == 0 else np.where(u > .5, .82, 1.0)
    L = side * (1 + .025 * soft[s] + .012 * long_[s]) + .32 * np.exp(-(a / .045) ** 2) - .16 * np.exp(-((a - .11) / .06) ** 2) + .42 * ss(.13, .02, e) - .15 * np.exp(-((e - .19) / .04) ** 2); L *= 1 - .45 * ss(.085, .062, y); L += .10 * ss(.25, .36, y)
    B[s] = base * L[..., None]; B[s] *= 1 + .02 * np.stack([soft[s], 0 * soft[s], -soft[s]], -1); H[s] = .8 * ss(0, .13, e); RG[s] = .36 + .02 * soft[s] + .12 * ss(.09, .06, y); MT[s] = 1
gold = np.array([.80, .53, .17])
s, u, v = area('guard'); L = .92 + .06 * soft[s] + .04 * fine[s] + .16 * np.cos(2 * math.pi * u) ** 2 - .42 * ss(.80, .98, v) - .22 * np.exp(-((v - .56) / .025) ** 2) + .15 * np.exp(-((v - .53) / .02) ** 2); B[s] = gold * L[..., None]; H[s] = -1.0 * np.exp(-((v - .56) / .025) ** 2); RG[s] = .34 + .05 * soft[s]
s, u, v = area('knob'); L = .72 + .40 * np.exp(-((v - .45) / .22) ** 2) + .05 * soft[s] - .3 * ss(.8, 1, v); B[s] = gold * L[..., None]; RG[s] = .32
s, u, v = area('pommel'); L = .82 + .30 * np.exp(-((v - .42) / .16) ** 2) + .06 * soft[s] - .45 * ss(.22, 0, v) - .22 * np.exp(-((v - .68) / .03) ** 2) + .05 * np.cos(12 * math.pi * u); B[s] = gold * L[..., None]; H[s] = -1.2 * np.exp(-((v - .68) / .03) ** 2) + .4 * np.cos(12 * math.pi * u) * np.exp(-((v - .42) / .2) ** 2); RG[s] = .33 + .05 * soft[s]
s, u, v = area('grip'); ph = (v * 11 + u) % 1; b = np.abs(np.sin(math.pi * ph)) ** .5; wire = np.exp(-((ph - .5) / .5) ** 2) * 0; L = .42 + .75 * b + .10 * fine[s] + .08 * soft[s]; L *= 1 - .45 * ss(.12, 0, v) - .45 * ss(.88, 1, v); B[s] = np.array([.215, .125, .070]) * L[..., None]; H[s] = 2.6 * b + .12 * fine[s]; RG[s] = .72 - .12 * b; MT[s] = 0
def dilate(a, keep):                                       # gutters: colours run on around every island
    a = a.copy(); k = keep.copy()
    for _ in range(6):
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            q, r = np.roll(a, d, ax), np.roll(k, d, ax); m = ~k & r; a[m] = q[m]; k |= m
    return a
keep = np.zeros((N, N), bool)
for p in R_: keep[area(p)[0]] = True
B, H, RG, MT = (dilate(a, keep) for a in (B, H, RG, MT)); gy, gx = np.gradient(H); nm = np.stack([-gx, gy, np.full_like(H, 1.0)], -1); nm /= np.linalg.norm(nm, axis=2)[..., None]
srgb = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.clip(c, .0031308, 1) ** (1 / 2.4) - .055)
png = lambda a: (lambda f: (Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).save(f, 'PNG', optimize=True), f.getvalue())[1])(io.BytesIO())
imgs = [('base', png(np.clip(B, 0, 1) ** (1 / 1.0) if False else srgb(np.clip(B, 0, 1) ** 1.25))), ('mr', png(np.stack([np.ones_like(RG), RG, MT], -1))), ('normal', png(nm * .5 + .5))]
bn = b''; bv, ac, meshes = [], [], []
def view(d, target=None):
    global bn
    bn += b'\0' * (-len(bn) % 4); bv.append({'buffer': 0, 'byteOffset': len(bn), 'byteLength': len(d), **({'target': target} if target else {})}); bn += d; return len(bv) - 1
images = [{'bufferView': view(d), 'mimeType': 'image/png', 'name': f'm424_dagger_opus_{n}'} for n, d in imgs]; TR = ['m424_a', 'm424_b', 'm424_c']
for l in range(4):
    m = build(l); v, n, t = (np.array(x, 'f4') for x in (m.v, m.n, m.t)); key = np.round(np.c_[v * 1e5, n * 200, t * 4096]).astype(int); _, i0, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v, n, t = v[i0], n[i0], t[i0]; f = inv.reshape(-1)[np.array(m.f)].astype('u2')
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); vol = (v[f[:, 0]] * fn).sum() / 6; print(f'LOD{l}', len(f), 'triangles,', len(v), 'vertices; against their normals:', int(((n[f].sum(1) * fn).sum(1) <= 0).sum()), 'volume cm3', round(vol * 1e6, 1), 'y', v[:, 1].min().round(4), v[:, 1].max().round(4), 'x', np.abs(v[:, 0]).max().round(4))
    A = []
    for a, ty in ((v, 'VEC3'), (n, 'VEC3'), (t, 'VEC2')): ac.append({'bufferView': view(a.tobytes(), 34962), 'componentType': 5126, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if not A else {})}); A.append(len(ac) - 1)
    ac.append({'bufferView': view(f.tobytes(), 34963), 'componentType': 5123, 'count': f.size, 'type': 'SCALAR'})
    meshes.append({'name': 'Dagger' + (f'_LOD{l}' if l else ''), 'primitives': [{'attributes': {'POSITION': A[0], 'NORMAL': A[1], 'TEXCOORD_0': A[2]}, 'indices': len(ac) - 1, 'material': 0, 'extensions': {'KHR_materials_variants': {'mappings': [{'material': i, 'variants': [i]} for i in range(3)]}}}], **({} if l else {'extras': {'openyamm_lods': [1, 2, 3]}})})
bn += b'\0' * (-len(bn) % 4)
g = {'asset': {'version': '2.0', 'generator': 'mm8_m424_opus/scripts/dagger.py'}, 'buffers': [{'byteLength': len(bn)}], 'bufferViews': bv, 'accessors': ac, 'images': images, 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}], 'textures': [{'source': i, 'sampler': 0} for i in range(3)],
     'materials': [{'name': f'Dagger_{x}', 'doubleSided': False, 'normalTexture': {'index': 2}, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1}}, 'extras': {'openyamm_specular': 1, 'openyamm_specular_mask': True}} for x in 'ABC'],
     'meshes': meshes, 'nodes': [{'name': 'Dagger', 'mesh': 0}], 'scenes': [{'nodes': [0]}], 'scene': 0, 'extensionsUsed': ['KHR_materials_variants'], 'extensions': {'KHR_materials_variants': {'variants': [{'name': x} for x in TR]}}}
j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); o = P / 'export/mm8_m424_dagger_opus.glb'; o.parent.mkdir(exist_ok=True); o.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bn)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bn), 0x004E4942) + bn); print(o, o.stat().st_size)
Image.fromarray(np.uint8(np.clip(srgb(np.clip(B, 0, 1) ** 1.25), 0, 1) * 255)).save(P / 'work/dagger_base.png')
