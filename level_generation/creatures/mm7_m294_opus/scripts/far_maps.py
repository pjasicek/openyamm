"""far_maps.py <lods.glb> <out.glb>: UVs and maps of their own for LOD2 and LOD3 (run with lod_repair_claude/venv/bin/python).
Unwrap and last step are the shared ones (lod_repair_claude: unwrap_lods.py, apply_bake.py); the reading is done here: every texel of a far triangle takes base colour, roughness, dye mask and
shaded normal from the nearest point of LOD0 of the SAME part (lods.py wrote the part into the far UVs) that faces the same way. Hair and face that lie under other hair are left out (open.npz).
Boots, hands and jewel are read from a little outside (OUT), so gold bands, nails and the stone land in their texture. Everything is sampled SS x SS per texel. The glow of the eyes is one of the maps."""
import subprocess, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; R = P.parent / 'lod_repair_claude/scripts'; sys.path[:0] = [str(R), str(P.parents[2] / 'tools')]
sys.path.append(str(P / 'scripts'))
from geo import Tree
from transfer_textures import closest_on_triangles, frame, image, material_maps, normalize, rasterize, sample, read_glb, source_faces, floats
NODE = 'Necromancer'; SIZE = {2: 1024, 3: 1024}; SEEN = dict(Head=.10); SS = int(__import__('os').environ.get('FAR_SS', 3)); CODE = ['Tunic', 'Leggings', 'Boot', 'Heel', 'Capelet', 'Cape', 'Hand', 'Head', 'Hair', 'Locks', 'Strap', 'Jewel', 'Band']; OUT = dict(Jewel=.001); src, out = map(Path, sys.argv[1:3]); W = src.parent / 'far'; W.mkdir(exist_ok=True)
import unwrap_lods, xatlas
class Atlas(xatlas.Atlas):
    def generate(self, pack_options): c = xatlas.ChartOptions(); c.max_cost = 12.; c.normal_deviation_weight = .6; c.max_iterations = 4; super().generate(chart_options=c, pack_options=pack_options); print('UNWRAPPED into', self.chart_count, 'charts')
unwrap_lods.xatlas = type('x', (), dict(Atlas=Atlas, PackOptions=xatlas.PackOptions)); keep_, sys.argv = sys.argv, ['unwrap', str(src), NODE, str(W), ','.join(f'{k}:{v}' for k, v in SIZE.items())]; unwrap_lods.main(); sys.argv = keep_
g = np.load(P / 'work/final.npz'); K = 1.; V, F = g['v'], g['f']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); PT = [str(x) for x in g['parts']]
def fam(n): return 'Lining' if 'lining' in n else n.split('.')[0]
fams = np.array([fam(x) for x in PT])[g['part'][F[:, 0]]]; o = np.load(src.parent / 'open.npz'); tree = cKDTree(V[F].mean(1) @ C.T); hide = np.array([n in SEEN and s < SEEN[n] for n, s in zip(fams, o['open'])]) | (fams == 'Lining')
for n in SEEN: print(n, 'left out as unseen', int((hide & (fams == n)).sum()), 'of', int((fams == n).sum()))
ALSO = lambda c, level: {'Head': ('Head', 'Eye'), 'Hand': ('Hand', 'Nails')}.get(c, (c,))
def inner(X, N):
    """the dark inner side of the hair (GLB axes: y up, z forward)"""
    v = np.stack([X[:, 0], np.maximum(X[:, 1] - 1.62, 0) * 4, X[:, 2] - .03], 1); v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; return (N * v).sum(1) < -.1
