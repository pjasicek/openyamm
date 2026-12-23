"""Step 6: runtime maps from the projected paint, the bakes and the part of every texel: compose.py -> work/maps/ (m464_*.png body 2K, m464_head_*.png 1K, ramps.json).
Settings in tune.json. Never works on an earlier result. Embroidery (silver thread and green buds) is found in the paint itself, stands up in the relief and never enters the dye mask."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); sys.path.insert(0, str(P / 'scripts'))
from gutter_fill import coverage, pad
from region_variants import luminance, write_mask
import face_paint as fp
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); g = np.load(P / 'work/final.npz'); PT = np.array([str(x) for x in g['parts']]); L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048; gf = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def load(p, cov, mode='RGB'):
    a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
def save(a, n, cov, size): im = Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)); (im if size == N else im.resize((size, size), Image.LANCZOS)).save(OUT / n)
def eyes(col, orm, detail, part, pos):
    """own paint on the eyeballs, centred on the iris of the detailed eye: grey-green iris, dark ring, pupil, lid shadow, pink corners, a small light"""
    E = T['eye']; H = np.load(P / 'work/head.npz'); mix = lambda x, y, t: x * (1 - t)[:, None] + np.asarray(y) * t[:, None]
    for s in 'LR':
        m = PT[part] == f'Eye.{s}'; i = H[f'Iris.{s}|v']; w = H[f'White.{s}|v']; cx, cz = (i[:, 0].min() + i[:, 0].max()) / 2, (i[:, 2].min() + i[:, 2].max()) / 2; R = np.linalg.norm(i[:, [0, 2]] - [cx, cz], axis=1).max() * E['iris']; X = pos[m]; dx, dz = X[:, 0] - cx, X[:, 2] - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); wid = (w[:, 0].max() - w[:, 0].min()) / 2
        c = np.tile(E['white'], (m.sum(), 1)); c = mix(c, [.70, .42, .38], ss(.55 * wid, 1.0 * wid, np.abs(dx)) * .55); fib = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); ir = np.outer(.80 + .35 * fib, E['rgb']) * (1 + .5 * ss(-.2 * R, -R, dz))[:, None]; ir = mix(ir, np.array(E['rgb']) * [1.25, 1.05, .7], ss(.62 * R, .40 * R, r) * .5); ir = mix(ir, [.07, .09, .085], ss(.78 * R, R, r)); c = mix(c, ir, 1 - ss(.94 * R, 1.06 * R, r)); c = mix(c, [.012, .012, .014], 1 - ss(.36 * R, .46 * R, r))
        c = c * (1 - E['lid'] * ss(.25 * R, 1.15 * R, dz))[:, None]; hl = np.hypot(dx + .33 * R, dz - .12 * R); c = mix(c, [.95, .96, .96], 1 - ss(.10 * R, .20 * R, hl)); dp = fp.under_lid(X); c = c * ((1 - .55 * ss(3.4, 1.0, dp)) * (1 - .85 * ss(1.35, .55, dp)))[:, None];     # shadow of the lid, dark right under it
        col[m] = c; orm[m] = [.5, .22, 0]; detail[m] = 0
def repair(which, col, own, pn, see, pos, piece, rel):
    """where a neighbour's paint was caught (black jacket panel on the green collar and trim), and where two side pictures meet unseen (nape)"""
    if which == 'Body':
        for m in ((pn == 'Collar') & own, (pn == 'Jacket') & (piece != 1) & own):
            green = (col[..., 1] > 1.2 * col[..., 0]) & (col @ L > .17); i = ndimage.distance_transform_edt(~(m & ndimage.binary_erosion(green, iterations=2)), return_distances=False, return_indices=True); bad = m & ndimage.binary_dilation(~green, iterations=3); w = gf(bad.astype('f4'), 1.2)[..., None] * m[..., None]; good = gf(np.where(m[..., None], col[tuple(i)], 0), (3, 3, 0)) / np.maximum(gf(m.astype('f4'), 3), 1e-3)[..., None]; col[:] = col * (1 - w) + good * w; print('repaired', int(bad.sum()), 'texels')
    else:
        x, y, h = pos[..., 0], pos[..., 1], pos[..., 2]; m = (pn == 'Head') & own & (y > -.01) & (h > 1.36) & (h < 1.60); k = m & (see > .8); H = np.arange(1.37, 1.60, .01); H = np.array([q for q in H if (k & (np.abs(h - q) < .008)).sum() > 200]); ref = np.array([[col[k & (np.abs(h - q) < .008) & (x * s > 0)].mean(0) for q in H] for s in (1, -1)]).mean(0); ref = ndimage.gaussian_filter1d(ref, 1.5, axis=0)
        lum = col[m] @ L; grain = lum / np.maximum(gf(np.where(own, col @ L, 0), 6)[m] / np.maximum(gf(own.astype('f4'), 6)[m], 1e-3), .05); t = (1 - ss(.55, 1., see[m])) * ss(-.01, .015, y[m]); base = np.stack([np.interp(h[m], H, ref[:, c]) for c in range(3)], -1) * (np.clip(grain, .85, 1.15) ** ss(.05, .5, see[m]))[:, None]; col[m] = col[m] * (1 - t)[:, None] + base * t[:, None]
        from scipy.spatial import cKDTree                    # below the picture's lower edge: the skin of the neckline goes on in the colour just above it
        m = (pn == 'Head') & own & (y < .0) & (h < 1.392); k = (pn == 'Head') & own & (y < .0) & (h > 1.388) & (h < 1.402) & (see > .9); src, c = pos[k][::7], gf(col, (4, 4, 0))[k][::7]; q = pos[m].copy(); q[:, 2] = 1.395; d, i = cKDTree(src).query(q, k=60); base = c[i].mean(1); t = 1 - ss(1.380, 1.391, h[m]); g_ = np.clip((col[m] @ L) / np.maximum(gf(col @ L, 6)[m], .05), .9, 1.1) ** ss(.6, .97, ndimage.minimum_filter(np.where(own, see, 1), 13)[m]); col[m] = col[m] * (1 - t)[:, None] + base * g_[:, None] * t[:, None]
        lu, sat = col @ L, 1 - col.min(-1) / np.maximum(col.max(-1), .02); area = (pn == 'Head') & own & (y < .02) & (h > 1.40) & (h < 1.47); bad = area & ndimage.binary_dilation(area & (sat < .16) & (lu > .35), iterations=6); k = area & ~bad      # grey background caught under the jaw
        if bad.any(): col[bad] = col[k][::5][cKDTree(pos[k][::5]).query(pos[bad], k=40)[1]].mean(1)
        sk = (pn == 'Head') & own; seen = ndimage.minimum_filter(np.where(own, see, 1), 13)
        m = sk & (y < -.05) & (h > 1.41) & (h < 1.465) & (seen < .97); k = sk & (y < -.05) & (h > 1.40) & (h < 1.475) & (seen > .97) & (sat < .6); q = cKDTree(pos[k][::23]); c = gf(col, (3, 3, 0))[k][::23]; d, i = q.query(pos[m], k=500); w = np.exp(-(d / .012) ** 2) + 1e-6; base = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; t = (1 - ss(.6, .97, seen[m]))[:, None]; col[m] = col[m] * (1 - t) + base * t; print('unseen under the chin', int(m.sum()), 'texels')
        flat = sk & ((y < 0) & (h < 1.38) | (y < -.05) & (h > 1.41) & (h < 1.465) | (y > -.01) & (h < 1.56)); rel[flat] *= ss(.6, .97, seen[flat]); c_ = sk & (y < -.08) & (h > 1.42) & (h < 1.478); rel[c_] *= ss(.0012, .003, np.abs(x[c_] + .0115))      # no relief from the edge between two pictures
        m = (pn == 'Head') & own & (y < -.08) & (h > 1.42) & (h < 1.48); f_ = m.astype('f4'); lo, wide = (gf(np.where(m[..., None], col, 0), (q, q, 0)) / np.maximum(gf(f_, q), 1e-3)[..., None] for q in (4, 24)); w = (ss(.013, .005, np.abs(x + .011)) * ss(1.478, 1.470, h) * ss(1.424, 1.434, h))[m][:, None]; col[m] *= 1 + (wide[m] / np.maximum(lo[m], .05) - 1) * w      # front and side picture meet on the chin
        print('background under the jaw', int(bad.sum()), 'texels')
