"""heat.py <out.png> <level> <tag,...> <shot,...> <zoom>: per shot the level above, then per run the level and its difference from the level above (x2)"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[2]; B = P / 'work/reduce/bench'; out, L, tags, shots, z = sys.argv[1:6]; z = int(z); rows = []
for s in shots.split(','):
    q = s.split('_')[0]; k = int({'1': 341, '2': 136, '3': 55}[L] * (1.5 if q == 'dead' else 1)); cut = lambda f: (lambda i: np.asarray(i.crop((i.width // 2 - k, i.height // 2 - k, i.width // 2 + k, i.height // 2 + k)).convert('RGB')).astype(int))(Image.open(f)); r = []
    for t in tags.split(','):
        u, m = cut(B / t / f'u_{L}_{s}.png'), cut(B / t / f'm_{L}_{s}.png'); r += ([u] if not r else []) + [m, np.repeat(np.abs(u - m).mean(2, keepdims=True) * 2, 3, 2).clip(0, 255)]
    r = np.hstack(r).astype(np.uint8); rows.append(Image.fromarray(r).resize((r.shape[1] * z, r.shape[0] * z), 0))
W = Image.new('RGB', (max(i.width for i in rows), sum(i.height for i in rows))); y = 0
for i in rows: W.paste(i, (0, y)); y += i.height
W.save(out); print(out, W.size)
