"""Step 5: compose.py: runtime maps from the projected paint, the bakes and the part of every texel. Writes work/maps/ (m620_*.png body 2K, m620_head_*.png 1K,
ramps.json). Settings in tune.json. Never works on an earlier result."""
import json, sys, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared'))
from gutter_fill import coverage, pad
from region_variants import luminance
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); g = np.load(P / 'work/rig_split.npz'); PARTS = np.array([str(x) for x in g['parts']]); L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/tune.json').read_text()); N = 2048
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); gf = ndimage.gaussian_filter
fam = lambda n: 'Cord' if n.split('.')[0].split('_')[0] in ('Cord', 'Knot', 'Loop', 'End') else n.split('.')[0].split('_')[0]
def load(p, cov, mode='RGB'):
    a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
def save(a, n, cov, size): im = Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)); (im if size == N else im.resize((size, size), Image.LANCZOS)).save(OUT / n)
def eyes(col, orm, detail, part, pos):
    """Own paint on the eyeballs: iris centred on each ball, lid shadow, redder corners, a small light."""
    E = T['eye']; J = json.loads((P / 'work/body_joints.json').read_text()); mix = lambda x, y, t: x * (1 - t)[:, None] + np.asarray(y) * t[:, None]
    for s in 'LR':
        m = PARTS[part] == f'Eye.{s}'; c0 = J[f'eye.{s}'][0]; q = 1 if s == 'L' else -1; cx, cz = c0[0] + q * E['dx'], c0[2] + E['dz']; X = pos[m]; dx, dz = X[:, 0] - cx, X[:, 2] - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); R = E['iris']
        c = np.tile([.60, .54, .49], (m.sum(), 1)); c = mix(c, [.58, .36, .30], ss(.007, .0125, np.abs(dx)) * .75); fib = .5 + .5 * np.sin(a * 23 + 3 * np.sin(a * 5)); ir = np.outer(.8 + .35 * fib, E['rgb']) * (1 + .5 * ss(-.2 * R, -R, dz))[:, None]; ir = mix(ir, [.06, .045, .035], ss(.78 * R, R, r)); c = mix(c, ir, 1 - ss(.94 * R, 1.06 * R, r)); c = mix(c, [.015, .012, .012], 1 - ss(.36 * R, .46 * R, r))
        c = c * (1 - .55 * ss(.15 * R, 1.25 * R, dz))[:, None]; hl = np.hypot(dx + .35 * R, dz - .38 * R); c = mix(c, [.9, .9, .88], 1 - ss(.12 * R, .24 * R, hl)); col[m] = c; orm[m] = [.5, .25, 0]; detail[m] = 0
