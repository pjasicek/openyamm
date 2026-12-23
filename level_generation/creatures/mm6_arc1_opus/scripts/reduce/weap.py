"""weap.py <char> <out.png> <level> <crop view:cx:cy:half ...> -- <tag>...: the held weapon cut out of the films, enlarged, one row per view"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
i = sys.argv.index('--'); char, out, l, *cr = sys.argv[1:i]; tags = sys.argv[i + 1:]; D = Path(CH[char]['dir']) / 'work/reduce/film'; px = {'0': 1000, '1': 550, '2': 220, '3': 88}[l]; rows = []; base = None
for c in cr:
    v, x, y, h = c.split(':'); x, y, h = (float(q) for q in (x, y, h)); r = []; ref = None
    for t in tags:
        a = Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB'); s = a.width; b = a.crop([round(q) for q in ((x - h) * s, (y - h) * s, (x + h) * s, (y + h) * s)]); z = np.asarray(b).astype(float); ref = z if ref is None else ref; print(v, t, 'mean %.2f p99 %.1f' % (abs(z - ref).mean(), np.percentile(abs(z - ref).mean(2), 99))); r += [np.asarray(b.resize((420, 420), Image.LANCZOS))]
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows)).save(out)
