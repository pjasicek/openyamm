"""slim_back.py: the hidden seat under the skirt is pulled in (up to 30 mm), so it never shows through the cloth. Always from work/frozen into work/ (rig.npz, geo_Body.npz); UVs, weights and the visible legs stay."""
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def move(v, skin):
    x, y, z = v.T; k = skin * ss(.785, .85, z) * ss(1.03, .97, z) * (np.abs(x) < .24); back = ss(.0, .05, y - .02); o = v.copy(); o[:, 1] -= .030 * k * back; side = ss(.10, .16, np.abs(x)); o[:, 0] -= np.sign(x) * .010 * k * side; return o
for f in ('rig.npz', 'geo_Body.npz'):
    d = dict(np.load(P / 'work/frozen' / f, allow_pickle=True)); n = [str(s) for s in np.load(P / 'work/frozen/rig.npz')['parts']]; skin = np.array([s.split('.')[0] == 'Skin' for s in n])[d['part']]; w = move(d['v'], skin.astype(float)); print(f, 'moved', (np.abs(w - d['v']).max(1) > 1e-4).sum(), 'most mm', (np.abs(w - d['v']).max() * 1000).round(1)); d['v'] = w.astype(d['v'].dtype); np.savez(P / 'work/tmp' / f, **d); (P / 'work/tmp' / f).replace(P / 'work' / f)
