"""lining(V, W, part, PT): the sleeves' lining (rings 8-10 of low.py's sleeve()) and the ring that closes it to the arm take the weights of the cloth they lie under,
so they do not cross it in a pose. On the left the closing ring keeps close to the lining under the hanging fold (columns 25-5), where it cut through the cloth in Standing.
Measured with slit_eye.py (sleeve pixels where the lining shows between cloth): Standing left 200 -> 40, right 15 -> 3; the blow right 118 -> 25."""
import numpy as np
def lining(V, W, part, PT, CLOSE=.8):
    for n in ('Sleeve.L', 'Sleeve.R'):
        i = np.nonzero(part == PT.index(n))[0]; i0 = i.min(); assert len(i) == 420 and i.max() - i0 == 419; row = lambda r: i0 + 75 + 30 * r + np.arange(30)
        for r, c in ((8, 5), (9, 4), (10, 3)): assert np.linalg.norm(V[row(r)] - V[row(c)], axis=1).max() < .035; W[row(r)] = W[row(c)]
        z, a = i0 + 405 + np.arange(15), row(10)[::2]; W[z] = W[a]
        if n == 'Sleeve.L': c = np.arange(0, 30, 2); f = np.minimum(1, np.maximum(0, 1 - np.minimum(c, 30 - c) / 5) * 1.6); V[z] += (V[a] - V[z]) * (CLOSE * f)[:, None]
    return W
