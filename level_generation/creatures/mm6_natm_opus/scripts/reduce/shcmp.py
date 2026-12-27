"""shcmp.py <char> <level> <px> <sheet.png> <ref tag> <tag>...: pictures with shadows, colour level the same: difference over the whole picture part (ground and figure) in 0..255; sheet reference | each | difference x4"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chars import CH
char, l, px, out, ref, *tags = sys.argv[1:]; D = Path(CH[char]['dir']) / 'work/reduce/film'; L = lambda t, v: np.asarray(Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB')).astype(float); V = [v for v in CH[char]['views'] if (D / ref / f'{v}_{px}_L{l}.png').exists()]; rows = []
for v in V:
    a = L(ref, v); r = [a]; s = []
    for t in tags: b = L(t, v); d = np.abs(a - b).mean(2); s.append('%s: pixels over 8: %.2f%% over 30: %.2f%%' % (t, 100 * (d > 8).mean(), 100 * (d > 30).mean())); r += [b, np.clip(np.repeat(d[..., None], 3, 2) * 4, 0, 255)]
    print(v, '; '.join(s)); rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows).astype('u1')).save(out); print(out, tags)
