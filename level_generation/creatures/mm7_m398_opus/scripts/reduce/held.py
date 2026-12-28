"""held.py shape|uv|make: LOD1 to LOD3 of sword and arrows: collapse per piece (qem2, fit), own charts, small textures of their own. `uv` runs in Blender. -> work/reduce/held/, work/reduce/<name>.glb"""
import sys, json; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; P = H.parents[1]; O = P / 'work/reduce/held'; O.mkdir(parents=True, exist_ok=True); sys.path[:0] = [str(H), str(H.parent), str(P.parent / 'claude_shared')]; import sets
mode = sys.argv[-1]; CF = json.loads((H / 'held.json').read_text()); THINGS = dict(sword=('Sword', '', 'Sword', 0), arrows=('Arrows', 'High.', 'Arrows', 0), arrows_flank=('Arrows', 'Flank.', 'ArrowsFlank', 1))
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
if mode == 'shape':
    import qem2, fit as FT; from scipy.spatial import cKDTree
    for t, (which, pre, node, sh) in THINGS.items():
        q = np.load(P / f'work/frozen/geo_{which}.npz'); lab = sets.labels(q, which); k = np.char.startswith(lab, pre); F, lab = q['f'][k], lab[k]; names = sorted(set(lab)); V = q['v']
        for lv in '123':
            c = CF[t][lv]; XX, FF, LL = [], [], []; o = 0
            for n in names:
                T0 = V[F[lab == n]]; u, i = np.unique((T0.reshape(-1, 3) * 2e5).round().astype(int), axis=0, return_index=True); inv = np.unique((T0.reshape(-1, 3) * 2e5).round().astype(int), axis=0, return_inverse=True)[1]; X = T0.reshape(-1, 3)[i]; f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
                want = next(v for p, v in c.items() if n.endswith(p)); M = qem2.Mesh(X, f, np.zeros(len(f), int), np.ones((len(X), 1)), np.zeros(len(X), bool), X[None], np.ones(1), np.array([2]), comp_least=4, border=20.); M.run(want); x, g, _, _, _ = M.result()
                if len(g) < len(f): a, b, d0, d1 = FT.fit(x, g, T0, n=4000, rounds=8, stiff=.02, cap=.012); _, j = cKDTree(a).query(x); x = b[j]; r_ = T0.reshape(-1, 3); ax = int(np.ptp(r_, 0).argmax()); x[:, ax] = r_[:, ax].min() + (x[:, ax] - x[:, ax].min()) * np.ptp(r_[:, ax]) / np.ptp(x[:, ax]); print(f'{t} LOD{lv} {n} {len(f)} -> {len(g)} (wanted {want}) mean distance {d1 * 1000:.1f} mm, size {np.ptp(T0.reshape(-1, 3), 0).round(3)} -> {np.ptp(x, 0).round(3)}')
                if (t, lv, n) == ('sword', '3', 'Blade'):      # rhombus with the shoulder below the point: a collapse tapers from the middle and loses the red tip
                    r_ = T0.reshape(-1, 3); z0, z1 = r_[:, 2].min(), r_[:, 2].max(); x = np.array([[.030, 0, z0], [0, .005, z0], [-.030, 0, z0], [0, -.005, z0], [.017, 0, .575], [0, .004, .575], [-.017, 0, .575], [0, -.004, .575], [0, 0, z1]]); g = np.array([y for i in range(4) for j in [(i + 1) % 4] for y in ([i, j, j + 4], [i, j + 4, i + 4], [i + 4, j + 4, 8])])
                XX.append(x); FF.append(g + o); LL += [n] * len(g); o += len(x)
            x, f = np.concatenate(XX), np.concatenate(FF); fn = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); un = unit(fn); at = {}; nn = np.zeros((len(f), 3, 3)); [at.setdefault(a, []).append(i) for i, y in enumerate(f) for a in y]
            for i, y in enumerate(f):
                for j in range(3): z = np.array(at[y[j]]); s = fn[z[un[z] @ un[i] > .5]].sum(0); nn[i, j] = s / np.linalg.norm(s)
            np.savez(O / f'{t}{lv}.npz', v=x, f=f, lab=np.array(LL), n=nn); print(t, lv, len(f), 'triangles')
elif mode == 'uv':
    import bpy, uv_atlas
    for t in THINGS:
        for lv in '123':
            g = dict(np.load(O / f'{t}{lv}.npz')); bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new(t); me.from_pydata(g['v'].tolist(), [], g['f'].tolist()); ob = bpy.data.objects.new(t, me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.vertex_groups.new(name='Root').add(list(range(len(g['v']))), 1., 'REPLACE'); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.arange(len(g['f']), dtype='i4'))
            uv_atlas.unwrap(ob, size=CF[t]['size'][int(lv) - 1], margin_px=1, cut_closed=True, charts='xatlas', packer='xatlas', seam_rounds=0); me = ob.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[np.array([list(p.loop_indices) for p in me.polygons])]; fid = np.array([x.value for x in me.attributes['fid'].data]); co = np.array([x.co[:] for x in me.vertices])[np.array([p.vertices[:] for p in me.polygons])]
            od = np.linalg.norm(g['v'][g['f'][fid]][:, :, None] - co[:, None], axis=3).argmin(2); r = np.empty_like(uv); r[fid] = np.take_along_axis(uv, od[..., None], 1); np.savez(O / f'{t}{lv}_uv.npz', uv=r); print('UV', t, lv, r.min().round(3), r.max().round(3))
