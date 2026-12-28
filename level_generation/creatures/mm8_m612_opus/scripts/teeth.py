"""Two rows of small uneven teeth on arcs behind the lips, gums, a dark throat plane."""
from geo import *; from horn import horn
def build(T, J, detail):
    H = json.loads((P / 'scripts/head.json').read_text())['teeth']; O = {}; rng = np.random.RandomState(5)
    for row, an, sg in (('U', 'head', -1), ('L', 'jaw', 1)):
        q = H[row]; arc = spline(np.array(q['arc']) / 100, 200); n = q['n']; s = np.linspace(-1, 1, n); V, F, o = [], [], 0
        for i, x in enumerate(s):
            c = arc[int(round(abs(x) * 199))] * [np.sign(x) or 1, 1, 1]; h = q['h'] / 100 * (1.55 if i in q['fang'] else 1) * rng.uniform(.82, 1.12); r = q['r'] / 100 * (1.25 if i in q['fang'] else 1); lean = np.array([rng.uniform(-.1, .1), -.12, 0]); tip = c + h * (np.array([0, 0, sg]) + lean); v, f = horn([c - np.array([0, 0, sg]) * .004, c + (tip - c) * .45, tip], [r, r * .85, r * .12], 10 if detail else 4, 10 if detail else 2, sq=.8, sink=.001, base=detail); V.append(v); F += [[a + o for a in p] for p in f]; o += len(v)
        O['Teeth' + row] = (np.vstack(V), F, (.86, .82, .68), an)
        g = np.vstack([(arc * [-1, 1, 1])[::-1], arc[1:]])[::8 if detail else 57]; v, f = tube(g + [0, .002, -sg * .004], q['gum'] / 100, 10 if detail else 5, (0, 0, 1)); O['Gum' + row] = (v, f, (.35, .20, .20), an)
    return O
