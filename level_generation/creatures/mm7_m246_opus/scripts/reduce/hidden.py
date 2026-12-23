"""Which triangles are never drawn in any clip (front faces, 26 directions, every 3rd frame, on the present rig and clips: work/reduce/hidden.npz)? Prints them per part; for Skin per region."""
import sys; sys.path.insert(0, __file__.rsplit('/', 2)[0]); from geo import *
c = np.load(P / 'work/clips.npz'); S = 700; size = 2.6; seen = np.zeros(len(T), int); G = [(a, e) for e in (-35, 5, 40) for a in range(0, 360, 45)] + [(0, 80), (0, -80)]
from concurrent.futures import ThreadPoolExecutor
def one(job):
    k, f = job; b, s = skin(c[k + '|R'][f], c[k + '|p'][f]); fn = np.cross(b[T[:, 1]] - b[T[:, 0]], b[T[:, 2]] - b[T[:, 0]]); at = (b.min(0) + b.max(0)) / 2; o = np.zeros(len(T), int)
    for az, el in G:
        z, e = np.radians(az), np.radians(el); d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); r = np.array([np.cos(z), np.sin(z), 0]); u = np.cross(r, d); fr = np.flatnonzero(fn @ d > 0); q = b - at; sc = F32(np.c_[S / 2 + q @ r * S / size, S / 2 - q @ u * S / size, -(q @ d)]); img = np.zeros((S, S, 3), 'f4'); img[:] = -1; zb = np.full((S, S), 1e9, 'f4'); ids = np.arange(len(fr)); L.raster(sc, F32(np.zeros_like(b)), I32(T[fr]), F32(np.c_[ids & 255, ids >> 8, ids * 0] / .30), len(fr), img, zb, S, S); m = zb < 1e8; i = np.rint(img[..., 0][m]).astype(int) + 256 * np.rint(img[..., 1][m]).astype(int); np.add.at(o, fr[i], 1)
    return o
jobs = [(k, f) for k in sorted({x.split('|')[0] for x in c.files}) if k != 'Dead' for f in range(0, len(c[k + '|R']), 3)]
with ThreadPoolExecutor(6) as ex: seen = sum(ex.map(one, jobs))
hid = seen < 3; np.savez(P / 'work/reduce/hidden.npz', seen=seen); q, n = np.unique(PF[hid], return_counts=True); print('never drawn', int(hid.sum()), dict(zip(q.tolist(), n.tolist())))
m = PF == 'Skin'; ce = V[T].mean(1); r = np.where(ce[:, 0] < -.55, 'hand', np.where(ce[:, 0] < -.2, 'arm', np.where(ce[:, 2] > 1.62, 'head', np.where(ce[:, 2] > 1.5, 'neck 1.50-1.62', np.where(ce[:, 2] > 1.4, 'chest 1.4-1.5', 'chest <1.4')))))
for x in sorted(set(r[m])): print(x, 'all', int((m & (r == x)).sum()), 'hidden', int((m & hid & (r == x)).sum()))