else:
    import types; s_ = types.ModuleType('build_lods'); s_.source_faces = None; sys.modules['build_lods'] = s_; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
    import transfer_textures as T, copy, io; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt; from glblib import Glb; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
    def shrink(a, n, kind):
        k = a.shape[0] // n
        if k < 2: return a
        a = a / 255; a = lin(a) if kind == 'basecolor' else a; a = a.reshape(n, k, n, k, -1).mean((1, 3)); return (srgb(a) if kind == 'basecolor' else a) * 255
    for t, (which, pre, node, sh) in THINGS.items():
        q = np.load(P / f'work/frozen/geo_{which}.npz'); pn = sets.labels(q, which); p0 = (q['v'][q['f']] - [sh, 0, 0]) @ C.T; n0 = q['n'].reshape(-1, 3, 3) @ C.T; uv0 = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; fn0 = T.normalize(np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0])); name = f'mm7_m398_{t}_opus'; G = Glb(P / f'work/reduce/before/{name}.glb'); d = G.d; assert len(d['meshes']) == 1; ids = []
        for lv in '123':
            g = np.load(O / f'{t}{lv}.npz'); uv = np.load(O / f'{t}{lv}_uv.npz')['uv'] * [1, -1] + [0, 1]; N = CF[t]['size'][int(lv) - 1]; SS = 4; S = N * SS; X = (g['v'][g['f']] - [sh, 0, 0]) @ C.T; NN = g['n'] @ C.T; lab = g['lab']; tri, x, y, b = T.rasterize(uv, S); A = {}; full = np.zeros((S, S), bool)
            M = {k: np.asarray(Image.open(P / f'work/maps/m398_{which.lower()}_{k}.png').convert('RGB'), np.float32) for k in ('basecolor', 'orm', 'normal')}; M = {k: shrink(a, min(a.shape[0], N * 2), k) for k, a in M.items()}; Q = {k: np.zeros((S, S, 3), np.float32) for k in M}
            for n in sorted(set(lab)):
                fs = np.flatnonzero(pn == n); s = np.flatnonzero(lab[tri] == n); k_ = tri[s]; bb = b[s][:, :, None]; pt = (bb * X[k_]).sum(1); nn = T.normalize((bb * NN[k_]).sum(1)); cand = np.repeat(fs[None], len(s), 0); D, cb = T.closest_on_triangles(pt, p0[cand, 0], p0[cand, 1], p0[cand, 2]); face = (fn0[cand] * nn[:, None]).sum(-1); j = np.argmin(D + np.where(face < 0, .02, 0) + .003 * (1 - face), 1); r = np.arange(len(s)); f = cand[r, j]; bw = cb[r, j]; u = (bw[:, :, None] * uv0[f]).sum(1)
                for k in ('basecolor', 'orm'): Q[k][y[s], x[s]] = T.sample(M[k], u)
                sn = T.normalize((bw[:, :, None] * n0[f]).sum(1)); t0, b0 = T.frame(p0[f, 1] - p0[f, 0], p0[f, 2] - p0[f, 0], uv0[f, 1] - uv0[f, 0], uv0[f, 2] - uv0[f, 0], sn); xy = T.sample(M['normal'], u)[:, :2] / 127.5 - 1; want = T.normalize(t0 * xy[:, :1] - b0 * xy[:, 1:] + sn * np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0))[:, None])
                t1, b1 = T.frame(X[k_, 1] - X[k_, 0], X[k_, 2] - X[k_, 0], uv[k_, 1] - uv[k_, 0], uv[k_, 2] - uv[k_, 0], nn); co = np.linalg.solve(np.stack([t1, -b1, nn], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; co[:, 2] = np.maximum(co[:, 2], .15); Q['normal'][y[s], x[s]] = T.normalize(co) * 127.5 + 127.5; full[y[s], x[s]] = 1
            _, (iy, ix) = distance_transform_edt(~full, return_indices=True); mt = copy.deepcopy(d['materials'][0]); mt['name'] = f'{node}_LOD{lv}'
            for k, a in Q.items():
                a = shrink(a[iy, ix], N, k); a = T.normalize(a / 127.5 - 1) * 127.5 + 127.5 if k == 'normal' else a; im = Image.fromarray(np.clip(np.round(a), 0, 255).astype('u1')); im.save(O / f'{t}{lv}_{k}.png', optimize=True); B = (O / f'{t}{lv}_{k}.png').read_bytes(); G.B.extend(bytes(-len(G.B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(G.B), byteLength=len(B))); G.B.extend(B); d['images'].append(dict(name=f'm398_{t}_lod{lv}_{k}', mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); A[k] = len(d['textures']) - 1
            mt['pbrMetallicRoughness']['baseColorTexture']['index'] = A['basecolor']; mt['pbrMetallicRoughness']['metallicRoughnessTexture']['index'] = A['orm']; mt['normalTexture']['index'] = A['normal']; d['materials'].append(mt); key, first, inv = np.unique(np.c_[g['f'].ravel(), NN.reshape(-1, 3).round(4), uv.reshape(-1, 2).round(6)], axis=0, return_index=True, return_inverse=True)
            d['meshes'].append(dict(name=f'{node}_LOD{lv}', primitives=[dict(attributes=dict(POSITION=G.add(X.reshape(-1, 3)[first], 'VEC3', mm=True), NORMAL=G.add(NN.reshape(-1, 3)[first], 'VEC3'), TEXCOORD_0=G.add(uv.reshape(-1, 2)[first], 'VEC2')), indices=G.add(inv.reshape(-1), 'SCALAR', 5123), material=len(d['materials']) - 1)])); ids.append(len(d['meshes']) - 1)
        d['meshes'][0]['extras'] = dict(openyamm_lods=ids); G.write(P / f'work/reduce/{name}.glb'); print(name, [d['accessors'][m['primitives'][0]['indices']]['count'] // 3 for m in d['meshes']], (P / f'work/reduce/{name}.glb').stat().st_size // 1024, 'KiB')