rays = {}; d, b = read_glb(src); node = next(n for n in d['nodes'] if n.get('name') == NODE and 'mesh' in n); L0 = d['meshes'][node['mesh']]
def whole_face(X, f, code, size, big=1.45):
    """UVs of the head material again: the front of the face is one flat chart, seen from the front and a little larger than the rest, so no seam runs through eye, nose or mouth"""
    T = X[f]; n = normalize(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); c = T.mean(1); k = (code == CODE.index('Head')) & (n[:, 2] > .22) & (np.abs(c[:, 0]) < .060) & (c[:, 1] > 1.465) & (c[:, 1] < 1.640) & (c[:, 2] > .035); _, w = np.unique(np.round(X, 5), axis=0, return_inverse=True); w = w.ravel()[f]; lab = np.flatnonzero(k)
    group = {i: i for i in w[k].ravel()}
    def root(i):
        while group[i] != i: group[i] = group[group[i]]; i = group[i]
        return i
    for t in w[k]: group[root(t[1])] = root(t[0]); group[root(t[2])] = root(t[0])
    r = np.array([root(t[0]) for t in w[k]]); k[lab[r != np.bincount(r).argmax()]] = False; rest = np.flatnonzero(~k); u, inv = np.unique(w[rest], return_inverse=True); at = np.zeros((len(u), 3), 'f4'); at[inv.ravel()] = X[f[rest]].reshape(-1, 3)
    one = Atlas(); one.add_mesh(at, inv.reshape(-1, 3).astype('u4')); po = xatlas.PackOptions(); po.resolution = size; po.padding = 4; one.generate(pack_options=po); _, ix, q = one[0]; q = q * [one.width, one.height] / one.texels_per_unit; ix = ix.reshape(-1, 3); fv, fi = np.unique(w[k], return_inverse=True); pl = np.zeros((len(fv), 2)); pl[fi.ravel()] = X[f[k]].reshape(-1, 3)[:, :2] * [big, -big]; pl -= pl.min(0); q = np.vstack([q, pl + [q[:, 0].max() + 1, 0]]); idx = np.zeros((len(f), 3), 'u4'); idx[rest] = ix; idx[k] = fi.reshape(-1, 3) + len(q) - len(fv)
    two = xatlas.Atlas(); two.add_uv_mesh(q.astype('f4'), idx); po = xatlas.PackOptions(); po.resolution = size; po.padding = 4; po.bilinear = True; po.rotate_charts = False; po.bruteForce = True; two.generate(pack_options=po); _, j, o = two[0]; assert len(j) == len(f) and two.atlas_count == 1, (len(j), two.atlas_count); print('FACE', int(k.sum()), 'triangles in one chart, all charts', two.chart_count, 'atlas', two.width, two.height); return o[j.reshape(-1, 3)]
