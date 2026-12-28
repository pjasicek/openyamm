"""ramps.py: the nine looks. The sprite recolours one set of palette entries for the cloth and one for the hair. Their order from dark to light in the green look gives a curve t; the painted brightness x is laid on that curve so that
the green look gives the painting back, and the same t read in another palette gives its colour. Writes work/tex/maps/ramps.json: look -> [cloth, hair], 16 linear stops over the painted range."""
import json, os, sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(D), str(D.parent), str(Path(__file__).resolve().parent)]
from palettes import swatches, looks, linear
from native import index
W = Path(__file__).resolve().parents[3] / 'work/tex/maps'; L = np.array([.2126, .7152, .0722]); K = json.loads((Path(__file__).with_name('ramps_tune.json')).read_text())
pal = np.stack([swatches[p] for p in swatches]).astype(float); base = swatches[58].astype(float); ch = (np.abs(pal - pal[3]).max(2) > 6).sum(0); used = np.zeros(256)
for i in range(5): k, m = index(i); used += np.bincount(k[m], minlength=256)
blue = pal[1]; hair = (ch >= 3) & (blue[:, 0] > blue[:, 2] * 1.15) & (used > 0); lit = pal[1][:, 2] - pal[1][:, 0]; green = (ch >= 3) & ~hair & (base[:, 1] > base[:, 2] * 1.6) & (lit > 0) & (used > 0)      # lit cloth only: the entries of the bluish shadow side are the sprite's light, not the cloth
print('hair entries', np.flatnonzero(hair).tolist(), 'cloth entries', np.flatnonzero(green).tolist()); out = {}; img = np.concatenate([np.load(W / f'lum_{w}.npz')[r] for w in ('Body', 'Head') for r in ()] or [np.zeros((0, 3))])
def curve(sel):
    """per palette: colour along t 0..1, entries in the order of the green look's brightness, smoothed by their number of pixels"""
    i = np.flatnonzero(sel); i = i[np.argsort(linear(base[i]) @ L)]; w = used[i]; q = (np.cumsum(w) - w / 2) / w.sum(); t = np.linspace(0, 1, 33); g = np.exp(-((t[:, None] - q) / .05) ** 2) * w; g /= g.sum(1)[:, None]; return t, {p: g @ linear(swatches[p][i].astype(float)) for p in swatches}
for r, (sel, which) in dict(cloth=(green, ('Body',)), hair=(hair, ('Head',))).items():
    c = linear(np.concatenate([np.load(W / f'lum_{w}.npz')[r] for w in which]) * 255); x = c @ L; lo, med, hi = np.percentile(x, [.5, 50, 99.5]); t, C = curve(sel); b = np.maximum.accumulate(C[58] @ L); xs = np.linspace(lo, hi, 16); anchor = np.interp(K[r]['middle'], t, b); y = xs / med * anchor; tt = np.interp(y, b + np.arange(33) * 1e-9, t); over = np.maximum(y / b[-1], 1); under = np.minimum(y / b[0], 1)
    for n, p in zip(looks, swatches):
        o = np.stack([np.interp(tt, t, C[p][:, j]) for j in range(3)], 1); l = o @ L; m = np.interp(K[r]['middle'], t, C[p] @ L); g = K[r]['gain'].get(n, K[r]['gain']['all']); o = o * (over ** K[r]['top'] * under)[:, None]
        keep = K[r].get('own', {}).get(n, K[r]['own']['all']); own = xs / med * m; o = o * (1 - keep + keep * own / np.maximum(o @ L, 1e-6))[:, None] * g      # part of the paint's own contrast where the palette is flat
        hue = K[r].get('hue', 0); l_ = o @ L; ref = np.array([np.interp(K[r]['middle'], t, C[p][:, j]) for j in range(3)]); o = (1 - hue) * o + hue * l_[:, None] * ref / (ref @ L)      # the sprite's few brightest entries are its light, nearly white: the hair keeps its own hue there
        o = np.where(o > .72, .72 + (o - .72) * .35, o); out.setdefault(n, []).append(dict(range=[round(float(lo), 6), round(float(hi), 6)], colors=np.round(np.clip(o, 0, 1), 6).tolist()))
    print(r, 'range', lo.round(4), med.round(4), hi.round(4)); enc = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 0) ** (1 / 2.4) - .055) * 255
    for n, p in zip(looks, swatches): print('  ', n, p, 'middle', [int(np.interp(med, xs, enc(np.array(out[n][-1]['colors']))[:, j])) for j in range(3)], 'sprite middle', [int(np.interp(K[r]['middle'], t, enc(C[p])[:, j])) for j in range(3)], 'dark, light', enc(np.array(out[n][-1]['colors'])[[1, 14]]).round().astype(int).tolist())
(W / 'ramps.json').write_text(json.dumps(out))
