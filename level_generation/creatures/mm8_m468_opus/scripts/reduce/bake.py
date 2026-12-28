"""bake.py <level> <u<level>.npz> <out dir> : textures of one far level from LOD0, texel by texel from the nearest point of the SAME pieces that faces the same way; the closed mouth and eyes of LOD2 and LOD3 by a ray from the front (teeth, dark mouth, eyes as LOD0 shows them). Normal map in the engine's own frame
(lod_repair_claude/scripts/transfer_textures.py). Writes <out>/L<level>_<Body|Head>.npz (the primitive) and pictures."""
import sys, json, re; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt
A_ = sys.argv[1:4]; H = Path(__file__).resolve().parent; P = H.parents[1]; R = P.parents[2]; sys.path[:0] = [str(H), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
import types; _s = types.ModuleType('build_lods'); _s.source_faces = None; sys.modules['build_lods'] = _s      # only its picture tools are used here
import transfer_textures as T, src as S0
lv, src, out = A_; out = Path(out); out.mkdir(parents=True, exist_ok=True); cf = json.loads((H / 'levels.json').read_text())[lv]; g = dict(np.load(src)); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); g['v'] = g['v'].copy(); _e = np.unique(g['f'][np.char.startswith(g['lab'], 'Eye')]); g['v'][_e, 1] -= cf.get('eye_out', 0); V = g['v'] @ C.T      # the flatter lids of LOD1 would cover half the eye
STEM = dict(Body='m468', Head='m468_head'); lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
def source(name):
    """the LOD0 pieces a far piece reads from"""
    b, _, s = name.partition('.'); s = '.' + s if s else ''
    if b in ('Head', 'Ear', 'Mouth'): return ['Head', 'Ear.L', 'Ear.R', 'Torso'] + (['Mouth'] if b == 'Mouth' else [])
    if b == 'Torso': return ['Torso', 'Head', 'Arm.L', 'Arm.R']
    if b in ('Arm', 'Hand'): return ['Arm' + s, 'Hand' + s, 'Torso']
    if b in ('Vest', 'VestIn'): return ['Vest', 'VestIn']                  # the side is chosen by the way the face looks
    if b in ('Trousers', 'TrousersIn'): return ['Trousers', 'TrousersIn']
    if b in ('Leg', 'Foot'): return ['Leg' + s, 'Foot' + s]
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
p0 = S0.V[S0.FC] @ C.T; n0 = S0.NR @ C.T; uv0 = S0.UV * [1, -1] + [0, 1]; pn = S0.FN; onhead = S0.SHEET == 'Head'; fn0 = T.normalize(np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]))
KIND = dict(basecolor='RGB', orm='RGB', normal='RGB', region_mask='RGBA', emissive='RGB'); RAW = {(s, k): np.asarray(Image.open(P / f'work/maps/{STEM[s]}_{k}.png').convert(m), np.float32) for s in STEM for k, m in KIND.items() if (P / f'work/maps/{STEM[s]}_{k}.png').exists()}
HID = np.zeros(len(pn), bool)
if 'strip' in g and not cf.get('caps'):                         # the hidden inside of the lips gives the lips no colour
    c_ = p0.mean(1); k_ = np.flatnonzero((pn == 'Head') & (np.abs(c_[:, 0]) < .045) & (c_[:, 1] > 1.615) & (c_[:, 1] < 1.765) & (c_[:, 2] > .13)); bl = np.flatnonzero(np.isin(pn, ['Head', 'Mouth', 'GumUp', 'GumLow'])); see = np.zeros(len(k_), bool); from geo import Tree; TB = Tree(p0.reshape(-1, 3), np.arange(3 * len(p0)).reshape(-1, 3)[bl])
    for d_ in ((0, 0, 1), (.6, 0, .8), (-.6, 0, .8), (0, .5, .86), (0, -.5, .86)): d_ = np.array(d_, float); see |= (fn0[k_] @ d_ > .1) & np.isnan(TB.ray(c_[k_] + fn0[k_] * 2e-4, d_, .6)[0])
    HID[k_[~see]] = True; print('hidden lip faces left out', int(HID.sum()), 'of', len(k_))