def even(col, m, own, pos, r=.004):
    """the colour runs on over chart borders: near a border its broad tone is the mean of the skin around the point in space, not in the atlas"""
    from scipy.spatial import cKDTree
    d = ndimage.distance_transform_edt(own & m); near = m & own & (d < 28) & ~((pos[..., 1] < 0) & (np.abs(pos[..., 0]) < .062) & (pos[..., 2] > 1.505) & (pos[..., 2] < 1.60)); w0 = np.maximum(gf((m & own).astype('f4'), 7), 1e-3)[..., None]; low = gf(np.where((m & own)[..., None], col, 0), (7, 7, 0)) / w0
    k = m & own; src, c = pos[k][::9], col[k][::9]; dd, i = cKDTree(src).query(pos[near], k=48, distance_upper_bound=r); ok = np.isfinite(dd); g = np.where(ok, np.exp(-(np.where(ok, dd, 0) / (r * .5)) ** 2), 0); c = np.concatenate([c, c[:1]]); want = (c[i] * g[..., None]).sum(1) / np.maximum(g.sum(1), 1e-6)[:, None]
    t = ((1 - ss(8, 28, d[near])) * (g.sum(1) > 1))[:, None]; col[near] *= 1 + (np.clip(want / np.maximum(low[near], .02), .75, 1.33) - 1) * t; print('evened near chart borders', int(near.sum()), 'texels')