def clean_face(col, orm, pn, pos, nor, cov):
    """The lead's word at STOP B: the sooty places beside the brows and in the cheeks come up (T['lift']). Most of that darkness is not paint but the modelled hollow in a high sun, so paint times light is judged, smoothed over 5 mm on the skin itself, and the hollows of the cheeks and the ends of the brows are named outright, so the seams of the atlas do not matter; pores and
    stubble are finer and stay. Between the lips only dark mouth colour: the strip's own chart, a margin round it and the lip skin within 1.6 mm of it."""
    from scipy.spatial import cKDTree
    K = T['lift']; m = (pn == 'Face') & cov; X = pos[m]; c = col[m]; y = c @ L; nn = nor[m] / np.maximum(np.linalg.norm(nor[m], axis=1), 1e-6)[:, None]; sun = np.array([[np.sin(q) * .7, -np.cos(q) * .7, .71] for q in np.radians((-55, -20, 20, 55))]); y0 = y; y = y * (.35 + .65 * np.clip(nn @ sun.T, 0, None).mean(1)); k = np.random.default_rng(0).permutation(len(X))[:60000]; t = cKDTree(X[k]); grid = np.unique(np.round(X / .003).astype(int), axis=0) * .003; near = t.query_ball_point(grid, .010); g_ = np.array([np.average(y[k[i]], weights=np.exp(-((X[k[i]] - p) ** 2).sum(1) / (2 * .005 ** 2))) if len(i) else np.nan for i, p in zip(near, grid)]); ok = np.isfinite(g_)
    d, i = cKDTree(grid[ok]).query(X, k=6); w = 1 / (d + 5e-4); low = (g_[ok][i] * w).sum(1) / w.sum(1); front = (X[:, 1] < -.03) & (X[:, 2] > 1.55); mid = np.median(low[front]); q = (1 - ss(K['dark'], K['light'], low / mid)) * ss(-.75, -.25, nn[:, 2]); y = y0; h = g['pos'][[str(x) for x in g['names']].index('B_Head')]; spot = lambda cx, cz, rx, rz: np.exp(-((np.abs(X[:, 0]) - cx) / rx) ** 2 - ((X[:, 2] - h[2] - .03 - cz) / rz) ** 2) * front; q = np.maximum(q, np.clip(1.15 * np.maximum(spot(.050, -.053, .024, .034), spot(.057, .012, .018, .016)), 0, 1)); hue = np.median(c[front] / y[front][:, None], axis=0); n = c * (1 + K['gain'] * q)[:, None]; yn = n @ L; f = (K['hue'] * q)[:, None]; col[m] = n * (1 - f) + hue * yn[:, None] * f
    print('face lift: dark share', round(float((q[front] > .5).mean()), 3), 'low luma 5/50 % before', np.round(np.percentile(low[front] / mid, [5, 20, 35]), 2), 'face mean', round(float(y[front].mean()), 3), '->', round(float((col[m] @ L)[front].mean()), 3))
    mo = pn == 'Mouth'; mt = cKDTree(pos[mo & cov]); d, _ = mt.query(pos[m]); w = (1 - ss(.0008, .0024, d))[:, None]; dark = np.array([.13, .055, .045]); col[m] = col[m] * (1 - w) + dark * w; orm[m] = orm[m] * (1 - w) + np.array([.1, .8, 0]) * w
PXM = 1254 / json.loads((P / 'work/repaint/views.json').read_text())['cloth']['size']      # picture pixels per metre
def weave(col, h, see, pn, pos, nor):
    """Cloth no picture saw well (top of the shoulders, inner thighs, linings) had only smeared streaks: they are smoothed and the weave of a well seen place of the back picture is laid over them at its true size."""
    q = np.asarray(Image.open(P / 'work/repaint/al_cloth_back.png').convert('RGB'), 'f4') / 255 @ L; q = np.clip(q / gf(q, 9) - 1, -.45, .45); ax = np.abs(nor).argmax(-1)
    for n, (x0, x1, y0, y1) in (('Vest', (560, 700, 120, 285)), ('Trousers', (460, 550, 800, 910))):
        m = pn == n; t = q[y0:y1, x0:x1]; X = pos[m] * PXM; k = ax[m]; u, v = np.where(k == 0, X[:, 1], X[:, 0]), np.where(k == 2, X[:, 1], X[:, 2]); f = lambda c, k_: np.abs((c + k_ * 40) % (2 * k_) - k_) * (k_ - 1) / k_; d = ndimage.map_coordinates(t, [f(v, t.shape[0]), f(u, t.shape[1])], order=1); w = 1 - ss(.30, .72, see[m]); g_ = gf(m.astype('f4'), 6); lo = np.stack([(gf(col[..., c] * m, 6) / np.maximum(g_, 1e-3))[m] for c in range(3)], -1); col[m] = col[m] * (1 - w)[:, None] + lo * (1 + d)[:, None] * w[:, None]; h[m] = h[m] * (1 - w) + np.clip(d, -.4, .4) * w; print('weave laid over', n, round(float((w > .5).mean()), 3))
