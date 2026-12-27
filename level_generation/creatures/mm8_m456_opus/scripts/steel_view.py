"""steel_view.py out.png <settings.json> [strength ...]: the choice picture in seconds, without Blender and without touching the maps. sprite | today's paint | one column per strength, front, three-quarter, back, green; below, the middle strength in blue and crimson.
Texels are drawn as points on the frozen stand with a plain soft light (LIT=0: the bare paint). Needs work/steel4/inputs.npz (what compose.py hands to steel()) and work/steel4/today/."""
import json, os, sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
from scipy import ndimage
import raster, silver
from steel_measure import load
P = Path(__file__).resolve().parents[1]; W = P / 'work/steel4'; D = W / 'today'; N = 2048; S = int(os.environ.get('PPM', 470)); LIT = os.environ.get('LIT', '1') == '1'; L = np.array([.2126, .7152, .0722]); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055)
def noise3(p, mm, seed):
    r = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=(64, 64, 64)), .8, mode='wrap'); r /= r.std() * 1.6; return np.clip(ndimage.map_coordinates(r, (p / (mm / 1000)).T % 64, order=1, mode='grid-wrap'), -1.2, 1.2)
K = json.loads(Path(sys.argv[2]).read_text()); KS = [float(x) for x in sys.argv[3:]] or [K['strength']]; HUE = json.loads((P / 'scripts/tune.json').read_text())['silver']['hue']
q = np.load(W / 'inputs.npz'); cache = W / 'fine.npy'; own, pl = q['own'], q['pl']; k = own[pl]; X, Nn, fam, ao, col = q['pos'][k], q['nor'][k], q['fam'][k], q['ao'][k], q['col'][k]
if not cache.exists(): l = col @ L; np.save(cache, np.clip(l / np.maximum(silver.soft(X, l[:, None], np.ones(len(X), bool), .010)[:, 0], .03), .6, 1.5))
fine = np.load(cache); t, w, line, _, hol = silver.silver(X, Nn, fam, np.ones(len(X), bool), ao, noise3, K)
t = silver.painted(t, line, ao, fine, hol, K); v = np.interp(t, [0, .18, .31, .63, 1], range(5)); grey = np.stack([np.interp(v, range(5), [h[c] for h in HUE]) for c in range(3)], 1)
def paint(tier, s): c = silver.sheen(t, tier, {**K, 'strength': s}, grey); return np.clip((grey * (1 - w[:, None]) + c * w[:, None]) * t[:, None], 0, 1)
if os.environ.get('NUMBERS'):
    for tier, st in [(t_, s_) for t_ in "abc" for s_ in KS]:
        c = paint(tier, st); sa = (c.max(1) - c.min(1)) / c.max(1); lu = c @ L * 255; m = w > .5; print(tier, st, 'sheen texels share %.2f, luma p5 50 95 %s, saturation median %.2f p90 %.2f max %.2f' % (m.mean(), np.percentile(lu[m], [5, 50, 95]).round().tolist(), np.median(sa[m]), np.percentile(sa[m], 90), sa[m].max()))
    for f in np.unique(fam): m = fam == f; print(f, 'luma p5 25 50 75 95', np.percentile(t[m] * 255, [5, 25, 50, 75, 95]).round().tolist(), 'sheen share %.2f' % (w[m] > .3).mean())
PT = W / 'points.npz'
if not PT.exists(): R = {w_: raster.load(w_, N) for w_ in ('Body', 'Head')}; ow = {w_: R[w_]['part'] >= 0 for w_ in R}; np.savez(PT, PX=np.concatenate([R[w_]['pos'][ow[w_]] for w_ in R]), PN=np.concatenate([R[w_]['nor'][ow[w_]] for w_ in R]), Body=ow['Body'], Head=ow['Head'])
R = np.load(PT); PX, PN, ow = R['PX'], R['PN'], {'Body': R['Body'], 'Head': R['Head']}
head = np.asarray(Image.open(D / 'm456_head_basecolor.png').convert('RGB').resize((N, N))) / 255.
base = {t_: np.asarray(Image.open(D / f'tier_m456_dragon_hunter_{t_}.png').convert('RGB')) / 255. for t_ in 'abc'}; steel = pl & own
def figure(tier, s=None):
    b = base[tier]
    if s is not None: b = b.copy(); b[steel] = paint(tier, s)
    return np.concatenate([b[ow['Body']], head[ow['Head']]])
