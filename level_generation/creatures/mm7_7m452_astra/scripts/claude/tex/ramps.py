"""ramps.py: the nine calibrated colour ramps on the new paint: the same native palette slots per look, laid on the new paint's own range of light. -> work/tex/ramps.json. tune.json "ramps": gain and lift per region."""
from tx import *
from PIL import Image
sys.path.insert(1, str(P / 'scripts')); import rows as RW
lin = lambda v: np.where(v > .04045, ((v + .055) / 1.055) ** 2.4, v / 12.92); srgb = lambda v: np.where(v > .0031308, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055, 12.92 * v); LU = np.array([.2126, .7152, .0722]); TN = json.loads((D / 'tune.json').read_text()).get('ramps', {})
old = json.loads((P / 'textures/7m452_ramps.json').read_text())[:9]; bm = [RW.bitmap(i) for i in range(5)]; bits = np.concatenate([v.ravel() for v in bm]); lock = np.concatenate([v[np.flatnonzero(v.any(1))[0]:][:7].ravel() for v in bm]); out = []
for r in old:
    look = []
    for n, (a, b, part) in enumerate([(201, 255, 'body'), (151, 181, 'body'), (182, 200, 'head')]):
        q = {**dict(gain=1.22, lift=8, lo=.07, mid=.55, hi=.985), **TN.get('default', {}), **TN.get(str(n), {})}; s = lock if n == 2 else bits; c = RW.palette(r['palette'])[s[(s >= a) & (s <= b)]].astype(float); c = c[np.argsort(c @ LU)]; px = np.asarray(Image.open(W / f'maps/{part}_basecolor.png')) / 255.; mk = np.asarray(Image.open(W / f'maps/{part}_region_mask.png').resize(px.shape[1::-1], Image.NEAREST))[:, :, n]; va = np.load(W / f'valid_{part}.npz')['valid']
        lv = lin(px[(mk > 240) & va]) @ LU; lo, hi = np.percentile(lv, [.25, 99.8]); m = np.median(lv); st = np.linspace(lo, hi, 16); x = np.interp(srgb(st), srgb(np.array([lo, m, hi])), [q['lo'], q['mid'], q['hi']]); cs = []
        for h, k in zip(st, x): d = np.arange(len(c)) / len(c) - k; w = np.exp(-(d / .034) ** 2); rgb = np.clip((np.maximum((c * w[:, None]).sum(0) / w.sum() * q['gain'], 14) + q['lift']) * (.82 + .18 * np.sqrt(h / m)), 0, 251); cs.append(lin(rgb / 255.).round(6).tolist())
        look.append(dict(range=[float(lo), float(hi)], colors=cs))
        if r is old[0] or n == 0: print(r['row'], r['skin'], n, 'native middle', np.median(c, 0).round().astype(int).tolist(), 'ours', (srgb(np.array([np.interp(m, st, np.array(cs)[:, j]) for j in range(3)])) * 255).round().astype(int).tolist())
    out.append(dict(r, ramps=look))
(W / 'ramps.json').write_text(json.dumps(out, indent=1)); print('RAMPS')