for w in ('Body', 'Head'):
    N = cf['uv'][w]; SS = 4 if N < 1024 else 2; kinds = [k for k in KIND if (w, k) in RAW]; M = {}
    for (s_, k), a in RAW.items():
        if k in kinds: n_ = min(a.shape[0], cf['uv'][s_] * 2); M[s_, k] = shrink(a, n_, k)
    def take(k, f, u):
        """picture k at places u of the faces f, from the sheet each face lies on; nothing of that kind there: zero"""
        o = np.zeros((len(f), 4 if k == 'region_mask' else 3), np.float32)
        for s_, m_ in (('Body', ~onhead[f]), ('Head', onhead[f])):
            if m_.any() and (s_, k) in M: o[m_] = T.sample(M[s_, k], u[m_])
        return o
    fid = g['fid_' + w]; uv = g['uv_' + w] * [1, -1] + [0, 1]; F = g['f'][fid]; X = V[F]; NN = g['n'][fid] @ C.T; lab = g['lab'][fid]; tw = g['twin'][fid]; S = N * SS; tri, x, y, b = T.rasterize(uv, S); O = {k: np.zeros((S, S, 4 if k == 'region_mask' else 3), np.float32) for k in kinds}; full = np.zeros((S, S), bool); dark = np.zeros((S, S), bool)
    for (n, z) in sorted(set(zip(lab.tolist(), tw.tolist()))):
        fs = np.flatnonzero(np.isin(pn, source(n)) & ~(HID if n == 'Head' else False)); assert len(fs), (n, z); tree = cKDTree(p0[fs].mean(1)); sel = np.flatnonzero((lab[tri] == n) & (tw[tri] == z))
        for st in range(0, len(sel), 20000):
            s = sel[st:st + 20000]; t = tri[s]; bb = b[s][:, :, None]; pt = (bb * X[t]).sum(1); nn = T.normalize((bb * NN[t]).sum(1)); cand = fs[tree.query(pt, k=min(24, len(fs)))[1].reshape(len(s), -1)]; d, cb = T.closest_on_triangles(pt, p0[cand, 0], p0[cand, 1], p0[cand, 2]); face = (fn0[cand] * nn[:, None]).sum(-1); j = np.argmin(d + np.where(face < .1, .03, 0) + np.where(face < -.3, 1, 0) + .006 * (1 - face), 1); r = np.arange(len(s)); f = cand[r, j]; bw = cb[r, j]
            if cf.get('caps') and n == 'Head':
                y_, z_ = -pt[:, 2], pt[:, 1]; q_ = np.flatnonzero((y_ < -.125) & (z_ > 1.6) & (z_ < 1.83)); fc_ = T.normalize(np.cross(X[t[q_], 1] - X[t[q_], 0], X[t[q_], 2] - X[t[q_], 0])); fc_ = T.normalize(fc_ + np.array([0, 0, .6])); near = np.flatnonzero(np.isin(pn, ['Head', 'Eye.L', 'Eye.R', 'Mouth', 'TeethUp']) & (p0[:, :, 2].mean(1) > .08)); h_, b_ = through(pt[q_] + fc_ * .025, -fc_, p0, fn0, near); ok_ = h_ >= 0; f[q_[ok_]] = h_[ok_]; bw[q_[ok_]] = b_[ok_]
            u = (bw[:, :, None] * uv0[f]).sum(1)
            for k in kinds:
                if k == 'normal': continue
                if k == 'basecolor' and cf.get('caps'): dark[y[s], x[s]] = pn[f] == 'Mouth'
                q_ = take(k, f, u); z_ = np.char.startswith(pn[f], 'Teeth')
                if k == 'basecolor' and cf.get('caps') and z_.any(): q_[z_] = srgb(lin(q_[z_] / 255) * cf.get('teeth', 1)) * 255      # a few white pixels would turn the small dark mouth skin grey
                if k == 'basecolor' and cf.get('lift') and n == 'Torso':      # the blue shade painted under the vest: a coarser vest bares a hand's breadth of it
                    lu = lin(q_ / 255); g_l = lu.mean(1); md = np.median(g_l[g_l > np.median(g_l)]); lo_ = np.clip((.75 * md - g_l) / (.35 * md), 0, 1)[:, None] * cf['lift']; q_ = srgb(lu * (1 - lo_) + np.median(lu[g_l > np.median(g_l)], 0) * lo_ * .85) * 255
                O[k][y[s], x[s]] = q_
            sh = T.normalize((bw[:, :, None] * n0[f]).sum(1)); t0, b0 = T.frame(p0[f, 1] - p0[f, 0], p0[f, 2] - p0[f, 0], uv0[f, 1] - uv0[f, 0], uv0[f, 2] - uv0[f, 0], sh); xy = take('normal', f, u)[:, :2] / 127.5 - 1; zz = np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0)); want = T.normalize(t0 * xy[:, :1] - b0 * xy[:, 1:] + sh * zz[:, None])
            t1, b1 = T.frame(X[t, 1] - X[t, 0], X[t, 2] - X[t, 0], uv[t, 1] - uv[t, 0], uv[t, 2] - uv[t, 0], nn); co = np.linalg.solve(np.stack([t1, -b1, nn], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; co[:, 2] = np.maximum(co[:, 2], .15); O['normal'][y[s], x[s]] = T.normalize(co) * 127.5 + 127.5; full[y[s], x[s]] = 1
    if dark.any() and cf.get('mouth'):                          # the dark mouth a little wider, or the small pictures lose it
        e_, (a_, b_) = distance_transform_edt(~dark, return_indices=True); m_ = (e_ <= cf['mouth'] * SS) & full; O['basecolor'][m_] = O['basecolor'][a_[m_], b_[m_]]
    if w == 'Head' and 'strip' in g:                            # mouth.py: flat fields for teeth and lining, colour of LOD0 without its fine shade
        h_ = int(float(g['strip']) * S); xs = (np.arange(S) + .5) / S; ar = np.linalg.norm(np.cross(p0[:, 1] - p0[:, 0], p0[:, 2] - p0[:, 0]), axis=1); wn = (.95 - xs) / .30; mc = cf.get('mouth_col', {})
        def mean(names, k): f = np.flatnonzero(np.isin(pn, names)); q = np.mean([take(k, f, (np.array(b)[None, :, None] * uv0[f]).sum(1)) for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6))], 0); q = lin(q / 255) if k == 'basecolor' else q; q = (q * ar[f, None]).sum(0) / ar[f].sum(); return srgb(q) * 255 if k == 'basecolor' else q
        for k in kinds:
            if k == 'normal': row = np.tile([127.5, 127.5, 255.], (S, 1))
            elif k == 'emissive': row = np.zeros((S, 3))
            else:
                up, lo_, mo, to = (mean(n_, k) for n_ in (['TeethUp'], ['TeethLow'], ['Mouth'], ['Tongue']))
                if k == 'basecolor': print('fields', [np.round(q).tolist() for q in (up, lo_, mo, to)]); up, lo_, mo, to = (np.array(mc.get(n_, q), float) for n_, q in (('up', up), ('low', lo_), ('mouth', mo), ('tongue', to)))
                c_ = np.clip(wn, 0, 1)[:, None]; row = np.where(xs[:, None] < .28, up, np.where(xs[:, None] < .56, lo_, mo * c_ + to * (1 - c_)))
            O[k][:h_] = row[None]
        full[:h_] = True
    _, (iy, ix_) = distance_transform_edt(~full, return_indices=True); size = []
    for k, a in O.items():
        a = shrink(a[iy, ix_], N, k); a = T.normalize(a / 127.5 - 1) * 127.5 + 127.5 if k == 'normal' else a; im = Image.fromarray(np.clip(np.round(a), 0, 255).astype('u1'))
        if k != 'basecolor' and N >= 512: im = Image.merge(im.mode, [c.resize((N // 2, N // 2), Image.BOX) for c in im.split()]) if k in ('orm', 'region_mask', 'emissive') else im
        f = out / f'L{lv}_{STEM[w]}_{k}.png'; im.save(f, optimize=True); size.append((k, im.size[0], f.stat().st_size // 1024))
    W = g['w'][F.ravel()]; top = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, top, 1); top[ww == 0] = 0; ww /= ww.sum(1, keepdims=True); key, first, inv = np.unique(np.c_[F.ravel(), NN.reshape(-1, 3).round(4), uv.reshape(-1, 2).round(6)], axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1, 3)
    np.savez(out / f'L{lv}_{w}.npz', p=X.reshape(-1, 3)[first], n=T.normalize(NN.reshape(-1, 3)[first]), uv=uv.reshape(-1, 2)[first], j=top[first], w=ww[first], f=f); print('BAKE', lv, w, len(F), 'tris', len(first), 'verts, covered', round(float(full.mean()), 3), size)