RAW = []
for which, stem, size in (('Body', 'm620', 2048), ('Head', 'm620_head', 1024)):
    q = np.load(P / f'work/geo_{which}.npz'); z = np.load(P / f'work/repaint/paint_{which}.npz'); col = z['col'].astype('f4'); h = z['h']; own = z['own']; cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, inner = z['part'][i], z['pos'][i], z['inner'][i] > 0; pn = np.array([fam(n) for n in PARTS])[part]
    if which == 'Body': weave(col, h, z['see'][i], pn, pos, z['nor'][i])
    ao = gf(load(P / f'work/{which}_ao.png', cov, 'L'), 1.5); a = load(P / f'work/{which}_normal.png', cov) * 2 - 1; bad = (1 - ss(.35, .6, a[..., 2]))[..., None]; a = a * (1 - bad) + np.array([0, 0, 1]) * bad      # where the bake met its own back side the surface keeps its shape
    def curve(s): nx, ny = gf(a[..., 0], s), gf(a[..., 1], s); return (np.gradient(nx, axis=1) - np.gradient(ny, axis=0)) * s      # ridge +, valley -
    cav = sum(np.clip(curve(s) / T['cavity_scale'], -1, 1) for s in (1.5, 4, 10)) / 3; orm = np.zeros((N, N, 3), 'f4'); mask = np.zeros((N, N, 4), 'f4'); detail = np.zeros((N, N), 'f4')
    for n in np.unique(pn):
        t = {**T['default'], **T['parts'].get(n, {})}; m = pn == n; c = col[m]; lum = c @ L; mid = np.median(lum); s = np.clip(mid + t['contrast'] * (lum - mid), .004, 1); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None]); c = c * np.array(t['gain']); c = c * (t['luma'] / max(np.median(c @ L), .02)) if 'luma' in t else c
        shade = (1 - t['ao'] * (1 - ao[m])) * (1 + t['cavity'] * cav[m]); shade = np.where(inner[m], (1 - .15 * (1 - ao[m])) * t['lining'], shade); tint = np.array(t.get('valley', [1, 1, 1])) ** np.clip(1 - shade, 0, 1)[:, None]; col[m] = c * shade[:, None] * tint      # skin valleys turn redder, not greyer
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m] - .10 * cav[m], .25, 1), np.zeros(m.sum())]; mask[m, 0] = t.get('dye', 0); detail[m] = t['relief']
    m = pn == 'Mouth'; col[m] = [.13, .055, .045]; orm[m] = [.1, .8, 0]; detail[m] = 0
    if which == 'Head': eyes(col, orm, detail, part, pos); clean_face(col, orm, pn, pos, z['nor'][i], cov)
    hh = gf(h, .7); hp = np.stack([-ndimage.sobel(hh, 1), ndimage.sobel(hh, 0)], -1) / 8; a[..., :2] += hp * detail[..., None]; a /= np.linalg.norm(a, axis=2)[..., None]; save(a * .5 + .5, f'{stem}_normal.png', cov, 1024); save(col, f'{stem}_basecolor.png', cov, size); save(orm, f'{stem}_orm.png', cov, 1024); k = N // 1024; Image.fromarray(pad((mask * 255).astype('u1'), cov)[::k, ::k], 'RGBA').save(OUT / f'{stem}_region_mask.png'); np.savez_compressed(OUT / f'{stem}_part.npz', part=part.astype('i2'), pos=pos, cov=cov, inner=inner)
    if (mask[..., 0] > .5).any(): RAW.append(luminance(np.clip(col, 0, 1)[(mask[..., 0] > .5) & cov]))
    for n in np.unique(pn): m = (pn == n) & cov; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:10s} luma {(c @ L).mean():.3f} sd {255 * (c @ L).std():.1f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f}')
old = json.loads((P / 'work/old_ramps_raw.json').read_text()); lums = np.concatenate(RAW); lo, hi = np.percentile(lums, [.5, 99.5]); print('dye range', lo, hi, 'median', np.median(lums)); ramps = {}
for v in 'abc':                                            # ramps of the native palettes 621, 622, 623: dark end to light end over the vest's own range
    D = T['dye'][v]; c = np.array(old[f'Bedraggled_{v.upper()}'][0]['colors'])[8:11].mean(0) * D['gain']      # the native cloth colour; the native ramp itself is flat above its middle and black below, so the weave would vanish in it
    x = np.linspace(lo, hi, 16) / np.median(lums); k = np.clip(x ** D['gamma'], D['low'], D['high'])[:, None]; c = c * k; c = c * (1 + np.array([.10, .02, -.12]) * np.clip(k - 1, -.6, .6)); y = (c @ L)[:, None]; ramps[f'bedraggled_{v}'] = [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(y + D['sat'] * (c - y), 0, 1), 6).tolist())]
json.dump(dict(variants=list(ramps), materials=[dict(base='Bedraggled', prefix='Bedraggled', mask='m620_region_mask.png', ramps=ramps)]), open(OUT / 'ramps.json', 'w'))