for level, base in SIZE.items():
    file = W / f'lod{level}.npz'; U = dict(np.load(file)); mesh = d['meshes'][L0['extras']['openyamm_lods'][level - 1]]; q = mesh['primitives'][1]; f = source_faces(d, b, q); U['p1_size'] = np.array(512); U['p1_uv'] = whole_face(floats(d, b, q['attributes']['POSITION']), f, np.clip((floats(d, b, q['attributes']['TEXCOORD_0'])[f][:, :, 0].mean(1) * 32).astype(int), 0, len(CODE) - 1), int(U['p1_size'])); np.savez(file, **U)
    mesh = d['meshes'][L0['extras']['openyamm_lods'][level - 1]]
    for k, (p, q) in enumerate(zip(L0['primitives'], mesh['primitives'])):
        assert p['material'] == q['material']; mat = d['materials'][p['material']]; idx = material_maps(mat); maps = {n: image(d, b, i, 'RGBA' if n == 'mask' else 'RGB') for n, i in idx.items()}; nm = maps.pop('normal'); ns = mat['normalTexture'].get('scale', 1.)
        a = p['attributes']; p0, n0, u0 = (floats(d, b, a[x]) for x in ('POSITION', 'NORMAL', 'TEXCOORD_0')); n0 = normalize(n0); f0 = source_faces(d, b, p); dist, i0 = tree.query(p0[f0].mean(1)); assert dist.max() < 2e-4, dist.max(); name0 = fams[i0]; keep = ~hide[i0]; fn = normalize(np.cross(p0[f0[:, 1]] - p0[f0[:, 0]], p0[f0[:, 2]] - p0[f0[:, 0]]))
        X, N = floats(d, b, q['attributes']['POSITION']), normalize(floats(d, b, q['attributes']['NORMAL'])); f = source_faces(d, b, q); code = np.clip((floats(d, b, q['attributes']['TEXCOORD_0'])[f][:, :, 0].mean(1) * 32).astype(int), 0, len(CODE) - 1); uv = U[f'p{k}_uv']; size = int(U[f'p{k}_size']); S = size * SS; t, tx, ty, w = rasterize(uv, S); A = {n: np.zeros((S, S, 4 if n == 'mask' else 3), 'f4') for n in idx}; full = np.zeros((S, S), bool)
        W4 = np.array([(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)]); lum = np.median(np.stack([sample(maps['basecolor'], np.einsum('fkc,k->fc', u0[f0], w4)).mean(-1) for w4 in W4], 1), 1); dark = np.isin(name0, ('Hair', 'Locks')) & (lum < 105); print('dark inner sides of the hair left out', int(dark.sum()), 'of', int(np.isin(name0, ('Hair', 'Locks')).sum()))
        for c in np.unique(code):
            ok = np.nonzero(keep & np.isin(name0, ALSO(CODE[c], level)) & ~dark)[0]; near = cKDTree(p0[f0[ok]].mean(1)); at = np.nonzero(code[t] == c)[0]; off = []
            for s in range(0, len(at), 20000):
                r = at[s:s + 20000]; tt, x, y, wb = t[r], tx[r], ty[r], w[r]; T = X[f[tt]]; pt = (wb[:, :, None] * T).sum(1); nl = normalize((wb[:, :, None] * N[f[tt]]).sum(1)); ask = pt + nl * OUT.get(CODE[c], 0.); _, j = near.query(ask, k=min(24, len(ok))); j = ok[j.reshape(len(pt), -1)]
                D, B = closest_on_triangles(ask, p0[f0[j, 0]], p0[f0[j, 1]], p0[f0[j, 2]]); D = D + np.where((fn[j] * nl[:, None]).sum(-1) < .1, .05, 0) + np.where(name0[j] == 'Nails', .006, 0); h = D.argmin(1); z = np.arange(len(pt)); j, wo, D = j[z, h], B[z, h], D[z, h]
                if CODE[c] in ('Head', 'Hair', 'Locks', 'Cape', 'Capelet', 'Tunic'):    # what one sees: the face straight from the front, the rest along its own normal, first surface met; the nearest point is only the way out
                    RT = rays.setdefault((level, k, c), Tree(p0, f0[ok])); front = (CODE[c] == 'Head') & (nl[:, 2] > .1) & (np.abs(pt[:, 0]) < .064) & (pt[:, 1] > 1.470) & (pt[:, 1] < 1.640) & (pt[:, 2] > .035)
                    dr = np.where(front[:, None], [0., 0, -1], -nl); far = np.where(front, .04, .014)[:, None]; o_ = pt - dr * far; tr, hi, _ = RT.ray(o_, dr, .08); good = np.isfinite(tr) & (tr < far[:, 0] + np.where(front, .03, .02)); e = np.nonzero(good)[0]; e = e[(fn[ok[hi[e]]] * -dr[e]).sum(1) > .05]; q3 = o_[e] + dr[e] * tr[e][:, None]; jj = ok[hi[e]]; _, bb = closest_on_triangles(q3, *(p0[f0[jj, x_]][:, None] for x_ in range(3))); j[e], wo[e] = jj, bb[:, 0]
                off.append(D); v = f0[j]; uv_ = (wo[:, :, None] * u0[v]).sum(1)
                for n, m in maps.items(): A[n][y, x] = sample(m, uv_, nearest=n == 'mask')
                if CODE[c] == 'Head':                      # the skull under the hair shows through gaps between the locks
                    e = (pt[:, 1] > 1.50) & (pt[:, 2] < .045 + .35 * np.maximum(pt[:, 1] - 1.64, 0)) & (np.abs(pt[:, 0]) < .2) & (pt[:, 2] < .01); A['basecolor'][y[e], x[e]] = [112, 106, 118]
                if CODE[c] == 'Hand':                      # the hull spans the dark gaps between the fingers
                    a_ = A['basecolor'][y, x]; l_ = a_.mean(1, keepdims=True); sk = np.median(a_[l_[:, 0] > 90], axis=0); g_ = np.clip((.96 * sk.mean() - l_) / (.42 * sk.mean()), 0, 1) * .85; A['basecolor'][y, x] = a_ + (sk * .92 - a_) * g_
                if CODE[c] in ('Hair', 'Locks'):          # the mean of the visible hair of LOD0; the gaps between the locks, enlarged by a far triangle, are only half as dark
                    a_ = A['basecolor'][y, x]; l_ = a_.mean(1, keepdims=True); HL = globals().setdefault('HL', {}); HL.setdefault(level, 178.); m_ = HL[level]; to = np.where(l_ < m_, m_ - (m_ - l_) * .50, l_); a_ = np.clip(a_ * to / np.maximum(l_, 1), 0, 255); e = inner(pt, nl) if CODE[c] == 'Hair' else np.zeros(len(pt), bool); a_[e] *= .84; A['basecolor'][y, x] = a_
                full[y, x] = 1; sh = normalize((wo[:, :, None] * n0[v]).sum(1)); t0, b0 = frame(p0[v[:, 1]] - p0[v[:, 0]], p0[v[:, 2]] - p0[v[:, 0]], u0[v[:, 1]] - u0[v[:, 0]], u0[v[:, 2]] - u0[v[:, 0]], sh); xy = sample(nm, uv_)[:, :2] / 127.5 - 1; want = normalize(t0 * xy[:, :1] * ns - b0 * xy[:, 1:] * ns + sh * np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0))[:, None])
                lu = uv[tt]; t1, b1 = frame(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], lu[:, 1] - lu[:, 0], lu[:, 2] - lu[:, 0], nl); e = np.linalg.solve(np.stack([t1, -b1, nl], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; e[:, 2] = np.maximum(e[:, 2], .25); fl = {'Head': (.75, 1.), 'Hair': (.25, .5), 'Locks': (.25, .5)}.get(CODE[c], (0., 0.))[level - 2]; A['normal'][y, x] = normalize(normalize(e) * (1 - fl) + np.array([0, 0, fl])) * 127.5 + 127.5
            if len(at): e = np.concatenate(off) * 1000; print(f'LOD{level} {CODE[c]:9s} triangles {(code == c).sum():4d}, read from {np.median(e):.1f} mm away (95 %: {np.percentile(e, 95):.1f}, wrong side {100 * (e > 50).mean():.1f} %)')
        iy, ix = distance_transform_edt(~full, return_distances=False, return_indices=True)
        half = 2 if (level, k) == (3, 1) else 1    # the cook gives LOD3 256 texels and sharpens every map it halves, which turned the thin brows into black dashes: the head comes at 256 already
        for n, m in A.items():
            m = m[iy, ix]; m = m.reshape(size // half, SS * half, size // half, SS * half, -1).mean((1, 3)); m = normalize(m / 127.5 - 1) * 127.5 + 127.5 if n == 'normal' else m; Image.fromarray(np.clip(np.round(m), 0, 255).astype('u1')).save(W / f'lod{level}_p{k}_{n}.png')
        print(f'LOD{level} primitive {k}: {size} px, {100 * full.mean():.0f} % used')
subprocess.run([sys.executable, str(R / 'apply_bake.py'), str(src), NODE, str(W), str(out), ','.join(map(str, SIZE))], check=True)
