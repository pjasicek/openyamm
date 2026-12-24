"""The bare detailed skin from several sides under a grazing light -> work/clay/skin.png"""
import numpy as np, fast
from shapes import *
if __name__ == '__main__':
    K = Skin(); N = normals(K.V, K.F1); c = np.tile([.46, .40, .37], (len(K.f), 1)); A = smoother(len(K.V), K.F1); q = K.V.copy()
    for _ in range(12): q = A @ q
    cv = ((K.V - q) * N).sum(1) * 1000; cv -= cv.mean(); k = 1 + np.clip(cv * .28, -.45, .30); c = c * k[K.f].mean(1)[:, None]
    d = lambda az, at, sz: fast.draw(K.V, K.f, c, az, 0, at, sz, 900, 2, N=N); print('moved mm', (1000 * K.dv.min()).round(1), (1000 * K.dv.max()).round(1))
    fast.save([[d(a, (0, 0, 1.2), .60) for a in (0, -50, 180)], [d(a, (0, 0, .48), 1.0) for a in (0, -60, 180)]], P / 'work/clay/skin.png')