RAW, HAIR = [], []; lin = lambda s: np.where(np.asarray(s) <= .04045, np.asarray(s) / 12.92, ((np.asarray(s) + .055) / 1.055) ** 2.4)
def fingertips(col, rel, own, pn, see, pos):
    """fingers beyond the knuckles where no picture looked: the tone of the skin around, without the torn edges of the pictures; returns how much of the baked relief goes"""
    from scipy.spatial import cKDTree
    J = {str(n): p for n, p in zip(g['names'], g['pos'])}; out = np.zeros(own.shape, 'f4'); seen = ndimage.minimum_filter(np.where(own, see, 1), 9)
    for s in 'LR':
        k = np.mean([J[f'B_{s}_Finger{i}1'] for i in (2, 3, 4, 5)], 0); d = k - J[f'B_{s}_Hand']; d /= np.linalg.norm(d); m = own & (pn == 'Hand') & (pos[..., 0] * (1 if s == 'L' else -1) > 0); f = m & (((pos - k) @ d) > .012); src = m & (seen > .97) & (((pos - k) @ d) > -.03); c = gf(col, (2, 2, 0))[src][::5]; q = pos[f]; dd, i = cKDTree(pos[src][::5]).query(q, k=60); w = 1 / (dd + .003) ** 2; base = (c[i] * w[..., None]).sum(1) / w.sum(1)[:, None]; t = 1 - ss(.55, .97, seen[f]); col[f] = col[f] * (1 - t)[:, None] + base * t[:, None]; rel[f] *= 1 - t; o = np.zeros(f.sum()); out[f] = np.maximum(t, .55)
    print('fingertips', int((out > .9).sum()), 'texels'); return gf(out, 1.5)
def head_ramps():
    """hair per tier: auburn, blonde, black; ramps over the brightness of our own hair paint"""
    x = HAIR[0]; lo, hi = np.percentile(x, [.5, 99.5]); med = np.median(x); r = {}
    for v in 'abc':
        D = T['hair_dye'][v]; k = np.clip((np.linspace(lo, hi, 16) / med) ** D['gamma'], .1, 4)[:, None]; c = lin(np.array(D['rgb']) / 255) * k; r[f'm464_{v}'] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(c, 0, 1), 6).tolist())]
    print('hair range', lo, hi, 'median', med); return dict(base='VampireTownswomanHead', prefix='VampireTownswomanHead', mask='m464_head_region_mask.png', ramps=r)
