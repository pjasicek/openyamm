"""bake.py <level> <u<level>.npz> <out dir> : textures of one far level from LOD0, texel by texel from the nearest point of the SAME pieces that faces the same way (a back reads the lining). Normal map in the engine's own frame
(lod_repair_claude/scripts/transfer_textures.py). Writes <out>/L<level>_<Body|Head>.npz (the primitive) and pictures."""
import os, sys, json, re; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt
H = Path(__file__).resolve().parent; P = H.parents[1]; R = P.parents[2]; sys.path[:0] = [str(H.parent), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
import types; _s = types.ModuleType('build_lods'); _s.source_faces = None; sys.modules['build_lods'] = _s      # only its picture tools are used here
import transfer_textures as T, sets
lv, src, out = sys.argv[1:4]; out = Path(out); out.mkdir(parents=True, exist_ok=True); cf = json.loads((H / 'levels.json').read_text())[lv]; g = dict(np.load(src)); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = g['v'] @ C.T; rig = np.load(P / 'work/frozen/rig.npz'); parts = np.array([str(x) for x in rig['parts']])
STEM = dict(Body='m398', Head='m398_head'); BACK = {'Breeches': 'Lining.breeches', 'Cuirass.plate': 'Lining.cuirass', 'Boot': 'Lining.boot', 'Cuff.plate': 'Lining.cuff', 'Helm.bowl': 'Lining.helm'}; lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
def source(name, tw):
    """the LOD0 pieces a far piece reads from"""
    s = name[-2:] if name.endswith(('.L', '.R')) else ''; b = name[:-2] if s else name
    if tw and b in BACK: return [BACK[b] + (s if BACK[b] + s in parts else '')]
    if b == 'Bone.core': return ['Bone.ribs.L', 'Bone.ribs.R', 'Bone.breast', 'Bone.spine', 'Bone.blade.L', 'Bone.blade.R', 'Lining.cuirass']
    if b == 'Finger.Middle' and cf.get('slab'): return [f'Finger.{k}{s}' for k in ('Index', 'Middle', 'Ring', 'Pinky')]
    m = re.match(r'Finger\.Middle([12])$', b)
    if m and cf.get('slab'): return [f'Finger.{k}{m[1]}{s}' for k in ('Index', 'Middle', 'Ring', 'Pinky')]
    if b == 'Cuirass.plate' and 'Cuirass.lip' not in g['lab']: return ['Cuirass.plate', 'Cuirass.lip']
    return [name]
def through(o, d, p0, fn, fs):
    """first face of fs turned to the eye along rays o + s d; -1 where nothing is met"""
    best = np.full(len(o), 1e9); hit = np.full(len(o), -1); bar = np.zeros((len(o), 3))
    for f in fs:
        k = np.flatnonzero(d @ fn[f] < -1e-3)
        if not len(k): continue
        a, e1, e2 = p0[f, 0], p0[f, 1] - p0[f, 0], p0[f, 2] - p0[f, 0]; h = np.cross(d[k], e2); det = h @ e1; det = np.where(np.abs(det) < 1e-15, 1e-15, det); s = o[k] - a; u = (s * h).sum(1) / det; q = np.cross(s, e1); v = (d[k] * q).sum(1) / det; t = q @ e2 / det; g_ = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < best[k]); i = k[g_]; best[i] = t[g_]; hit[i] = f; bar[i] = np.c_[1 - u - v, u, v][g_]
    return hit, bar
def shrink(a, n, kind):
    k = a.shape[0] // n
    if k < 2: return a
    a = a / 255; a = lin(a) if kind == 'basecolor' else a; a = a.reshape(n, k, n, k, -1).mean((1, 3)); return (srgb(a) if kind == 'basecolor' else a) * 255
