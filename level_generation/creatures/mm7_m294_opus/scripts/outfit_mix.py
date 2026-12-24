"""outfit_mix.py <painted maps> <out folder>: the final outfit (user, 24 Dec 2026): the installed maps (work/maps), and from the painted ones only the texels of leggings, boots and jewel. Everything else stays byte for byte, the region mask,
the ramps and the glow mask whole. Gutters belong to the part of the nearest texel. Prints the proof: how many texels differ, per part."""
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; A = P / 'work/maps'; B, O = (P / x for x in sys.argv[1:3]); O.mkdir(parents=True, exist_ok=True); TAKE = {'m294': ('Leggings', 'Boot'), 'm294_head': ('Jewel.gold', 'Jewel.stone')}
for n in ('m294_region_mask.png', 'ramps.json', 'eye_glow.png'): shutil.copyfile(A / n, O / n)
for stem, take in TAKE.items():
    z = np.load(B / f'{stem}_part.npz'); names = np.array([str(x) for x in z['names']]); fam = np.array([x if x in take else x.split('.')[0] if 'lining' not in x else x for x in names]); part = z['part']; k = np.isin(fam, take)[part]; print(stem, 'taken', sorted(set(names[np.isin(fam, take)])))
    for m in ('basecolor', 'normal', 'orm'):
        a, b = (np.asarray(Image.open(d / f'{stem}_{m}.png').convert('RGB')) for d in (A, B)); s = a.shape[0]; t = part.shape[0] // s; bl = lambda x: x.reshape(s, t, s, t); q = bl(k).any((1, 3)) & ~bl(~k & z['cov']).any((1, 3)); c = np.where(q[..., None], b, a); Image.fromarray(c).save(O / f'{stem}_{m}.png')
        c = np.asarray(Image.open(O / f'{stem}_{m}.png')); d = (c != a).any(2); p_ = part[::t, ::t]; assert not (d & bl(~k & z['cov']).any((1, 3))).any(); print(f'{stem}_{m} {s}: differ {int(d.sum())}, outside the taken parts {int((d & ~q).sum())}; by part', {str(n): int((d & (fam[p_] == n)).sum()) for n in np.unique(fam[p_][d])})
same = (O / 'm294_region_mask.png').read_bytes() == (A / 'm294_region_mask.png').read_bytes(); print('region mask and ramps identical', same, (O / 'ramps.json').read_bytes() == (A / 'ramps.json').read_bytes())
