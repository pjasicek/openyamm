"""Donor clips straight from the library GLBs at 30 fps as world matrices in Blender axes (z up, facing -y), without Blender -> work/claude/donors/<key>.npz
(R, p, names, t). work/claude/donors.txt says which key is which clip ("key|glb under anim_library|clip"; names stay out of git). Keys on the command line: only those."""
import sys, numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts'))
from fk import G
ROOT = P.parents[2] / 'anim_library'; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); (P / 'work/claude/donors').mkdir(exist_ok=True); gs = {}
for l in (P / 'work/claude/donors.txt').read_text().splitlines():
    if not l.strip(): continue
    key, path, clip = l.split('|')
    if sys.argv[1:] and key not in sys.argv[1:]: continue
    g = gs.setdefault(path, G('', ROOT / path)); t, W = g.world(clip); js = [n for n in W if n]; M = np.stack([W[n] for n in js], 1); tq = np.linspace(0, t[-1], round((t[-1] - t[0]) * 30) + 1); i = np.clip(np.searchsorted(t, tq) - 1, 0, len(t) - 2); a = ((tq - t[i]) / (t[i + 1] - t[i]))[:, None, None, None]; M = M[i] * (1 - a) + M[i + 1] * a
    U, _, V = np.linalg.svd(M[..., :3, :3]); np.savez_compressed(P / f'work/claude/donors/{key}.npz', R=C @ (U @ V), p=M[..., :3, 3] @ C.T, names=np.array(js), t=tq); print(key, round(t[-1], 2), end='; ')