def main(which, stem, size):
    q = np.load(P / f'work/geo_{which}.npz'); z = np.load(P / f'work/repaint/paint_{which}.npz'); col = z['col'].astype('f4'); h = z['h'].astype('f4'); own = z['own']; cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, piece, nor = z['part'][i], z['pos'][i], z['piece'][i], z['nor'][i]; names = PT[part]; pn = np.array([n if n in ('Jacket.lining', 'Sash.lower') else n.split('.')[0] for n in PT])[part]
    see = z['see']; repair(which, col, own, pn, see, pos, piece, h)
    if which == 'Head': gone = fp.paint_out(col, h, own, pn, pos); hair_up, hair_dye = fp.hair(col, own, pn, pos, nor, T)
    else: tips = fingertips(col, h, own, pn, see, pos)
    pn = np.where((pn == 'Jacket') & (piece == 1), 'Panel', pn); lu, mx, mn = col @ L, col.max(-1), col.min(-1); sat = (mx - mn) / np.maximum(mx, .02); silver = np.zeros((N, N), 'f4'); bud = silver.copy(); dye = silver.copy(); gr = col[..., 1] / np.maximum(np.maximum(col[..., 0], col[..., 2]), .02)
    if which == 'Body':
        m = pn == 'Panel'; trim = ndimage.distance_transform_edt(~((pn == 'Jacket') & own)); silver[m] = (ss(.36, .52, lu) * ss(.32, .18, sat))[m]; bud[m] = (ss(1.12, 1.3, gr) * ss(.22, .32, lu) * ss(5, 9, trim))[m]; near = m & (trim < 9); dye[near] = (ss(1.12, 1.3, gr) * (1 - ss(5, 9, trim)))[near]
        m = pn == 'Panel'; w = (ss(1.03, 1.10, gr) * (1 - bud) * (1 - dye))[m][:, None]; col[m] = col[m] * (1 - w) + np.minimum((col[m] @ L)[:, None], .17) * np.array([1.02, .98, 1.01]) * w      # green caught from the trim on black leather is not dyed: make it leather
        m = np.isin(pn, ('TabBlack', 'TabLow', 'Sash.lower', 'Jacket.lining', 'Top')); w = ss(1.0, 1.07, gr)[m][:, None]; col[m] = col[m] * (1 - w) + np.minimum((col[m] @ L)[:, None], .17) * np.array([1.02, .98, 1.01]) * w      # the same on the black flaps and linings
        m = pn == 'Trousers'; silver[m] = (ss(.42, .58, lu) * ss(.45, .25, sat) * (np.abs(nor[..., 0]) > .25))[m]; dye[m] = 1; dye[np.isin(pn, ('Jacket', 'Collar', 'Sash', 'TabGreen'))] = 1; dye *= (1 - silver) * (1 - bud); print('embroidery: share of the panels', round(float((silver + bud)[(pn == 'Panel') & own].mean()), 3), 'of the trousers', round(float(silver[m & own].mean()), 3))
    ao = load(P / f'work/{which}_ao.png', cov, 'L'); ao = gf(np.where(pn == 'Head', ndimage.median_filter(ao, 9), ao) if which == 'Head' else ao, 1.5); a = load(P / f'work/{which}_normal.png', cov) * 2 - 1; bad = (1 - ss(.30, .55, a[..., 2]))[..., None]; a = a * (1 - bad) + np.array([0, 0, 1]) * bad      # where the bake met its own back side the surface keeps its shape
    if which == 'Head':                                    # single wrong rays of the bake: a scratch under the eye, dotted lines between strands
        for n_, k_ in (('Head', 9), ('Hair', 3)): m = pn == n_; a[m] = np.stack([ndimage.median_filter(a[..., c_], k_) for c_ in range(3)], -1)[m]
    if which == 'Head':                                    # hair: only the broad shape of the bake, the strands are our own; the hollow under the brows a little flatter
        m = pn == 'Hair'; k = gf((m & own).astype('f4'), 9); b_ = np.stack([gf(np.where(m & own, a[..., c_], 0), 9) for c_ in range(3)], -1) / np.maximum(k, 1e-3)[..., None]; b_[np.linalg.norm(b_, axis=2) < .2] = [0, 0, 1]; a[m] = b_[m] / np.linalg.norm(b_[m], axis=1)[:, None]; hollow = fp.calm(a, ao, gone, own, pn, pos)
    else: w = (.8 * tips)[..., None]; a = a * (1 - w) + np.array([0, 0, 1]) * w
    if which == 'Head': m = (pn == 'Head') & (pos[..., 1] > -.005) & (pos[..., 2] < 1.52); w = (m * ss(.024, .012, np.abs(pos[..., 0])))[..., None]; a = a * (1 - w) + np.array([0, 0, 1]) * w      # crease down the nape, along the chart border
    def curve(s): nx, ny = gf(a[..., 0], s), gf(a[..., 1], s); return (np.gradient(nx, axis=1) - np.gradient(ny, axis=0)) * s      # ridge +, valley -
    rim = ndimage.distance_transform_edt(own); keep = lambda s: np.where(pn == 'Head', ss(s, 3 * s, rim), 1) if which == 'Head' else 1      # the tangent frame jumps at a chart border: no ridge there
    cav = sum(np.clip(curve(s) / T['cavity_scale'], -1, 1) * keep(s) for s in (1.5, 4, 10)) / 3; orm = np.zeros((N, N, 3), 'f4'); detail = np.zeros((N, N), 'f4')
    for n in np.unique(pn):
        t = {**T['default'], **T['parts'].get(n, {})}; m = pn == n; c = col[m]; lum = c @ L; e = (silver + bud)[m]; mid = np.median(lum[e < .1]); s = np.where(e > .3, lum, np.clip(mid + t['contrast'] * (lum - mid), .004, 1)); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']) * (1 - e)[:, None] + c * e[:, None]
        c = c * (1 + t.get('pores', 0) * np.clip(h[m], -.05, .05))[:, None]; shade = (1 - t['ao'] * (1 - ao[m])) * (1 + t['cavity'] * cav[m] * (1 - e)); tint = np.array(t.get('valley', [1, 1, 1])) ** np.clip(1 - shade, 0, 1)[:, None]; wear = np.clip(cav[m], 0, 1)[:, None] * t.get('wear', 0) * (1 - e)[:, None]; c = c * shade[:, None] * tint; col[m] = c * (1 - wear) + np.array([.42, .38, .37]) * wear
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m] - .10 * cav[m], .22, 1), np.zeros(m.sum())]; detail[m] = t['relief']
    if which == 'Body':
        S_ = T['silver']; w = silver[..., None]; lum = (col @ L)[..., None]; thread = np.clip(lum * S_['gain'], 0, .93) * np.array(S_['rgb']); col = col * (1 - w) + thread * w; orm = orm * (1 - w) + np.array([S_['spec'], S_['rough'], 0]) * w; edge = np.clip(gf(np.maximum(silver, bud), 2.2) - np.maximum(silver, bud), 0, 1) * (pn != 'x'); col *= (1 - S_['edge'] * edge)[..., None]
        near = np.abs(np.gradient(gf(np.maximum(silver, bud), .8))).sum(0)
        up = gf(np.maximum(silver, bud), 1.3) * S_['height']; detail = detail * (1 - .5 * np.maximum(silver, bud))
    else: even(col, pn == 'Head', own, pos); soft = fp.brows(col, orm, detail, hollow, own, pn, pos); eyes(col, orm, detail, part, pos); up = hair_up; dye = np.maximum(hair_dye, soft)
    hh = gf(h, .7); sob = lambda x: np.stack([-ndimage.sobel(x, 1), ndimage.sobel(x, 0)], -1) / 8; a[..., :2] += sob(hh) * detail[..., None] + sob(up); a /= np.linalg.norm(a, axis=2)[..., None]
    save(a * .5 + .5, f'{stem}_normal.png', cov, T['normal_size'][which]); save(col, f'{stem}_basecolor.png', cov, size); save(orm, f'{stem}_orm.png', cov, 1024); np.savez_compressed(OUT / f'{stem}_part.npz', part=part.astype('i2'), pos=pos, cov=cov, silver=silver.astype('f2'), bud=bud.astype('f2'), dye=dye.astype('f2'))
    if which == 'Head': HAIR.append(luminance(np.clip(col, 0, 1)[(dye > .95) & cov]))
    k = pad((np.stack([dye] * 3, -1) * 255).astype('u1'), cov)[..., 0]; write_mask([np.asarray(Image.fromarray(k).resize((1024, 1024), Image.BOX), float) / 255], OUT / f'{stem}_region_mask.png', 1024); back = np.asarray(Image.open(OUT / f'{stem}_region_mask.png')); print('mask', back.shape, 'share per channel', (back.reshape(-1, back.shape[-1]) > 127).mean(0).round(3)); 
    if which == 'Body': RAW.append(luminance(np.clip(col, 0, 1)[(dye > .9) & cov]))
    for n in np.unique(pn): m = (pn == n) & cov; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:14s} luma {(c @ L).mean():.3f} sd {255 * (c @ L).std():.1f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f}')
