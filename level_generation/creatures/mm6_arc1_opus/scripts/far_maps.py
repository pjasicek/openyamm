"""far_maps.py <lods.glb> <out.glb>: UVs and maps of their own for LOD2 and LOD3 (run with lod_repair_claude/venv/bin/python).
The unwrap and the last step are the shared ones (lod_repair_claude: unwrap_lods.py, apply_bake.py); the reading is done here: every texel of a far triangle takes base colour, roughness, dye mask and
shaded normal from the nearest point of LOD0 that belongs to the SAME part (lods.py wrote the family into the far UVs), faces the same way and can be seen: no linings, no hair or face that lies
under other hair (open.npz). So neither the inside of a lock nor the shaded forehead under the fringe can land on the face again."""
import os, subprocess, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; R = P.parent / 'lod_repair_claude/scripts'; sys.path[:0] = [str(R), str(P.parents[2] / 'tools')]
from transfer_textures import closest_on_triangles, frame, image, material_maps, normalize, rasterize, sample, read_glb, source_faces, floats
SIZE = {2: 1024, 3: 512}; SEEN = dict(Hair=.25, Face=.30); SS = 2; CODE = ['Face', 'Hair', 'Eye', 'Skin', 'Bodice', 'Trim', 'Cap', 'Sleeve', 'Frill', 'Trousers', 'Boot', 'Sole', 'Strap', 'Buckle', 'Quiver', 'Bracer', 'Choker', 'String', 'Shaft', 'Nock', 'Vane']; src, out = map(Path, sys.argv[1:3]); W = src.parent / 'far'; W.mkdir(exist_ok=True)
py = lambda s, *x: subprocess.run([sys.executable, str(R / s), *map(str, x)], check=True)
import unwrap_lods, xatlas
class Atlas(xatlas.Atlas):                                 # larger charts than the default: every chart border may show as a fine line on the face
    def generate(self, pack_options): c = xatlas.ChartOptions(); c.max_cost = 12.; c.normal_deviation_weight = .6; c.max_iterations = 4; super().generate(chart_options=c, pack_options=pack_options); print('UNWRAPPED into', self.chart_count, 'charts')
