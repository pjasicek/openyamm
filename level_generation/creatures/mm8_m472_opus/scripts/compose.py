"""Paint, step 4: compose.py -> work/maps/ (m472_*.png body 2K, m472_head_*.png 1K, ramps.json, eye_glow.png). Settings in tune.json. Always starts from work/repaint/paint_<set>.npz and patterns.py, never from an earlier result."""
import json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import patterns, raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad; from region_variants import luminance, srgb_to_linear
OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); T = json.loads((P / 'scripts/tune.json').read_text()); rig = np.load(P / 'work/frozen/rig.npz'); names = [str(x) for x in rig['parts']]; jn = [str(x) for x in rig['names']]; L = np.array([.2126, .7152, .0722]); ss = patterns.ss; N = 2048; G = ndimage.gaussian_filter
def wide3(c, m, k, pos, sig):
    """mean colour round each texel of m over the texels k, in space and not in the picture: chart borders stay invisible"""
    lo = pos[m].min(0) - .03; h = .005; sh = np.ceil((pos[m].max(0) + .03 - lo) / h).astype(int); i = tuple(((pos[k] - lo) / h).astype(int).T); blur = lambda w: G(np.bincount(np.ravel_multi_index(i, sh), w, minlength=sh.prod()).reshape(sh), sig / h); d = np.maximum(blur(np.ones(k.sum())), 1e-6); u = ((pos[m] - lo) / h - .5).T
    return np.stack([ndimage.map_coordinates(blur(c[k][:, j]) / d, u, order=1, mode='nearest') for j in range(3)], -1)