for w in ('Body', 'Head'):
    N = cf['uv'][w]; SS = 4 if N < 1024 else 2; q = np.load(P / f'work/frozen/geo_{w}.npz'); p0 = q['v'][q['f']] @ C.T; n0 = q['n'].reshape(-1, 3, 3) @ C.T; uv0 = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; pn = parts[q['part'][q['f'][:, 0]]] if len(q['part']) == len(q['v']) else parts[q['part']]; fn0 = T.normalize(np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]))
    kinds = dict(basecolor='RGB', orm='RGB', normal='RGB', **(dict(region_mask='RGBA') if w == 'Body' else {})); M = {k: np.asarray(Image.open(Path(os.environ.get('MAPS', P / 'work/maps')) / f'{STEM[w]}_{k}.png').convert(m), np.float32) for k, m in kinds.items()}; M = {k: shrink(a, min(a.shape[0], N * 2), k) for k, a in M.items()}
    fid = g['fid_' + w]; uv = g['uv_' + w] * [1, -1] + [0, 1]; F = g['f'][fid]; X = V[F]; NN = g['n'][fid] @ C.T; lab = g['lab'][fid]; tw = g['twin'][fid]; S = N * SS; tri, x, y, b = T.rasterize(uv, S); O = {k: np.zeros((S, S, a.shape[2]), np.float32) for k, a in M.items()}; full = np.zeros((S, S), bool)
    for (n, z) in sorted(set(zip(lab.tolist(), tw.tolist()))):
        fs = np.flatnonzero(np.isin(pn, source(n, z))); assert len(fs), (n, z); tree = cKDTree(p0[fs].mean(1)); sel = np.flatnonzero((lab[tri] == n) & (tw[tri] == z))
        for st in range(0, len(sel), 20000):
            s = sel[st:st + 20000]; t = tri[s]; bb = b[s][:, :, None]; pt = (bb * X[t]).sum(1); nn = T.normalize((bb * NN[t]).sum(1)); cand = fs[tree.query(pt, k=min(24, len(fs)))[1].reshape(len(s), -1)]; d, cb = T.closest_on_triangles(pt, p0[cand, 0], p0[cand, 1], p0[cand, 2]); face = (fn0[cand] * nn[:, None]).sum(-1); j = np.argmin(d + np.where(face < .1, .03, 0) + np.where(face < -.3, 1, 0) + .006 * (1 - face), 1); r = np.arange(len(s)); f = cand[r, j]; bw = cb[r, j]
            if n == 'Bone.core': fc_ = T.normalize(np.cross(X[t, 1] - X[t, 0], X[t, 2] - X[t, 0])); h_, b_ = through(pt + fc_ * .3, -fc_, p0, fn0, fs); ok_ = h_ >= 0; f = np.where(ok_, h_, f); bw = np.where(ok_[:, None], b_, bw)
            u = (bw[:, :, None] * uv0[f]).sum(1)
            for k in M:
                if k != 'normal': O[k][y[s], x[s]] = T.sample(M[k], u)
            sh = T.normalize((bw[:, :, None] * n0[f]).sum(1)); t0, b0 = T.frame(p0[f, 1] - p0[f, 0], p0[f, 2] - p0[f, 0], uv0[f, 1] - uv0[f, 0], uv0[f, 2] - uv0[f, 0], sh); xy = T.sample(M['normal'], u)[:, :2] / 127.5 - 1; zz = np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0)); want = T.normalize(t0 * xy[:, :1] - b0 * xy[:, 1:] + sh * zz[:, None])
            t1, b1 = T.frame(X[t, 1] - X[t, 0], X[t, 2] - X[t, 0], uv[t, 1] - uv[t, 0], uv[t, 2] - uv[t, 0], nn); co = np.linalg.solve(np.stack([t1, -b1, nn], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; co[:, 2] = np.maximum(co[:, 2], .15); O['normal'][y[s], x[s]] = T.normalize(co) * 127.5 + 127.5; full[y[s], x[s]] = 1
    _, (iy, ix_) = distance_transform_edt(~full, return_indices=True); size = []
    for k, a in O.items():
        a = shrink(a[iy, ix_], N, k); a = T.normalize(a / 127.5 - 1) * 127.5 + 127.5 if k == 'normal' else a; im = Image.fromarray(np.clip(np.round(a), 0, 255).astype('u1'))
        if k != 'basecolor' and N >= 512: im = Image.merge(im.mode, [c.resize((N // 2, N // 2), Image.BOX) for c in im.split()]) if k in ('orm', 'region_mask') else im
        f = out / f'L{lv}_{STEM[w]}_{k}.png'; im.save(f, optimize=True); size.append((k, im.size[0], f.stat().st_size // 1024))
    W = g['w'][F.ravel()]; top = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, top, 1); top[ww == 0] = 0; ww /= ww.sum(1, keepdims=True); key, first, inv = np.unique(np.c_[F.ravel(), NN.reshape(-1, 3).round(4), uv.reshape(-1, 2).round(6)], axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3)
    np.savez(out / f'L{lv}_{w}.npz', p=X.reshape(-1, 3)[first], n=T.normalize(NN.reshape(-1, 3)[first]), uv=uv.reshape(-1, 2)[first], j=top[first], w=ww[first], f=f); print('BAKE', lv, w, len(F), 'tris', len(first), 'verts, covered', round(float(full.mean()), 3), size)