def view(c, az, back=(98, 101, 110)):
    a = np.radians(az); r, f = np.array([np.cos(a), np.sin(a), 0]), np.array([np.sin(a), -np.cos(a), 0]); k = PN @ f > .02; H, B = int(1.98 * S), int(1.02 * S); u = ((PX[k] @ r + .51) * S).astype(int); v_ = ((1.95 - PX[k][:, 2]) * S).astype(int); d = PX[k] @ f; ok = (u >= 0) & (u < B) & (v_ >= 0) & (v_ < H); o = np.argsort(d); o = o[ok[o]]; cc = c[k]
    if LIT: key = f * .75 - r * .45 + np.array([0, 0, .62]); key /= np.linalg.norm(key); n = PN[k]; e = .62 + .16 * n[:, 2] + .62 * np.maximum(n @ key, 0); cc = np.clip(enc(lin(cc) * e[:, None]), 0, 1)
    im = np.full((H, B, 3), np.nan); im[v_[o], u[o]] = cc[o] * 255; hole = np.isnan(im[..., 0]); near = ndimage.binary_closing(~hole, iterations=2) & hole; ix = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True); im[near] = im[ix[0][near], ix[1][near]]; im[np.isnan(im[..., 0])] = back; return im
def sprite(i, v, H, back=(98, 101, 110)):
    a = load(v)[i]; al = a[..., 3] > 0; ys, xs = np.where(al); a = np.where(al[..., None], a[..., :3], back)[max(ys.min() - 2, 0):ys.max() + 3, xs.min():xs.max() + 1]; m = Image.fromarray(a.clip(0, 255).astype('u1')); h = int(H * .965); m = m.resize((int(m.width * h / m.height), h), Image.LANCZOS); al_ = al[max(ys.min() - 2, 0):ys.max() + 3, xs.min():xs.max() + 1]; cx = int(np.where(al_[-40:-4])[1].mean() * h / al_.shape[0]); B = int(1.02 * S); o = Image.new('RGB', (B, H), back); o.paste(m, (B // 2 - cx, H - h)); return np.asarray(o).astype(float)
if __name__ == '__main__':
    H = int(1.98 * S); rows = []; AZ = [(0, 'na0'), (-40, 'na1'), (180, 'na4')]; mid = KS[len(KS) // 2]; tiers = [('a', KS)] + ([('b', [mid]), ('c', [mid])] if len(KS) > 1 else [])
    for tier, ks in tiers:
        cs = [(None, 'today')] + [(s, f'{i + 1}' if len(ks) > 1 else 'version 2') for i, s in enumerate(ks)]; fig = [(figure(tier, s), n) for s, n in cs]
        if tier == 'a' or len(KS) == 1:
            for az, v in AZ: rows.append([(sprite('abc'.index(tier), v, H), 'sprite')] + [(view(c, az), n) for c, n in fig])
        else: rows.append(sum([[(sprite('abc'.index(tier), v, H), 'sprite'), (view(fig[1][0], az), fig[1][1])] for az, v in AZ], []))
    w_ = max(sum(c.shape[1] + 4 for c, _ in r) for r in rows); out = Image.new('RGB', (w_, len(rows) * (H + 4)), (40, 40, 44)); dr = ImageDraw.Draw(out)
    for j, r in enumerate(rows):
        x = 0
        for c, n in r: out.paste(Image.fromarray(c.clip(0, 255).astype('u1')), (x, j * (H + 4))); dr.text((x + 8, j * (H + 4) + 6), n, fill=(255, 235, 120), font_size=22); x += c.shape[1] + 4
    out.save(sys.argv[1]); print(sys.argv[1], out.size)
