"""Step 3d: compose.py: runtime maps from the raw Meshy paint, the bakes and the part of every texel. Writes work/maps/ (m412_*.png body 2K,
m412_head_*.png 1K, ramps.json). Settings in TUNE. Never works on an earlier result."""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared'))
from gutter_fill import coverage, pad
from region_variants import luminance
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); g = np.load(P / 'work/rig.npz'); PARTS = [str(x) for x in g['parts']]; L = np.array([.2126, .7152, .0722])
TUNE = json.loads((P / 'scripts/tune.json').read_text()); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
base_name = lambda n: n.split('.')[0].split('_')[0] if n.startswith('Boot') else n.split('.')[0]
def raster(q, N):
    """part and 3D position per texel"""
    part = np.full((N, N), -1, int); pos = np.zeros((N, N, 3), 'f4')
    for t, f in zip(q['uv'] * [1, -1] + [0, 1], q['f']):
        p = t * N; lo = np.maximum(np.floor(p.min(0) - 1).astype(int), 0); hi = np.minimum(np.ceil(p.max(0) + 1).astype(int), N)
        if (hi <= lo).any(): continue
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9: continue
        u = ((x - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (y - p[0, 1])) / d; v = ((p[1, 0] - p[0, 0]) * (y - p[0, 1]) - (x - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; m = (u > -.02) & (v > -.02) & (u + v < 1.02); a, b, c = q['v'][f]
        sl = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); part[sl][m] = q['part'][f[0]]; pos[sl][m] = (a + u[..., None] * (b - a) + v[..., None] * (c - a))[m]
    return part, pos
def load(p, N, cov, mode='RGB'):
    a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
save = lambda a, n, cov, size=None: Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)).save(OUT / n)
RAW = {}
for which, stem, N in (('Body', 'm412', 2048), ('Head', 'm412_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); RC = P / f'work/raster_{which}.npz'; ky = float(q['v'].sum() + q['uv'].sum())
    if RC.exists() and np.load(RC)['ky'] == ky: part, pos = (np.load(RC)[k] for k in ('part', 'pos'))
    else: part, pos = raster(q, N); np.savez(RC, part=part, pos=pos, ky=ky)
    cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); near = ndimage.distance_transform_edt(part < 0, return_indices=True)[1]; part = part[tuple(near)]; pos = pos[tuple(near)]; job = P / f'meshy/{which.lower()}_v1'; T = TUNE[which]
    find = lambda k: next(x for x in sorted(job.rglob('*.png')) if k in x.name.lower()); col = load(find('base_color'), N, cov); rough = load(find('roughness'), N, cov, 'L'); ao = load(P / f'work/{which}_ao.png', N, cov, 'L'); ao = ndimage.gaussian_filter(ao, 1.5 if N == 2048 else 1)
    pn = np.array([base_name(n) for n in PARTS])[part]; orm = np.zeros((N, N, 3), 'f4'); mask = np.zeros((N, N, 4), 'f4'); strength = np.zeros((N, N), 'f4'); detail = np.zeros((N, N), 'f4')
    NEW = np.load(P / 'work/repaint/paint_body.npz') if which == 'Body' and TUNE.get('repaint', 1) else None      # second paint: pictures painted over renders of this mesh (merge_paint.py); Meshy's is not used on the body
    if NEW is not None: NEW = dict(zip(('col', 'h'), __import__('mend').boots(NEW['col'], NEW['h'], NEW['see'], q, PARTS)))      # nicks and slivers on the boots
    if NEW is not None: col = NEW['col'].copy(); rough = np.clip(.5 - .35 * NEW['h'], 0, 1)
    for n in ([] if NEW is not None else np.unique(pn)):   # Meshy spills colour across neighbouring parts: a stray texel takes its part's own colour, keeping the fine grain
        t = TUNE['parts'].get(n, {}).get('own')
        if not t: continue
        m = pn == n; c = col[m]; ref = np.array(t['rgb'] if 'rgb' in t else np.median(c, 0), 'f4'); lum = c @ L; ch = c / np.maximum(c.sum(1), .02)[:, None]; far = np.linalg.norm(ch - ref / ref.sum(), axis=1); w = ss(t['near'], t['near'] * 1.8, far); w = np.maximum(w, ss(t.get('dl', 9), t.get('dl', 9) * 1.5, np.abs(lum - ref @ L)))
        f = np.zeros((N, N), 'f4'); f[m] = w; f = np.maximum(f, ndimage.gaussian_filter(ndimage.maximum_filter(f, 5), 1.5)); w = f[m]; full = col @ L; k = (m & (f < .3)).astype('f4'); hp = full - ndimage.gaussian_filter(full, 3); amp = np.clip(1 + hp[m] * .8 / max(ref @ L, .05), .75, 1.25); col[m] = c * (1 - w)[:, None] + (ref * amp[:, None]) * w[:, None]; print('own', n, 'replaced', round(float((w > .5).mean()), 3), 'ref', ref.round(3))
    m = pn == 'Trousers'      # Meshy left the sash's outline, grey patches and a pencil line on the thighs: broad shading kept, one even weave over it
    if m.any() and NEW is None:
        lum = col @ L; k = m.astype('f4'); med = np.median(lum[m]); clip = np.where(m, np.clip(lum, med * .8, med * 1.2), 0); wide = ndimage.gaussian_filter(clip, 45) / np.maximum(ndimage.gaussian_filter(k, 45), 1e-3)
        r_ = np.random.default_rng(412).standard_normal((N, N)); r_ = ndimage.gaussian_filter(r_, 1.2) - ndimage.gaussian_filter(r_, 3); r_ /= r_.std(); fold = ndimage.gaussian_filter(r_ * 0 + np.random.default_rng(7).standard_normal((N, N)), 14); fold /= fold.std()
        ref = np.median(col[m], 0); amp = 1.4826 * np.median(np.abs((lum - ndimage.gaussian_filter(lum, 3))[m])) / med; print('trousers weave', round(float(amp), 3)); col[m] = ref * ((1 + .8 * (wide[m] / med - 1)) * (1 + min(amp, .035) * r_[m] + .015 * fold[m]))[:, None]; rough[m] = np.median(rough[m]) + .04 * r_[m]
    for n in np.unique(pn):
        t = {**TUNE['default'], **TUNE['parts'].get(n, {}), **(TUNE['second'].get('default', {}) | TUNE['second'].get(n, {}) if NEW is not None else {})}; m = pn == n; c = col[m]; lum = c @ L; mid = np.median(lum); s = np.clip(mid + t['contrast'] * (lum - mid), 0, 1); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']); c = c * (t['luma'] / max(np.median(c @ L), .02)) if 'luma' in t else c; c *= (1 - t['ao'] * (1 - ao[m]))[:, None]; col[m] = c
        r = rough[m]; orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] + .5 * (r - np.median(r)), .25, 1), np.zeros(m.sum())]; mask[m, 0] = t.get('dye', 0); detail[m] = t['weave']
    if which == 'Head': col, orm, detail = __import__('face').paint(col, orm, detail, pn, part, pos, q, PARTS, P)
    a = load(P / f'work/{which}_normal.png', N, cov) * 2 - 1; b = load(find('normal'), N, cov) * 2 - 1; b[..., 1] *= -1; hp = b[..., :2] - np.stack([ndimage.gaussian_filter(b[..., i], N / 170) for i in (0, 1)], -1)      # Meshy's map is y down; only its fine weave and grain are taken
    bad = np.maximum(np.isin(pn, ('Collar',)) * 1.0, 1 - ss(.35, .6, a[..., 2]))[..., None]; a = a * (1 - bad) + np.array([0, 0, 1]) * bad      # where the bake met its own back side the surface keeps its shape
    cloth = pn == 'Trousers'      # Meshy's grain draws the sash's outline on the thigh behind it: the trousers get an even weave of the same strength
    if NEW is not None: hh = ndimage.gaussian_filter(NEW['h'], .7); hp = np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8 * TUNE['second'].get('relief', 3)
    elif cloth.any(): r_ = np.random.default_rng(412).standard_normal((N, N, 2)); r_ = np.stack([ndimage.gaussian_filter(r_[..., i], 1.3) - ndimage.gaussian_filter(r_[..., i], 3) for i in (0, 1)], -1); hp[cloth] = r_[cloth] / r_.std() * 1.4826 * np.median(np.abs(hp[cloth]))
    a[..., :2] += hp * detail[..., None]; a /= np.linalg.norm(a, axis=2)[..., None]; save(a * .5 + .5, f'{stem}_normal2.png', cov); im = Image.open(OUT / f'{stem}_normal2.png').resize((1024, 1024), Image.LANCZOS); im.save(OUT / f'{stem}_normal.png')
    save(col, f'{stem}_basecolor.png', cov); save(orm, f'{stem}_orm2.png', cov); Image.open(OUT / f'{stem}_orm2.png').resize((1024, 1024), Image.LANCZOS).save(OUT / f'{stem}_orm.png'); mk = pad((mask * 255).astype('u1'), cov)[::N // 1024, ::N // 1024]; Image.fromarray(mk, 'RGBA').save(OUT / f'{stem}_region_mask.png'); np.savez_compressed(OUT / f'{stem}_part.npz', part=part.astype('i2'), pos=pos, cov=cov); RAW[which] = (np.clip(col, 0, 1), mask[..., 0] > .5, cov)
    for n in np.unique(pn): m = (pn == n) & cov; c = col[m]; mx = c.max(1); print(f'{which} {n:12s} luma {(c @ L).mean():.3f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f}')
old = json.loads((P / 'work/old_ramps.json').read_text()); lums = np.concatenate([luminance(c[m & v]) for c, m, v in RAW.values()]); lo, hi = TUNE['dye'].get('range') or np.percentile(lums, [.5, 99.5]);      # held fast, or a darker sash would also change the headscarf
print('dye range', lo, hi, 'median', np.median(lums)); D = TUNE['dye']; ramps = {}
for v, r in old.items():
    c = np.array(r['colors']); x = np.linspace(0, 1, 16) ** D['gamma'] * D['top'] + D['bottom']; c = np.stack([np.interp(x, np.linspace(0, 1, 16), c[:, i]) for i in range(3)], 1); y = (c @ L)[:, None]; c = np.clip(y + D['sat'] * (c - y), 0, 1); ramps[v] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(c, 6).tolist())]
json.dump(dict(variants=list(ramps), materials=[dict(base='M412', prefix='M412', mask='m412_region_mask.png', ramps=ramps), dict(base='M412Head', prefix='M412Head', mask='m412_head_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
