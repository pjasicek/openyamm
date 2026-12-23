"""Texel density per part (px/cm), atlas use, overlaps: uv_check.py -> work/tmp/uv_<set>.png"""
from geo import *
from PIL import Image, ImageDraw
g = np.load(P / 'work/final.npz'); PT = np.array([str(x) for x in g['parts']]); fk = {tuple(x): s for x, s in zip(g['f'].tolist(), g['stripe'])}
for w, S in (('Body', 2048), ('Head', 1024)):
    q = np.load(P / f'work/geo_{w}.npz'); f, uv = q['f'], q['uv'] * S; x = g['v'][f]; a3 = np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) / 2; d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; s_ = (d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2; a2 = np.abs(s_); n = PT[g['part'][f[:, 0]]]; n = np.array([('Stripe' if fk[tuple(t)] else k if k == 'Jacket.lining' else k.split('.')[0]) for t, k in zip(f.tolist(), n)])
    cnt = np.zeros((S, S), int)
    for t in uv: im = Image.new('1', (S, S)) if 0 else None
    print(w, 'use', round(a2.sum() / S ** 2, 3), 'turned charts', (s_ < 0).sum(), 'uv range', uv.min().round(1), uv.max().round(1))
    for k in sorted(set(n)): m = n == k; d = np.sqrt(a2[m] / np.maximum(a3[m], 1e-12)) / 100; print(f'   {k:14s} {np.sqrt(a2[m].sum() / a3[m].sum()) / 100:5.1f} px/cm   10 % {np.percentile(d, 10):5.1f}  90 % {np.percentile(d, 90):5.1f}  share {a2[m].sum() / a2.sum():.2f}')
    im = Image.new('RGB', (S, S), (20, 20, 20)); dr = ImageDraw.Draw(im); rng = np.random.default_rng(3); col = {k: tuple(rng.integers(90, 255, 3).tolist()) for k in sorted(set(n))}; [dr.polygon([(a, S - b) for a, b in t], fill=col[k], outline=(0, 0, 0)) for t, k in zip(uv.tolist(), n)]; im.resize((1024, 1024)).save(P / f'work/tmp/uv_{w}.png')