import sys
if 'head' in sys.argv[1:]:                                 # the head alone
    main('Head', 'm464_head', 1024); J_ = json.loads((OUT / 'ramps.json').read_text()); J_['materials'] = J_['materials'][:1] + [head_ramps()]; (OUT / 'ramps.json').write_text(json.dumps(J_)); sys.exit()
main('Body', 'm464', 2048); main('Head', 'm464_head', 1024)
lums = np.concatenate(RAW); lo, hi = np.percentile(lums, [.5, 99.5]); med = np.median(lums); print('dye range', lo, hi, 'median', med); ramps = {}
for v in 'abc':                                            # the cloth colours of the native palettes 464-466, spread over the range of the weave
    D = T['dye'][v]; x = np.linspace(lo, hi, 16) / med; k = np.clip(x ** D['gamma'], .15, 3)[:, None]; c = lin(np.array(D['rgb']) / 255) * D['gain'] * k; y = (c @ L)[:, None]; c = y + (c - y) * np.clip(1.0 - D['pale'] * np.clip(k - 1, 0, 2), .3, 1); ramps[f'm464_{v}'] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(c, 0, 1), 6).tolist())]
json.dump(dict(variants=list(ramps), materials=[dict(base='VampireTownswoman', prefix='VampireTownswoman', mask='m464_region_mask.png', ramps=ramps), head_ramps()]), open(OUT / 'ramps.json', 'w')); print('MAPS')
