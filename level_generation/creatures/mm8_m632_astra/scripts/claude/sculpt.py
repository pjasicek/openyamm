"""The detailed mesh for the normal bake, whole figure, on the same pieces as the game mesh: sculpt.py [pictures dir]
New pieces bring their own fine grids (gear.py, head.py, flesh.py); what stays of the first model is subdivided here and gets its relief: fine mail (17 mm rings), pleats, leather, metal.
work/claude/sculpt.npz: v, f in bind space (mm), piece index per triangle, names, colours. Every fine point follows the nearest spot of the game mesh, so it can be posed."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose import *
from detail import sub, round_edges, imprint, normalized
from rast import vnorm, portrait
from scipy.spatial import cKDTree
from PIL import Image
import model
from numpy import exp, arctan2, sin, cos
def relief(name, x, y, z, t, h):
    if name in ('Hauberk', 'Scales'):
        # rows of rings follow the girth: a whole number of rings round the body on every row
        th = arctan2(x, y); g = 1330 if name == 'Hauberk' else 1400; return gear.mailrel(th / (2 * pi) * round(g / 17) * 17, z + 5 * sin(3 * th) + 3 * sin(7 * th + 1), 17.) * 1.05 + 1.6 * sin(.021 * x + .034 * z) * sin(.017 * z + 2 * th)
    if name == 'Belt': return .9 * sin(.05 * x + .4 * sin(.09 * z)) * sin(.11 * z) + 1.7 * (exp(-((z - 560) / 4) ** 2) + exp(-((z - 662) / 4) ** 2)) + .5 * sin(.9 * x + .3 * y) * sin(.7 * z)
    return imprint(name, x, y, z, t, h)
def build_detail():
    new = {n for n, *_ in gear.parts()}; G_ = {}; parts = []; cur = [0, len(V)]; gi = 0; gp = gear.parts(); first = len(pieces) - len(gp)
    for q, (name, col, k, v, f, w) in enumerate(pieces):
        prop = int(k == 'Bow'); i = cur[prop]; cur[prop] += len(v)
        if q >= first: hv, hf = a(gp[q - first][5], float), a(gp[q - first][6]); parts.append((name, col, prop, i, v, f, hv, hf, None)); continue
        nr = max(f[0]) - 1; nr = len(v) if nr < 3 or len(v) % nr else nr; u = np.arange(len(v)) % nr * (2 * pi / nr); h = (np.arange(len(v)) // nr) / max(1, len(v) // nr - 1)
        o = np.zeros(3) if prop else offset[k]; data = np.hstack([np.c_[np.cos(u), np.sin(u), h], v + o, vnorm(v, f)]); hf = f; ln = np.linalg.norm(v[f[:, 0]] - v[f[:, 1]], axis=1).mean(); fine = 1.5 if name in ('Hauberk', 'Scales') else 4 if name in ('Apron', 'Mantle', 'Belt') else 5
        for _ in range(int(np.clip(np.ceil(np.log2(ln / fine)), 1, 6))): data, hf = sub(data, hf); data = round_edges(data, hf, .47 if name in ('Horn', 'Tail', 'Ring', 'Socket', 'Comb', 'Tie') else .16)
        p = data[:, 3:6] - o; d = relief(name, *(data[:, 3:6] if name in ('Hauberk', 'Scales', 'Belt') else p).T, arctan2(data[:, 1], data[:, 0]), data[:, 2]); parts.append((name, col, prop, i, v + o, f, data[:, 3:6] + normalized(data[:, 6:9]) * a(d)[:, None], hf, None))
    assert cur == [len(V), len(V) + len(bow)]; return parts
def follow(parts):
    """three corners of the game mesh and their shares for every fine point"""
    idx, sh = [], []; bar = a([(i, j, 18 - i - j) for i in range(19) for j in range(19 - i)]) / 18
    for name, col, prop, i, v, f, hv, hf, _ in parts:
        A = v[f]; pts = np.einsum('bk,fkc->fbc', bar, A).reshape(-1, 3); q = cKDTree(pts).query(hv)[1]; t = q // len(bar); idx.append(f[t] + i); sh.append(bar[q % len(bar)])
    return np.vstack(idx), np.vstack(sh)
def posed(m, x, prop, idx, sh):
    trs = a([m[k] @ tr(-b) for k, b in bind.items()]); jj = np.vstack([J, np.zeros((len(bow), 4), int)]); ww = np.vstack([W, np.zeros((len(bow), 4))]); o = np.zeros_like(x)
    for c in range(3):
        for k in range(4): j = jj[idx[:, c], k]; w = sh[:, c] * ww[idx[:, c], k]; o += w[:, None] * (np.einsum('nab,nb->na', trs[j, :3, :3], x) + trs[j, :3, 3])
    o[prop] = x[prop] @ m['Crossbow'][:3, :3].T + m['Crossbow'][:3, 3]; return o
def pack(parts):
    n = np.cumsum([0] + [len(p[6]) for p in parts]); v = np.vstack([p[6] for p in parts]); f = np.vstack([p[7] + n[i] for i, p in enumerate(parts)]); c = np.vstack([np.broadcast_to(a(list(bytes.fromhex(p[1]))) / 255., (len(p[7]), 3)) for p in parts]); pr = np.concatenate([np.full(len(p[6]), bool(p[2])) for p in parts]); ix = np.concatenate([np.full(len(p[7]), i) for i, p in enumerate(parts)]); return v, f, c, pr, ix
if __name__ == '__main__':
    parts = build_detail(); v, f, c, pr, ix = pack(parts); idx, sh = follow(parts); np.savez(P / 'work/claude/sculpt.npz', v=v.astype('f4'), f=f.astype('i4'), part=ix.astype('i2'), names=a([p[0] for p in parts]), cols=a([p[1] for p in parts]), prop=pr, idx=idx.astype('i4'), share=sh.astype('f4')); print('detailed mesh', len(v), 'points', len(f), 'triangles')
