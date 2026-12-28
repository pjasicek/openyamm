"""Limb widths, sprite against mine at the same scale (1 px = 8.558 mm): runs of the outline per height: runs.py [clip:time]. Prints, per view, height in % and in px, the runs [left..right] = width in px."""
import sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m270/native'; ct = sys.argv[1] if len(sys.argv) > 1 else 'Standing:0'; k = 4; PXM = 1.703 / 199; H = 220; size = H * PXM; CX = {0: 128.3, 1: 128.3, 2: 127.2, 4: 128.0}
V = [(0, '0/0', 'front'), (2, '-90/0', 'side, his left'), (4, '180/0', 'back')]; o = P / 'work/tmp/runs.png'; subprocess.run([sys.executable, str(P / 'scripts/strip.py'), str(o), *[f'{ct}:{v}:0,0,{size / 2 - 5 * PXM}:{size}' for _, v, _ in V], f'res={H * k}', 'cols=3'], check=True, stdout=subprocess.DEVNULL); M = np.array(Image.open(o).convert('RGB')).astype(int)
def runs(r, s): e = np.flatnonzero(np.diff(np.r_[0, r.astype(int), 0])); return ' '.join(f'[{a / s - H / 2:5.1f}..{b / s - H / 2:5.1f}]={(b - a) / s:4.1f}' for a, b in zip(e[::2], e[1::2]) if (b - a) / s >= .7)
for j, (i, _, nm) in enumerate(V):
    a = np.array(Image.open(N / f'm270sa{i}.png').convert('RGBA'))[..., 3] > 0; bot = np.nonzero(a.any(1))[0][-1] + 1; x0 = int(round(CX[i] - H / 2)); m = np.abs(M[:H * k, j * H * k:(j + 1) * H * k] - [107, 112, 117]).max(2) > 6; print(f'== {nm}')
    for z in (196, 190, 184, 178, 172, 166, 160, 154, 148, 142, 136, 130, 124, 118, 112, 106, 100, 94, 88, 80, 70, 55, 40, 25, 12, 5): q = a[bot - z] if 0 <= bot - z else a[0] * 0; q = np.pad(q, (0, 300))[x0:x0 + H]; print(f'{z:4d} {z / 1.99:5.1f}%  sprite {runs(q, 1)}\n             mine   {runs(m[int((H - 5 - z + .5) * k)], k)}')
