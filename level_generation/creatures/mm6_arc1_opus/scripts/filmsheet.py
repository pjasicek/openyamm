"""Contact sheet of lodfilm.sh: filmsheet.py <name> <out.png> [clip+lod ...]: per film six frames, each cropped round the three figures."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; n, out = sys.argv[1:3]; rows = []
for q in sys.argv[3:]:
    f = sorted((P / f'review/ingame/{n}_{q}').glob('clip_*.png')); f = [f[int(i * (len(f) - 1) / 5)] for i in range(6)]; r = Image.new('RGB', (3 * 1000, 2 * 560))
    for i, x in enumerate(f): a = Image.open(x).convert('RGB'); w, h = a.size; r.paste(a.crop((int(w * .15), int(h * .15), int(w * .85), int(h * .95))).resize((1000, 560), 3), (i % 3 * 1000, i // 3 * 560))
    rows.append(r)
o = Image.new('RGB', (3000, 1120 * len(rows))); [o.paste(r, (0, 1120 * i)) for i, r in enumerate(rows)]; o.save(out); print(out, o.size)
