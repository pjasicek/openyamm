"""The gog's foot as one smooth union round the human shin: ankle ring, chunky heel, instep, three fat toes in two bulbs. foot(k) -> vertices, quads of the left foot in body space."""
from sdf import *
FT = json.loads((P / 'scripts/foot.json').read_text())
def frame(J):
    a = J['foot.L'] * [1, 1, 0]; g = math.radians(FT['toeout']); f = np.array([math.sin(g), -math.cos(g), 0]); l = np.array([math.cos(g), math.sin(g), 0]); return a, np.stack([f, l, [0, 0, 1.]])          # rows: forward, outward, up
def build(tree, J, h=.0025):
    a, R = frame(J)
    def fn(p):
        q = (p - a) @ R.T; leg = tree.signed(p, .5); leg = np.where(np.abs(leg) > .10, .10, leg); leg = smax(leg, .105 - p[:, 2], .02); d = None
        for (x, y, z, ra), (x2, y2, z2, rb), k in FT['parts']: c = cone(q, (x, y, z), (x2, y2, z2), ra, rb); d = c if d is None else smin(d, c, k)
        d = smin(leg, d, FT['k_leg'] ); return smax(d, .004 - q[:, 2], .012)
    lo = a + [-.15, -.29, -.006]; hi = a + [.17, .15, FT['cut'] + .012]; return nets(fn, lo, hi, h)
def claws(J):
    """toe claws and heel spurs: (base point, control points, radii) in body space"""
    a, R = frame(J); o = []
    for name in ('toe', 'spur'):
        for c in FT[name]: o.append((name, np.array(c['p'], float) @ R + a, np.array(c['r'], float)))
    return o
