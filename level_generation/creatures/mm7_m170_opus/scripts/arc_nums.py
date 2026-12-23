"""Speed of the working hand per frame and where it is at the blow: arc_nums.py"""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; c = np.load(P / 'work/clips.npz'); N = [str(x) for x in np.load(P / 'work/rig.npz')['names']]
for k, s, b in (('Attack', 'R', .6), ('Shoot', 'L', .633), ('Cast', 'R', .833), ('Cast', 'L', .833)):
    h = N.index(f'B_{s}_Hand'); R, p = c[k + '|R'][:, h], c[k + '|p'][:, h]; q = p + R @ np.array([-.075, 0, .02]); v = np.diff(q, axis=0) * 30; sp = np.linalg.norm(v, axis=1); f = round(b * 30); i = int(sp.argmax()); u = v / np.maximum(sp, 1e-6)[:, None]; turn = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1)))
    print(k, s, 'blow frame', f, 'palm at', q[f].round(2), 'palm looks', R[f][:, 2].round(2), 'fingers', (-R[f][:, 0]).round(2), 'speed peak', round(float(sp.max()), 1), 'in step', i, '-', i + 1); print('   speed', sp[max(0, f - 9):f + 7].round(1).tolist(), 'from frame', max(0, f - 9)); print('   turn of the path, deg per frame', turn[max(0, f - 9):f + 6].round().astype(int).tolist())
