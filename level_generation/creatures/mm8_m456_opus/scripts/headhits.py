"""Which part of the head goes through which part below it, and how deep: headhits.py <clip ...> [turn]. turn: at all corners of the look limits (25 deg sideways, 12 up or down, neck and head share it) on every third frame.
Depth: how far the head's vertices lie behind the surface they went through (mm)."""
import sys
from gates import *
SRC = ('Beard', 'Guard', 'Cheek', 'Rail', 'Crest', 'Moustache'); DST = ('Cuirass', 'Collar', 'Sleeve', 'Hand', 'Forearm')
below = lambda j: [j] + KIDS.get(j, [])
def turned(R, p, yaw, pitch):                              # both joints take half of the rotation, each about its own place (facing is -y, model metres)
    v = (Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'): j = below(ix[n]); o = p[ix[n]].copy(); R[j] = q @ R[j]; p[j] = o + (p[j] - o) @ q.T
    return R, p
def check(x, sword=None):
    o = {}
    for d in DST:
        T = F_(*[n for n in PARTS if n.startswith(d)]); u, i = np.unique(T, return_inverse=True); t = Tree(x[u], i.reshape(-1, 3))
        for s in SRC:
            Ts = F_(*[n for n in PARTS if n.startswith(s)]); e = edges_of(Ts); a, b = x[e[:, 0]], x[e[:, 1]]; l = np.linalg.norm(b - a, axis=1); k = t.rays(a, (b - a) / l[:, None], l)[1]; n = int((k >= 0).sum())
            if n: vs = np.unique(e[k >= 0]); q, j, dist = t.near(x[vs]); sg = ((x[vs] - q) * t.N[j]).sum(1); o[s + '>' + d] = (n, round(float(max(0, -sg.min())) * 1000))
    if sword is not None:
        i = hits(x, F_(*HEADP), SWE, sword)
        if len(i): o['sword>head'] = (len(i), 0)
    return o
if __name__ == '__main__':
    tn = 'turn' in sys.argv; CN = [(0, 0)] if not tn else [(y, q) for y in (-25, 0, 25) for q in (-12, 0, 12)]
    for n in [a for a in sys.argv[1:] if a != 'turn']:
        R, p = c[n + '|R'], c[n + '|p']; W_ = {}
        for f in range(0, len(R), 6 if tn else 1):
            for y, q in CN:
                R1, p1 = turned(R[f], p[f], *np.radians([y, q])); x = skin(R1[None], p1[None])[0]
                for k, v in check(x, SWV @ R1[ix['Sword']].T + p1[ix['Sword']]).items(): W_.setdefault(k, []).append((v[1], v[0], f, y, q))
        print(n, {k: f'{len(v)}x deepest {max(v)[0]} mm (f{max(v)[2]}, {max(v)[1]} edges, yaw {max(v)[3]} pitch {max(v)[4]})' for k, v in W_.items()} or 'clear')
