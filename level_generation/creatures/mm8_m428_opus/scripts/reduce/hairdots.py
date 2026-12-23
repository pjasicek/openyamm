"""hairdots.py <level> <views, degrees, 180 = from behind> <name=glb> ...: draws every frame (15 a second) of every clip at 2.5 mm a pixel and counts the pixels where something else than hair is in front while hair lies up to 25 mm behind it and most pixels around are hair: dots in the hair. Per clip, the worst picture, and what comes through."""
import ctypes, subprocess, sys, numpy as np; from pathlib import Path; from collections import Counter; from scipy.ndimage import uniform_filter; sys.path.insert(0, str(Path(__file__).resolve().parent)); import hairpoke as hp; P = Path(__file__).resolve().parents[2]
SO = P / 'work/reduce/build/ras.so'; SO.exists() or subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', str(SO), str(Path(__file__).with_name('ras.c')), '-lm'], check=True); R = ctypes.CDLL(str(SO)); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); S = 400.; W = 480
def draw(q, z, F):
    D = np.full((W, W), -9, 'f4'); I = np.full((W, W), -1, 'i4'); t = np.ascontiguousarray(q[F].reshape(-1, 6), float); y = np.ascontiguousarray(z[F], float); R.ras(len(F), pt(t), pt(y), W, W, pt(D), pt(I)); return D, I
def scan(g, k, F, L, views, clips=hp.CL):
    hair = np.char.startswith(L, 'Hair'); H = F[hair]; O = F[~hair]; io = np.flatnonzero(~hair)
    for c in clips:
        for s in np.arange(0, g.end(c) + 1e-6, 1 / 15):
            V = g.verts(k, g.pose(g.frame(c, s))[0]); m = V[np.unique(H)].mean(0)
            for a in views:
                w = np.radians(a); d = np.array([np.sin(w), 0, np.cos(w)]); u = np.array([d[2], 0, -d[0]]); q = np.stack([(V - m) @ u, (V - m)[:, 1]], 1) * S + W / 2; z = V @ d; Dh, Ih = draw(q, z, H); Do, Io = draw(q, z, O); vis = (Ih >= 0) & (Dh >= Do); dot = (Io >= 0) & (Ih >= 0) & (Do > Dh) & (Do < Dh + .025) & (uniform_filter(vis.astype(float), 21) > .6)
                if dot.any(): yield c, round(float(s), 3), a, int(dot.sum()), dot, io[Io[dot]], Ih[dot], (Do - Dh)[dot], (V, q, z)
if __name__ == '__main__':
    views = [float(x) for x in sys.argv[2].split(',')]
    for x in sys.argv[3:]:
        n, f = x.split('='); hp.l = sys.argv[1]; g, k, F, X, L = hp.prep(f); by = Counter(); what = Counter(); worst = (0,)
        for r in scan(g, k, F, L, views): by[r[0]] += r[3]; what.update(L[r[5]].tolist()); worst = max(worst, (r[3], *r[:3]))
        print(f'LOD{hp.l} {n}: dot pixels {sum(by.values())}', dict(by), 'worst', worst, dict(what.most_common(5)), flush=True)
