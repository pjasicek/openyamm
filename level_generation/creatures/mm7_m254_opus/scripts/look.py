"""The head turned to all corners of the look limits: look.py [yaw=30] [pitch=20] [clip ...]: contacts of beard, head cloth, horns with collar, shoulders, arms and hands (deepest mm), every third frame. look.py pics out.png clip:frame:yaw:pitch:view ... : pictures."""
import sys
from gates import through, like, skin, c, PARTS, np, P, KIDS, ix, Ro, shot, FC
from posed import MATS
kw = dict(a.split('=') for a in sys.argv[1:] if '=' in a); YL, PL = float(kw.get('yaw', 30)), float(kw.get('pitch', 20)); arg = [a for a in sys.argv[1:] if '=' not in a]
def below(j): return [j] + [k for i in KIDS.get(j, []) for k in below(i)] if isinstance(KIDS, dict) else [j] + [k for i in KIDS[j] for k in below(i)]
def turned(R, p, yaw, pitch):
    v = (Ro.from_rotvec([0, 0, yaw]) * Ro.from_rotvec([-pitch, 0, 0])).as_rotvec() / 2; q = Ro.from_rotvec(v).as_matrix(); R, p = R.copy(), p.copy()
    for n in ('B_Neck', 'B_Head'): j = sorted(set(below(ix[n]))); o = p[ix[n]].copy(); R[j] = q @ R[j]; p[j] = o + (p[j] - o) @ q.T
    return R, p
if __name__ == '__main__' and arg[:1] == ['pics']:
    L = []
    for a in arg[2:]:
        n, f, y, q, d = a.split(':'); f = int(f); R, p = turned(c[n + '|R'][f], c[n + '|p'][f], *np.radians([float(y), float(q)])); h = p[ix['B_Neck']]; L.append(shot.small(shot.view([(skin(R[None], p[None])[0], FC, MATS)], shot.DIR[d], center=(h[0], h[1], h[2] + .05), wide=.72, h=1000)))
    shot.save(shot.hcat(L), arg[1])
elif __name__ == '__main__':
    T = [('beard in collar', ['Beard'], ['Collar']), ('beard in arms', ['Beard'], like('Hand', 'Forearm', 'Bracer')), ('head cloth in collar', ['HeadCloth'], ['Collar']), ('head cloth in shoulders', ['HeadCloth'], like('ShoulderCap', 'UpperArm')), ('head cloth in arms', ['HeadCloth', 'Head', 'Crown', 'Horn.L', 'Horn.R'], like('Hand', 'Forearm', 'Bracer')), ('chin in collar', ['Head'], ['Collar'])]
    for n in arg or ['Standing', 'Walk2', 'Attack', 'Fidget']:
        R, p = c[n + '|R'], c[n + '|p']; W_ = {}
        for f in range(0, len(R), 6 if n == 'Standing' else 3):
            for y in (-YL, 0, YL):
                for q in (-PL, 0, PL):
                    a, b = turned(R[f], p[f], *np.radians([y, q])); x = skin(a[None], b[None])[0]
                    for t, s, d in T:
                        k, m = through(x, s, d)
                        if k: W_.setdefault(t, []).append((round(m), f, y, q))
        print(n, {k: f'{len(v)}x, deepest {max(v)[0]} mm (f{max(v)[1]} yaw {max(v)[2]:.0f} pitch {max(v)[3]:.0f}); level {max([z[0] for z in v if z[2:] == (0, 0)] or [0])} mm' for k, v in W_.items()} or 'clear', flush=True)
