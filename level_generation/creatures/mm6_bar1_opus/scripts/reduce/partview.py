"""partview.py <level> <out.png> <spec,spec,...> <glb=folder with LOD<n>.npz> ...: close view of a level as the game draws it (front faces), textured on top, parts coloured below, largest parts named. spec = clip:frame:azimuth:elevation:right:up:size (metres from the pelvis height 0). MESHONLY=1: parts only (unbaked far levels)"""
import io, os, sys, colorsys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(H.parent)); from glblib import Glb
lv, out, specs, *files = sys.argv[1:]; px = 420; gz = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in gz['parts']]); G = [np.load(P / f'work/frozen/geo_{w}.npz') for w in ('Body', 'Head')]; lab = np.concatenate([PN[q['part']] for q in G]).astype(str); nB = len(G[0]['part']); names = sorted(set(lab)); col = {n: tuple(int(255 * c) for c in colorsys.hsv_to_rgb(i * .381966 % 1, .55 + .4 * (i % 2), 1 - .25 * (i % 3))) for i, n in enumerate(names)}
def image(g, m):
    t = g.d['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']; t = g.d['textures'][t]; s = t.get('source', next((e['source'] for e in t.get('extensions', {}).values()), None)); v = g.d['bufferViews'][g.d['images'][s]['bufferView']]; o = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(bytes(g.B[o:o + v['byteLength']]))).convert('RGB'))
def load(f):
    f, _, fo = f.partition('='); g = Glb(f); m = next(x for x in g.d['meshes'] if x['name'] == 'Barbarian' + ('' if lv == '0' else f'_LOD{lv}')); L = lab; tex = []; X, F, J, W, U, K, S, o = [], [], [], [], [], [], [], 0
    if lv != '0': z = np.load(Path(fo) / f'LOD{lv}.npz'); T = z[z.files[0]]
    for i, p in enumerate(m['primitives']):
        a = p['attributes']; x = g.acc(a['POSITION']); f_ = g.acc(p['indices']).reshape(-1, 3).astype(int); X.append(x); F.append(f_ + o); J.append(g.acc(a['JOINTS_0']).astype(int)); W.append(g.acc(a['WEIGHTS_0']).astype(float)); U.append(g.acc(a['TEXCOORD_0'])); K += [i] * len(f_); src = np.arange(len(f_)) if lv == '0' else T[T[:, 0] == i][:, 4]; assert len(src) == len(f_), (len(src), len(f_)); S.append(src + nB * i); o += len(x); tex.append(None if os.environ.get('MESHONLY') else image(g, p['material']))
    X, F, J, W, U, S = map(np.concatenate, (X, F, J, W, U, S)); return g, np.c_[X, np.ones(len(X))], F, J, W / W.sum(1, keepdims=True), U, np.array(K), S, tex
rows = []
for sp in specs.split(','):
    c, k, az, el, cx, cy, sz = sp.split(':'); cx, cy, sz, az, el = map(float, (cx, cy, sz, az, el)); s = sz / px; r = []
    for f in files:
        g, X, F, J, W, U, K, S, tex = load(f); M = g.pose(g.frame(c, int(k) / 30))[0]; q = np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], X); z_, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z_) * np.cos(e), np.sin(e), np.cos(z_) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); q = q @ np.stack([u, np.cross(u, D), D]).T; z = np.full((px, px), 1e9); im = np.full((px, px, 3), (215, 235, 255), 'u1'); pm = im.copy(); lb = np.full((px, px), -1)
        T = q[F]; A = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); x0, y0 = cx - sz / 2, cy - sz / 2
        for t in np.nonzero(A > 1e-12)[0]:
            v = T[t]; a = np.maximum(np.floor((v[:, :2].min(0) - [x0, y0]) / s).astype(int), 0); b = np.minimum(np.ceil((v[:, :2].max(0) - [x0, y0]) / s).astype(int) + 1, px)
            if (b <= a).any(): continue
            x, y = np.meshgrid(x0 + (np.arange(a[0], b[0]) + .5) * s, y0 + (np.arange(a[1], b[1]) + .5) * s); w0 = ((v[1, 0] - x) * (v[2, 1] - y) - (v[1, 1] - y) * (v[2, 0] - x)) / A[t]; w1 = ((v[2, 0] - x) * (v[0, 1] - y) - (v[2, 1] - y) * (v[0, 0] - x)) / A[t]; w2 = 1 - w0 - w1; d = w0 * v[0, 2] + w1 * v[1, 2] + w2 * v[2, 2]; sl = (slice(a[1], b[1]), slice(a[0], b[0])); m = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9) & (d < z[sl]); z[sl][m] = d[m]; n = np.cross(v[1] - v[0], v[2] - v[0]); sh = .55 + .45 * abs(n[2]) / (np.linalg.norm(n) + 1e-12)
            if tex[0] is not None: uv = w0[..., None] * U[F[t, 0]] + w1[..., None] * U[F[t, 1]] + w2[..., None] * U[F[t, 2]]; tx = tex[K[t]]; h_, w_ = tx.shape[:2]; im[sl][m] = tx[np.clip((uv[m][:, 1] * h_).astype(int), 0, h_ - 1), np.clip((uv[m][:, 0] * w_).astype(int), 0, w_ - 1)]
            pm[sl][m] = np.array(col[lab[S[t]]]) * sh; lb[sl][m] = names.index(lab[S[t]])
        o = Image.fromarray(np.vstack([im[::-1], pm[::-1]] if tex[0] is not None else [pm[::-1]])); dr = ImageDraw.Draw(o); dr.text((3, 3), f'{Path(f.split("=")[0]).parent.name} LOD{lv} {sp}', fill=(160, 0, 0))
        for i, n in sorted(((i, (lb == i).sum()) for i in range(len(names))), key=lambda t: -t[1])[:14]:
            if n > 60: yy, xx = np.nonzero(lb == i); j = len(yy) // 2; dr.text((int(xx[j]) - 12, int(o.height - 1 - yy[j]) - 5), names[i], fill=(0, 0, 0))
        r.append(o)
    w = Image.new('RGB', (sum(i.width + 4 for i in r), r[0].height + 4)); [w.paste(i, (j * (px + 4), 0)) for j, i in enumerate(r)]; rows.append(w)
o = Image.new('RGB', (rows[0].width, sum(i.height for i in rows))); y = 0
for i in rows: o.paste(i, (0, y)); y += i.height
o.save(out); print(out, o.size)