unwrap_lods.xatlas = type('x', (), dict(Atlas=Atlas, PackOptions=xatlas.PackOptions)); sys.argv, keep_ = ['unwrap', str(src), 'Archer', str(W), ','.join(f'{k}:{v}' for k, v in SIZE.items())], sys.argv; unwrap_lods.main(); sys.argv = keep_
g = np.load(P / 'work/rig_split.npz'); V, F = g['v'], g['f']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); fams = g['fam'].astype(str); o = np.load(src.parent / 'open.npz'); tree = cKDTree(V[F].mean(1) @ C.T); inner = g['inner'].astype(bool)
hide = inner | np.array([n in SEEN and s < SEEN[n] for n, s in zip(fams, o['open'])])
for s_ in 'LR':                                            # the narrow dark hem between outside and inside of the frill: a coarse hem would hit it here and there and get dashes
    k_ = [str(x) for x in g['parts']].index('Frill.' + s_); first = np.nonzero(g['part'] == k_)[0][0]; hide |= (g['part'][F[:, 0]] == k_) & np.isin((F - first) // 20, (2, 3)).all(1)
for n in SEEN: print(n, 'left out as unseen', int((hide & (fams == n)).sum()), 'of', int((fams == n).sum()))
d, b = read_glb(src); node = next(n for n in d['nodes'] if n.get('name') == 'Archer' and 'mesh' in n); L0 = d['meshes'][node['mesh']]
for level, base in SIZE.items():
    U = np.load(W / f'lod{level}.npz'); mesh = d['meshes'][L0['extras']['openyamm_lods'][level - 1]]
    for k, (p, q) in enumerate(zip(L0['primitives'], mesh['primitives'])):
        assert p['material'] == q['material']; mat = d['materials'][p['material']]; idx = material_maps(mat); maps = {n: image(d, b, i, 'RGBA' if n == 'mask' else 'RGB') for n, i in idx.items()}; nm = maps.pop('normal'); ns = mat['normalTexture'].get('scale', 1.)
        a = p['attributes']; p0, n0, u0 = (floats(d, b, a[x]) for x in ('POSITION', 'NORMAL', 'TEXCOORD_0')); n0 = normalize(n0); f0 = source_faces(d, b, p); dist, i0 = tree.query(p0[f0].mean(1)); assert dist.max() < 2e-4, dist.max(); name0 = fams[i0]; keep = ~hide[i0]; fn = normalize(np.cross(p0[f0[:, 1]] - p0[f0[:, 0]], p0[f0[:, 2]] - p0[f0[:, 0]]))
        X, N = floats(d, b, q['attributes']['POSITION']), normalize(floats(d, b, q['attributes']['NORMAL'])); f = source_faces(d, b, q); code = np.clip((floats(d, b, q['attributes']['TEXCOORD_0'])[f][:, :, 0].mean(1) * 32).astype(int), 0, len(CODE) - 1); uv = U[f'p{k}_uv']; size = int(U[f'p{k}_size']); S = size * SS; t, tx, ty, w = rasterize(uv, S); A = {n: np.zeros((S, S, 4 if n == 'mask' else 3), 'f4') for n in idx}; full = np.zeros((S, S), bool)
        for c in np.unique(code):
            ok = np.nonzero(keep & (name0 == CODE[c]))[0]; near = cKDTree(p0[f0[ok]].mean(1)); at = np.nonzero(code[t] == c)[0]; off = []
            for s in range(0, len(at), 20000):
                r = at[s:s + 20000]; tt, x, y, wb = t[r], tx[r], ty[r], w[r]; T = X[f[tt]]; pt = (wb[:, :, None] * T).sum(1); nl = normalize((wb[:, :, None] * N[f[tt]]).sum(1)); _, j = near.query(pt, k=min(16, len(ok))); j = ok[j.reshape(len(pt), -1)]
                D, B = closest_on_triangles(pt, p0[f0[j, 0]], p0[f0[j, 1]], p0[f0[j, 2]]); D = D + np.where((fn[j] * nl[:, None]).sum(-1) < -.1, .05, 0); h = D.argmin(1); z = np.arange(len(pt)); j, wo, D = j[z, h], B[z, h], D[z, h]
                if CODE[c] == 'Face':                      # the front of the face is read straight from the front, frontmost surface first: never the inside of the mouth or the back of a lid
                    e = np.nonzero((nl[:, 2] > .3) & (np.abs(pt[:, 0]) < .062) & (pt[:, 2] > .08))[0]; fr = ok[(fn[ok][:, 2] > .05) & (p0[f0[ok]].mean(1)[:, 2] > .06)]; q2 = np.array([1, 1, .02])
                    if len(e): _, m = cKDTree(p0[f0[fr]].mean(1) * q2).query(pt[e] * q2, k=20); m = fr[m]; D2, B2 = closest_on_triangles(pt[e] * q2, *(p0[f0[m, x_]] * q2 for x_ in range(3))); zz = (B2 * p0[f0[m]][:, :, :, 2]).sum(-1); h = (D2 + .02 * (zz.max(1, keepdims=True) - zz)).argmin(1); y_ = np.arange(len(e)); good = D2[y_, h] < .002; j[e[good]], wo[e[good]] = m[y_, h][good], B2[y_, h][good]
                off.append(D); v = f0[j]; uv_ = (wo[:, :, None] * u0[v]).sum(1)
                for n, m in maps.items(): A[n][y, x] = sample(m, uv_, nearest=n == 'mask')
                full[y, x] = 1; sh = normalize((wo[:, :, None] * n0[v]).sum(1)); t0, b0 = frame(p0[v[:, 1]] - p0[v[:, 0]], p0[v[:, 2]] - p0[v[:, 0]], u0[v[:, 1]] - u0[v[:, 0]], u0[v[:, 2]] - u0[v[:, 0]], sh); xy = sample(nm, uv_)[:, :2] / 127.5 - 1; want = normalize(t0 * xy[:, :1] * ns - b0 * xy[:, 1:] * ns + sh * np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0))[:, None])
                lu = uv[tt]; t1, b1 = frame(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], lu[:, 1] - lu[:, 0], lu[:, 2] - lu[:, 0], nl); e = np.linalg.solve(np.stack([t1, -b1, nl], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; e[:, 2] = np.maximum(e[:, 2], .25); fl = {'Face': 1., 'Hair': .5}.get(CODE[c], 0.) * (1 if level == 3 else .7); A['normal'][y, x] = normalize(normalize(e) * (1 - fl) + np.array([0, 0, fl])) * 127.5 + 127.5      # LOD3's face: slivers round the eyes drew lines
            if len(at): e = np.concatenate(off) * 1000; print(f'LOD{level} {CODE[c]:9s} triangles {(code == c).sum():4d}, read from {np.median(e):.1f} mm away (95 %: {np.percentile(e, 95):.1f}, wrong side {100 * (e > 50).mean():.1f} %)')
        iy, ix = distance_transform_edt(~full, return_distances=False, return_indices=True)
        for n, m in A.items():
            m = m[iy, ix]; m = m[SS // 2::SS, SS // 2::SS] if n == 'mask' else m.reshape(size, SS, size, SS, -1).mean((1, 3)); m = normalize(m / 127.5 - 1) * 127.5 + 127.5 if n == 'normal' else m; Image.fromarray(np.clip(np.round(m), 0, 255).astype('u1')).save(W / f'lod{level}_p{k}_{n}.png')
        print(f'LOD{level} primitive {k}: {size} px, {100 * full.mean():.0f} % used')
py('apply_bake.py', src, 'Archer', W, out, ','.join(map(str, SIZE)))
