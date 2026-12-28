"""Native bitmap beside my mesh at equal scale (1 px = 8.558 mm): beside.py <out> [frame letter+index s a] [clip:time] scale= ; five views, and the outlines laid over each other."""
import sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m270/native'; out = sys.argv[1]; fr = sys.argv[2] if len(sys.argv) > 2 else 'sa'; ct = sys.argv[3] if len(sys.argv) > 3 else 'Standing:0'; k = 4; PXM = 1.703 / 199; H = 220; views = [(0, '0/0'), (1, '-45/0'), (2, '-90/0'), (3, '-135/0'), (4, '180/0')]; size = H * PXM; rows = []
o = P / f'work/tmp/bes_{Path(out).stem}.png'; subprocess.run([sys.executable, str(P / 'scripts/strip.py'), str(o), *[f'{ct}:{v}:0,0,{size / 2 - 5 * PXM}:{size}' for _, v in views], f'res={H * k}', 'cols=5'], check=True, stdout=subprocess.DEVNULL); M = Image.open(o).convert('RGB'); top, low = [], []; CX = {0: 128.3, 1: 128.3, 2: 127.2, 3: 128.3, 4: 128.0}
for j, (i, v) in enumerate(views):
    a = np.array(Image.open(N / f'm270{fr}{i}.png').convert('RGBA')); m = a[..., 3] > 0; bot = np.nonzero(m.any(1))[0][-1] + 1 if fr == 'sa' else 256; q = np.full((H, H, 3), 107, 'u1'); x0 = int(round(CX[i] - H / 2))
    for y in range(H):
        s = bot + 5 - H + y
        if 0 <= s < a.shape[0]: r = a[s, max(x0, 0):x0 + H]; mm = r[:, 3] > 0; q[y, :len(r)][mm] = (255 * (r[mm, :3] / 255.) ** (1 / 1.35)).astype('u1')
    S = Image.fromarray(q).resize((H * k, H * k), 0); me = M.crop((j * H * k, 0, (j + 1) * H * k, H * k)); mm = np.abs(np.array(me).astype(int) - [107, 112, 117]).max(2) > 6; from scipy.ndimage import binary_erosion; ed = mm & ~binary_erosion(mm, iterations=2); t = np.array(S); t[ed] = (0, 255, 255); top += [np.array(S), np.array(me)]; low.append(t)
w = 640; T = [np.array(Image.fromarray(x).resize((w, w), 1)) for x in top]; L = [np.array(Image.fromarray(x).resize((w, w), 1)) for x in low]; g = np.concatenate([np.concatenate(T[:4], 1), np.concatenate(T[4:8], 1), np.concatenate(T[8:] + L[:2], 1), np.concatenate(L[2:] + [np.zeros_like(L[0])], 1)]); Image.fromarray(g).save(out); print(out)
