"""dark_parts.py: per part of LOD0 the paint (brightest channel of the base colour, 0-255; mail through tier A's ramp is not applied) and the gloss strength (orm red, NOT occlusion), weighted by area: median, darkest 5 %, share below 32, area share below 16; only parts with a dark share over 5 % or occlusion under .3"""
import json; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[2]; import sys; M = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/maps'          # dark_parts.py [maps dir]
for g, st in (('Body', 'm270'), ('Head', 'm270_head'), ('Staff', 'm270_staff')):
    z = np.load(P / f'work/frozen/geo_{g}.npz'); pn = np.array([str(x) for x in z['parts']])[z['part']]; b = np.asarray(Image.open(M / f'{st}_basecolor.png').convert('RGB')).max(2); o = np.asarray(Image.open(M / f'{st}_orm.png').convert('RGB'))[..., 0] / 255; t = z['v'][z['f']]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); rng = np.random.default_rng(0); k = rng.choice(len(a), 400000, p=a / a.sum()); w = rng.dirichlet((1, 1, 1), len(k)); uv = np.einsum('nk,nkc->nc', w, z['uv'][k])
    take = lambda m: m[np.clip(((1 - uv[:, 1]) * m.shape[0]).astype(int), 0, m.shape[0] - 1), np.clip((uv[:, 0] * m.shape[1]).astype(int), 0, m.shape[1] - 1)]; c, q = take(b), take(o); p = pn[k]
    print(g, f'all: below 32 {np.mean(c < 32) * 100:.1f} %, below 16 {np.mean(c < 16) * 100:.1f} %')
    for n in np.unique(p):
        s = p == n; d = np.mean(c[s] < 32)
        if d > .05 or np.median(q[s]) < .3: print(f'  {n:20s} {s.mean() * 100:5.1f} % of the surface | paint median {np.median(c[s]):4.0f}, darkest 5 % {np.percentile(c[s], 5):3.0f}, below 32: {d * 100:3.0f} % | gloss median {np.median(q[s]):.2f}, lowest 5 % {np.percentile(q[s], 5):.2f}')
