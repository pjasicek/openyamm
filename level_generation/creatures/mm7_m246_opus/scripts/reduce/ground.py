"""ground.py <config.json> <film tag> <shots.json>: ground shadow, old against new: numbers below the horizon and one sheet per level (old left, new right)."""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__import__('os').environ.get('REDUCE_PROJECT', Path(__file__).resolve().parents[2])); cfg = json.loads(Path(sys.argv[1]).read_text()); F = P / 'work/reduce/film' / sys.argv[2]; S = json.loads(Path(sys.argv[3]).read_text()); by = {}
for s in S:
    n, l = s['name'], s.get('lod', 0); a, b = [Image.open(F / f'{x}_{n}.png').convert('RGB') for x in s['labels']]; A, B = [np.asarray(i).astype(int) for i in (a, b)]; D = np.abs(A - B).mean(-1); g = D[760:, 450:1150]
    print(n, 'floor in front of the feet: mean', round(float(g.mean()), 3), 'over 15:', int((g > 15).sum()), 'over 30:', int((g > 30).sum())); by.setdefault(l, []).append([i.crop((500, 330, 1100, 900)) for i in (a, b)])
for l, r in by.items():
    o = Image.new('RGB', (4 * 1210, -(-len(r) // 4) * 576))
    for k, (a, b) in enumerate(r): o.paste(a, (k % 4 * 1210, k // 4 * 576)); o.paste(b, (k % 4 * 1210 + 600, k // 4 * 576))
    o.save(F / f'ground_{l}.png')
