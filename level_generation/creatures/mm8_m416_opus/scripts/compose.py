"""Step 6: runtime maps from the projected paint, the bakes and the part of every texel: compose.py [Body|Head|Quiver ...] -> work/maps/ (m416_*.png body 2K, m416_head_*.png 1K, m416_quiver_*.png 512, ramps.json).
Settings in tune.json; every family of parts is brought to its 'target' colour (median). Never works on an earlier result. Dye mask: vest cloth and bandanna; ramps from the native palettes 417-419 (native_ramp.json)."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); sys.path.insert(0, str(P / 'scripts'))
from gutter_fill import coverage, pad
from region_variants import luminance, write_mask
from region_names import MATS, QUIVER
import face_paint as fp
Image.MAX_IMAGE_PIXELS = None; OUT = P / 'work/maps'; OUT.mkdir(exist_ok=True); g = np.load(P / 'work/final.npz'); PT = np.array([str(x) for x in g['parts']]); L = np.array([.2126, .7152, .0722]); T = json.loads((P / 'scripts/tune.json').read_text()); gf = ndimage.gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda s: np.where(np.asarray(s) <= .04045, np.asarray(s) / 12.92, ((np.asarray(s) + .055) / 1.055) ** 2.4)
def fam(n):
    if n in ('Vest.lining', 'Bandanna.lining'): return n
    if n.startswith('Quiver.'): n = n[7:]; return 'Vane' if n.startswith('Vane') else 'Shaft' if n.startswith('Shaft') else 'QStrap' if n.startswith('Strap') else 'Loop' if n.startswith('Loop') else n
    k = n.split('.')[0]; return 'Button' if k.startswith('Button') else {'Placket': 'Vest', 'Knot': 'Sash', 'Tail': 'Sash', 'ScarfKnot': 'Bandanna', 'ScarfTail': 'Bandanna', 'Temple': 'Hair', 'Strand': 'Hair', 'Midriff': 'Arm'}.get(k, k)
FAM = np.array([fam(n) for n in PT]); DYE = ('Vest', 'Vest.lining', 'Lapel', 'Collar', 'Bandanna', 'Bandanna.lining')
def load(p, cov, mode='RGB'):
    N = len(cov); a = np.asarray(Image.open(p).convert(mode)); k = a.shape[0]; c = cov if k == N else np.asarray(Image.fromarray(cov).resize((k, k), Image.NEAREST)); a = pad(a, c); return np.asarray(Image.fromarray(a).resize((N, N), Image.LANCZOS), 'f4') / 255
def save(a, n, cov, size): im = Image.fromarray(pad((np.clip(a, 0, 1) * 255 + .5).astype('u1'), cov)); (im if size == len(cov) else im.resize((size, size), Image.LANCZOS)).save(OUT / n)
def even(col, m, own, pos, skip, r=.004):
    """the colour runs on over chart borders: near a border its broad tone is the mean of the skin around the point in space, not in the atlas"""
    d = ndimage.distance_transform_edt(own & m); near = m & own & (d < 28) & ~skip; w0 = np.maximum(gf((m & own).astype('f4'), 7), 1e-3)[..., None]; low = gf(np.where((m & own)[..., None], col, 0), (7, 7, 0)) / w0
    k = m & own; src, c = pos[k][::9], col[k][::9]; dd, i = cKDTree(src).query(pos[near], k=48, distance_upper_bound=r); ok = np.isfinite(dd); q = np.where(ok, np.exp(-(np.where(ok, dd, 0) / (r * .5)) ** 2), 0); c = np.concatenate([c, c[:1]]); want = (c[i] * q[..., None]).sum(1) / np.maximum(q.sum(1), 1e-6)[:, None]
    t = ((1 - ss(8, 28, d[near])) * (q.sum(1) > 1))[:, None]; col[near] *= 1 + (np.clip(want / np.maximum(low[near], .02), .75, 1.33) - 1) * t; print('evened near chart borders', int(near.sum()), 'texels')
def mend(col, h, m, own, pos, see, zone, keep=.75, r=.02):
    """skin where the pictures met badly (armpit, inner side of the upper arm): its broad tone comes from the well seen skin around it in space, the grain stays where a picture saw it"""
    k = m & own; seen = ndimage.minimum_filter(np.where(own, see, 1), 21); src = k & (seen > keep) & ~zone; w0 = np.maximum(gf(k.astype('f4'), 6), 1e-3)[..., None]; low = gf(np.where(k[..., None], col, 0), (6, 6, 0)) / w0; T_ = np.maximum(ss(keep, .4, seen), gf(zone.astype('f4'), 18) * 1.4).clip(0, 1) * k; t = k & (T_ > .01); d, i = cKDTree(pos[src][::17]).query(pos[t], k=400); w = np.exp(-(d / (d[:, :1] + r)) ** 2); base = (low[src][::17][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; fine = col[t] / np.maximum(low[t], .03); fine = 1 + (np.clip(fine, .85, 1.15) - 1) * (1 - ss(.35, .9, T_[t]))[:, None]; q = T_[t][:, None]; col[t] = col[t] * (1 - q) + base * fine * q; h[t] *= 1 - T_[t]; print('mended', int((T_ > .5).sum()), 'texels')
RAW = {}
def main(which):
    mat, stem, size, nsize, osize = MATS.get(which, QUIVER); q = np.load(P / f'work/geo_{which}.npz'); z = np.load(P / f'work/repaint/paint_{which}.npz'); col = z['col'].astype('f4'); h = z['h'].astype('f4'); own = z['own']; N = len(own); cov = coverage(q['uv'] * [1, -1] + [0, 1], N, N); i = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); part, pos, nor, see = z['part'][i], z['pos'][i], z['nor'][i], z['see']; pn = FAM[part]; hollow = np.zeros((N, N), 'f4')
    if which == 'Quiver': ao, cav_ = np.ones((N, N), 'f4'), np.ones((N, N), 'f4'); a = np.zeros((N, N, 3), 'f4'); a[..., 2] = 1
    else:
        ao = gf(load(P / f'work/{which}_ao.png', cov, 'L'), 1.5); cav_ = load(P / f'work/{which}_cav.png', cov, 'L'); a = load(P / f'work/{which}_normal.png', cov) * 2 - 1; bad = (1 - ss(.30, .55, a[..., 2]))[..., None]; a = a * (1 - bad) + np.array([0, 0, 1]) * bad
        for n_, k_ in (('Head', 7), ('Arm', 5)):
            m = pn == n_
            if m.any(): a[m] = np.stack([ndimage.median_filter(a[..., c_], k_) for c_ in range(3)], -1)[m]
    if which == 'Head': fp.clean(col, h, own, pn, pos, nor, see); hollow = fp.calm(a, ao, own, pn, pos)
    if which == 'Body':                                    # upper arm: the side that looks at the vest, from the armpit to the elbow
        x = np.abs(pos[..., 0]); m = pn == 'Arm'; zone = m & (pos[..., 2] > 1.17) & (x < .29) & ((nor[..., 0] * np.sign(pos[..., 0]) * .85 - nor[..., 2] * -.5) < .10); zone |= m & (x > .30) & (1 - col.min(-1) / np.maximum(col.max(-1), .02) < .22); zone |= m & (x < .20) & (pos[..., 2] < 1.33) & (pos[..., 2] > 1.15); mend(col, h, m & (np.abs(pos[..., 0]) > .125), own, pos, see, zone)
    def curve(s): nx, ny = gf(a[..., 0], s), gf(a[..., 1], s); return (np.gradient(nx, axis=1) - np.gradient(ny, axis=0)) * s      # ridge +, valley -
    rim = ndimage.distance_transform_edt(own); cav = sum(np.clip(curve(s) / T['cavity_scale'], -1, 1) * ss(s, 3 * s, rim) for s in (1.5, 4, 10)) / 3; orm = np.zeros((N, N, 3), 'f4'); detail = np.zeros((N, N), 'f4'); dye = np.isin(pn, DYE).astype('f4')
    for n in np.unique(pn):
        t = {**T['default'], **T['parts'].get(n, {})}; m = pn == n; c = col[m]; lum = c @ L; k = (own & (see > .5))[m]; k = k if k.sum() > 50 else own[m]; mid = np.median(lum[k]); s = np.clip(mid + t['contrast'] * (lum - mid), .004, 1); c = c * (s / np.maximum(lum, 1e-4))[:, None]; lum = c @ L; c = lum[:, None] + t['sat'] * (c - lum[:, None])
        if 'target' in t: gain = np.array(t['target']) / 255 / np.maximum(np.median(c[k], 0), .01); c = c * gain; print(f'{n}: gain {gain.round(2)}')
        if t.get('hue'): lum = np.maximum(c @ L, 1e-4)[:, None]; g_ = np.array(t['target']) / 255; c = lum * (c / lum * (1 - t['hue']) + g_ / (g_ @ L) * t['hue'])             # one hue on fingers, hand and forearm; brightness stays the paint's
        c = c * (1 + t.get('pores', 0) * np.clip(h[m], -.05, .05))[:, None]; low = np.clip(cav_[m], T['cav_floor'], 1); shade = (1 - t['ao'] * (1 - ao[m])) * (1 + t['cavity'] * cav[m]) * (1 - t['near'] * (1 - low)); tint = np.array(t.get('valley', [1, 1, 1])) ** np.clip(1 - shade, 0, 1)[:, None]; wear = (np.clip(cav[m], 0, 1) * t.get('wear', 0))[:, None]; c = c * shade[:, None] * tint; col[m] = c * (1 - wear) + np.array(t.get('worn', [.62, .46, .32])) * wear
        orm[m] = np.c_[np.full(m.sum(), t['spec']), np.clip(t['rough'] - .35 * h[m] - .10 * cav[m], .22, 1), np.zeros(m.sum())]; detail[m] = t['relief']
    up = np.zeros((N, N), 'f4')
    if which == 'Head':
        even(col, pn == 'Head', own, pos, (pos[..., 1] < -.02) & (np.abs(pos[..., 0]) < .062) & (pos[..., 2] > 1.50) & (pos[..., 2] < 1.66)); fp.hair(col, own, pn, np.array([n.split('.')[0] for n in PT])[part], pos, nor, cav_, h, see, a, T); fp.features(col, orm, detail, own, pn, pos, T); fp.eyes(col, orm, detail, part, pos, PT, T)
    if which == 'Body': even(col, pn == 'Arm', own, pos, np.zeros((N, N), bool))
    hh = gf(h, .7); sob = lambda x: np.stack([-ndimage.sobel(x, 1), ndimage.sobel(x, 0)], -1) / 8; a[..., :2] += sob(hh) * detail[..., None] + sob(up); a /= np.linalg.norm(a, axis=2)[..., None]
    save(a * .5 + .5, f'{stem}_normal.png', cov, nsize); save(col, f'{stem}_basecolor.png', cov, size); save(orm, f'{stem}_orm.png', cov, osize); np.savez_compressed(OUT / f'{stem}_part.npz', part=part.astype('i2'), cov=cov)
    if which != 'Quiver':
        k = pad((np.stack([dye] * 3, -1) * 255).astype('u1'), cov)[..., 0]; write_mask([np.asarray(Image.fromarray(k).resize((1024, 1024), Image.BOX), float) / 255], OUT / f'{stem}_region_mask.png', 1024); RAW[which] = luminance(np.clip(col, 0, 1)[(dye > .9) & own & ~np.isin(pn, ('Vest.lining', 'Bandanna.lining'))])
    for n in np.unique(pn): m = (pn == n) & cov; c = np.clip(col[m], 0, 1); mx = c.max(1); print(f'{which} {n:14s} luma {(c @ L).mean():.3f} sd {255 * (c @ L).std():.1f} sat {np.mean((mx - c.min(1)) / np.maximum(mx, .01)):.3f} rough {orm[m][:, 1].mean():.2f} rgb {(255 * np.median(c, 0)).round()}')
def ramps():
    """tiers: the paint's brightness finds its place in the native ramp (teal, purple and red entry of the same palette index)"""
    NR = json.loads((P / 'scripts/native_ramp.json').read_text()); y = np.array(NR['luma']); D = T['dye']; ms = []
    for w in ('Body', 'Head'):
        x = RAW[w]; lo, hi = np.percentile(x, [.5, 99.5]); med = np.median(x); u = (np.linspace(lo, hi, 16) / med) ** (1 / 2.2); at = np.clip(D['mid'] + D['spread'] * (u - 1), y[0], y[-1]); mat, stem = MATS[w][:2]
        ms.append(dict(base=mat, prefix=mat, mask=f'{stem}_region_mask.png', ramps={f'm416_{v}': [dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(lin(np.stack([np.interp(at, y, np.array(NR[v])[:, c]) for c in range(3)], -1) / 255 * D['gain'][v]).clip(0, 1), 6).tolist())] for v in 'abc'})); print('dye', w, lo, med, hi, 'native', at.round(3))
    json.dump(dict(variants=['m416_a', 'm416_b', 'm416_c'], materials=ms), open(OUT / 'ramps.json', 'w'))
if __name__ == '__main__':
    todo = sys.argv[1:] or ['Body', 'Head', 'Quiver']; [main(w) for w in todo if w != 'ramps']
    for w, x in RAW.items(): np.save(OUT / f'raw_{w}.npy', x)
    for w in ('Body', 'Head'):
        if w not in RAW and (OUT / f'raw_{w}.npy').exists(): RAW[w] = np.load(OUT / f'raw_{w}.npy')
    if len(RAW) == 2: ramps()
    print('MAPS')
