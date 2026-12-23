"""dmap.py <char> <level> <out.png> <tag>...: for each tag |level - level above| as a heat map (x3), front, side, back, run"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, l, out, *tags = sys.argv[1:]; l = int(l); D = Path(CH[char]['dir']) / 'work/reduce/film'; px = {1: 550, 2: 220, 3: 88}[l]; Z = {1: 1, 2: 2, 3: 5}[l]; L = lambda t, v, k: np.asarray(Image.open(D / t / f'{v}_{px}_L{k}.png').convert('RGB')).astype(float); rows = []
for t in tags:
    r = []
    for v in ('sf', 'ss', 'sb', 'rn'): d = np.abs(L(t, v, l) - L(t, v, l - 1)).mean(2); c = d.shape[0] // 2; d = d[:, c - c * 5 // 8:c + c * 5 // 8]; r.append(np.repeat(np.repeat(np.clip(d * 3, 0, 255), Z, 0), Z, 1))
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows).astype('u1')).save(out)
