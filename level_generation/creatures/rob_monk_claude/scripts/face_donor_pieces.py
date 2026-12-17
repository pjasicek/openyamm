"""T2R face graft: connected pieces (welded by exact position) of a donor's head-weighted LOD0 triangles, listed and
drawn front / side in colours with numbers.
Usage: face_donor_pieces.py <donor glb> <out png> [head weight threshold 0.5]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, str(Path(__file__).resolve().parent))
import softrender as sr  # noqa: E402
from face_donor_np import load_lod0  # noqa: E402


def pieces(V, T):
    _, weld = np.unique(V.round(6), axis=0, return_inverse=True)
    weld = weld.ravel()
    wt = weld[T]
    n = int(weld.max()) + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)),
                                  directed=False)
    return lab[wt[:, 0]]


if __name__ == '__main__':
    path, out = sys.argv[1], sys.argv[2]
    thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    V, T, UV, hw, img = load_lod0(path)
    ti = np.nonzero((hw[T] > thr).all(1))[0]
    S = T[ti]
    lab = pieces(V, S)
    ids, cnt = np.unique(lab, return_counts=True)
    rng = np.random.default_rng(3)
    col = rng.uniform(0.25, 1.0, (lab.max() + 1, 3))
    for i in ids[np.argsort(-cnt)]:
        P = V[np.unique(S[lab == i])]
        print(f'piece {i}: tris {int((lab == i).sum())} min {P.min(0).round(3)} max {P.max(0).round(3)}')
    P = V[np.unique(S)]
    c = (P.min(0) + P.max(0)) / 2
    span = max(P.max(0) - P.min(0)) * 1.2
    sheet = Image.new('RGB', (1200, 600))
    for k, yaw in enumerate((0, 90)):
        im, _ = sr.render(V, S, yaw, c, span, 600, colour=col[lab])
        tile = Image.fromarray(sr.to_u8(im))
        dr = ImageDraw.Draw(tile)
        R = sr.rot_yaw(yaw)
        for i in ids:
            q = (V[S[lab == i]].reshape(-1, 3).mean(0) - c) @ R.T
            dr.text((300 + q[0] / span * 600, 300 - q[1] / span * 600), str(i), fill=(255, 255, 255))
        sheet.paste(tile, (k * 600, 0))
    sheet.save(out)
    print('wrote', out)