REG = {}; BELLY = P / 'work/belly/paint.npz'
for which, stem, S in (('Body', 'm472', 2048), ('Head', 'm472_head', 1024)):
    if os.environ.get('ONLY', which) != which: continue
    q = np.load(P / f'work/geo_{which}.npz'); R = raster.load(which, N); z = np.load(P / 'work/frozen/paint_Body.npz' if which == 'Body' and BELLY.exists() else P / f'work/repaint/paint_{which}.npz'); mn = [str(x) for x in np.load(P / f'work/{which}_mat.npz')['names']]; col, h = z['col'].astype('f4').copy(), z['h'].copy(); own = R['part'] >= 0; sign = np.zeros((N, N), 'f4'); done = np.zeros((N, N), bool); col0 = col.copy(); by = np.zeros((N, N), 'f4')
    if which == 'Body' and BELLY.exists(): b_ = np.load(BELLY); by = b_['w'].astype('f4'); k_ = by > 0; col[k_] += by[k_][:, None] * (b_['col'][k_] - col[k_]); h[k_] += by[k_] * (b_['h'][k_] - h[k_])      # the belly painted again (belly_paint.py); the metal's tone is still set by the first paint, so nothing outside changes
    if which == 'Body': pt = patterns.body(R, q, q['v'], names, T, z['mat'], mn); done = pt['done']; col[done] = pt['col'][done]; h[done] = pt['h'][done] * .25; sign = pt['sign']; col[done] = np.clip(col[done], 0, 1)
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); col, h, sign, done = col[near], h[near], sign[near], done[near]; col0 = col0[near]; part, pos, nor = R['part'][near], R['pos'][near], R['nor'][near]; mat, lin = z['mat'][near], z['lin'][near]; pn = np.array(names)[part]; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255
    slit = np.zeros((N, N), 'f4')
    if which == 'Head':                                    # the slits in the hair at ear height: paint and relief of the lock beside them, laid over in space
        for q_ in T['slits']:
            o_ = (pn == 'Hair') & own & (pos[..., 0] * q_['side'] > .03) & (nor[..., 0] * q_['side'] > .15); Y = pos[..., 1:]; e = np.linalg.norm((Y - q_['at']) / q_['size'], axis=-1); w = np.where(o_, 1 - ss(.60, 1.0, e), 0).astype('f4'); m = w > 0; src = o_ & (e > .7); d_, i_ = cKDTree(Y[src]).query(Y[m] + q_['from']); print('slit', q_['side'], int(m.sum()), 'texels, lock found within mm', round(float(np.percentile(d_, 99)) * 1000, 2))
            col[m] += w[m][:, None] * (col[src][i_] - col[m]); h[m] += w[m] * (h[src][i_] - h[m]); ao[m] += w[m] * (ao[src][i_] - ao[m]); slit = np.maximum(slit, w)
    orm = np.zeros((N, N, 3), 'f4'); relief = np.zeros((N, N), 'f4'); mask = np.zeros((N, N, 4), 'f4')
    for i, n in enumerate(mn):
        m = mat == i; k = m & own & ~lin; k = k if k.any() else m & own
        if not k.any() or n in ('eye', 'iris'): continue
        t = {**T['mats']['default'], **T['mats'].get(n, {})}
        if not done[k].all():
            for s in (sorted(set(pn[k])) if n in ('skin',) else [None]):      # each hand and the face to one tone
                mm, kk = (m, k) if s is None else (m & (pn == s), k & (pn == s))
                if t.get('even'): b = wide3(col, mm, kk, pos, t.get('wide', .018)); md = np.median(col[kk], 0); col[mm] *= np.clip((md / np.maximum(b, .02)) ** t['even'], .6, 1.7)
                ref = kk & (pos[..., 1] < -.07) & (pos[..., 2] > 1.52) if s == 'Skin' else kk; c = col[mm]
                if 'target' in t: f_ = np.array(t['hand'] if str(s).startswith('Hand') else t['target']) / 255 / np.maximum(np.median((col0 if n == 'metal' else col)[ref], 0), .02); c = c * f_
                lum = c @ L; mid = np.median((col0[mm] * f_) @ L) if n == 'metal' else np.median(lum); c = c * (np.clip(mid + t['contrast'] * (lum - mid), .004, 1.2) * t['gain'] / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; col[mm] = lum[:, None] + t['sat'] * (c - lum[:, None])
        if n == 'hair':                                    # no white cap: soft shoulder at the top, violet-grey instead of black in the depth, strands sharpened
            H = T['hair']; lum = col[m] @ L; low = lambda r: (G(np.where(m, col @ L, 0), r) / np.maximum(G(m.astype('f4'), r), 1e-3))[m]; l3 = low(3); fine = (lum - l3) * H['sharp'] + (l3 - low(14)) * H['locks']; v = np.clip(lum + fine, 0, 1.4); v = np.where(v > H['knee'], H['knee'] + (1 - H['knee']) * (1 - np.exp(-(v - H['knee']) / (1 - H['knee']))) * .75, v); dp = np.array(H['deep']) / 255; f = (1 - ss(.06, .52, v))[:, None]; c = col[m] * (v / np.maximum(lum, .02))[:, None]; col[m] = c * (1 - f) + np.maximum(c, dp * (.55 + .9 * v[:, None])) * f
        if n == 'skin' and which == 'Head':                # white stubble round mouth and chin: the paint's pale field and its hairs brought out again
            B = T['stubble']; X = pos[m]; x, y, zz = np.abs(X[:, 0]), X[:, 1], X[:, 2]; ez = rig['pos'][jn.index('Socket_Eye_Left')][2]; w = (1 - ss(.030, .046, x)) * ss(ez - .128, ez - .112, zz) * (1 - ss(ez - .060, ez - .050, zz)) * ss(-.05, -.075, y); lum = col[m] @ L; red = np.clip((col[m][:, 0] - col[m][:, 2] * .86) * 8, 0, 1); fine = (lum - (G(np.where(m, col @ L, 0), 4) / np.maximum(G(m.astype('f4'), 4), 1e-3))[m]); r2 = np.random.default_rng(8).normal(size=(N, N)); r2 = (G(r2, (1.6, .7)) + G(r2[::-1], (.7, 1.6)))[m]; r2 = r2 / r2.std(); lip = (np.abs(zz - (ez - .0795)) < .0052) & (x < .024); w = w * np.where(lip, .15, 1); hairs = ss(1.1, 2.0, r2) * w; v = lum * (1 + B['lift'] * w) + B['fine'] * fine * w; c = col[m] * (v / np.maximum(lum, .02))[:, None]; g_ = v[:, None] * np.array([1., .99, 1.05]); c = c * (1 - .5 * w[:, None]) + g_ * .5 * w[:, None]; col[m] = c * (1 - B['hairs'] * hairs[:, None]) + np.array([.80, .80, .84]) * B['hairs'] * hairs[:, None]
        if n == 'skin' and which == 'Head': kn, sl = T['stubble']['knee']; lum = col[m] @ L; col[m] *= (np.where(lum > kn, kn + (lum - kn) * sl, lum) / np.maximum(lum, .02))[:, None]      # no chalk on chin and nose
        a_ = 1 - t['ao'] * (1 - ao[m]); col[m] *= a_[:, None]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m] * ~done[m], .15, 1), np.zeros(m.sum())]; relief[m] = t['relief']
    if which == 'Body':
        rm = mat == mn.index('rim'); dd = ndimage.distance_transform_edt(own & rm); inn = own & rm & (dd > 3); ii = tuple(ndimage.distance_transform_edt(~inn, return_distances=False, return_indices=True)); col[rm] = col[ii][rm]      # rolls: no dark line along the chart borders
        dark = np.array(T['lining']) / 255
        for s in 'LR':                                     # the arm goes over into the dark of the sleeve
            w, e = rig['pos'][jn.index(f'B_{s}_Hand')], rig['pos'][jn.index(f'B_{s}_Forearm')]; m = pn == 'Hand.' + s; d = (pos[m] - w) @ (e - w) / np.linalg.norm(e - w); f = ss(*T['forearm'], d); col[m] = col[m] * (1 - f)[:, None] + dark * f[:, None]; orm[m, 0] *= 1 - f; relief[m] *= 1 - f; print('arm', s, 'behind the wrist to', round(float(d.max()), 3))
        mask[..., 0] = G(sign, .5); orm[..., 0] += .10 * sign * done; orm[..., 1] -= .18 * sign * done; m = own & (mask[..., 0] > .9); REG['sign'] = luminance(np.clip(col[m], 0, 1))
        lu = (col @ L)[..., None]; col = col * (1 - mask[..., :1]) + lu * mask[..., :1]      # grey under the mask: the ramps colour it, and no tier shines through another at the edges
    glow = np.zeros((N, N), 'f4')
    if which == 'Head':                                    # eyes: even light of the tier, a little darker to the lids; the ramps give the colour
        ec = np.array(T['eye']['a']) / 255
        for s in ('Eye.L', 'Eye.R'):
            m = pn == s; c = rig['pos'][jn.index('Socket_Eye_Left' if s.endswith('L') else 'Socket_Eye_Right')]; r = np.hypot((pos[m][:, 0] - c[0]) / .0135, (pos[m][:, 2] - c[2]) / .0075); g = 1.12 - .50 * ss(.35, 1.15, r); core = np.exp(-(r / .33) ** 2); col[m] = np.clip(ec * g[:, None] + .10 * core[:, None], 0, 1); glow[m] = np.clip(1.0 - .72 * ss(.25, 1.1, r), 0, 1); orm[m] = [T['mats']['eye']['spec'], T['mats']['eye']['rough'], 0]
        e = np.char.startswith(pn, 'Eye'); mask[..., 0] = e; col[e] = (col[e] @ L)[:, None]; REG['eye'] = luminance(col[e & own])
        no = (pn == 'Skin') & (mat == mn.index('sole')) if 'sole' in mn else np.zeros((N, N), bool); col[no] = np.minimum(col[no], np.array([.085, .040, .045]))
    nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1; nb[lin] = [0, 0, 1]; nb = nb * (1 - slit[..., None]) + slit[..., None] * np.array([0, 0, 1.], 'f4') if slit.any() else nb; bad = np.linalg.norm(nb, axis=2) < .5; nb[bad] = [0, 0, 1]; hh = G(h, .7); nb[..., :2] += np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * relief[..., None]; nb /= np.maximum(np.linalg.norm(nb, axis=2, keepdims=True), 1e-6)
    if which == 'Head': nb[np.char.startswith(pn, 'Eye')] = [0, 0, 1]
    print(which, 'empty normals', int((bad & own).sum())); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    def save(a, f, size=S): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX if S < N else Image.NEAREST)) for c in range(a.shape[2])], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); ch = [Image.fromarray(im[..., c]).resize((size, size), Image.LANCZOS if a.shape[2] == 3 else Image.BOX) for c in range(im.shape[2])]; Image.merge('RGBA' if a.shape[2] == 4 else 'RGB', ch).save(OUT / f)      # per channel: Pillow would multiply a mask by its empty alpha
    save(col, f'{stem}_basecolor.png'); save(nb * .5 + .5, f'{stem}_normal.png', 1024); save(orm, f'{stem}_orm.png', 1024 if S == 2048 else 512); save(mask, f'{stem}_region_mask.png', S if which == 'Body' else 512); np.savez_compressed(P / f'work/repaint/graded_{which}.npz', col=(np.clip(col, 0, 1) * 255).astype('u1'))
    if which == 'Head': save(np.repeat(glow[..., None], 3, 2), 'eye_glow.png', 512)
    for i, n in enumerate(mn):
        m = (mat == i) & own & ~lin & (sign < .1)
        if m.any(): c = col[m]; mx = c.max(1); lu = c @ L; print(f'{which} {n:7s} luma {lu.mean():.3f} sd {lu.std():.3f} 5-95 {np.percentile(lu, 5):.2f} {np.percentile(lu, 95):.2f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} median {(np.median(c, 0) * 255).round().astype(int).tolist()} weak {float((z["best"][m] < .35).mean()) if not done[m].all() else 0:.3f}')
if len(REG) == 2:                                          # ramps: the lit colour of the tier times the paint's own light and shade
    ramps = {v: {} for v in 'abc'}
    for r, lum in REG.items():
        lo, hi = np.percentile(lum, [.5, 99.5]); med = np.median(lum); x = np.linspace(lo, hi, 16)
        for v in ramps: mid = srgb_to_linear(np.array(T[r][v]) / 255.); o = mid * (x / med)[:, None]; over = np.clip(o.max(1) - 1, 0, None); o = np.clip(o + .25 * over[:, None], 0, 1); ramps[v][r] = dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(o, 6).tolist())
        print(r, 'range', round(float(lo), 4), round(float(hi), 4), 'median', round(float(med), 4))
    json.dump(dict(variants=['necromancer_' + v for v in 'abc'], materials=[dict(base=b, prefix=b, mask=f'{s}_region_mask.png', ramps={'necromancer_' + v: [ramps[v][r]] for v in 'abc'}) for b, s, r in (('Necromancer', 'm472', 'sign'), ('NecromancerHead', 'm472_head', 'eye'))]), open(OUT / 'ramps.json', 'w'))
