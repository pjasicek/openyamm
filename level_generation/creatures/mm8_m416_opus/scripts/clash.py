"""What the carried things and the arms do against the body on every frame of a clip. clash(R, p, bolt, pull) -> dict of worst depth in mm (0 = clear) and frame; clash.py <npz> <clip,..|all>"""
import sys
from anim import *
SETS = {}
def _s(n, vs, faces, tol=.0): SETS[n] = (np.nonzero(vs)[0], faces, tol)
S_ = lambda *k: F[np.isin(fp, k) | np.isin(fb, k)]
HEADF = S_('Head', 'Bandanna', 'Hair', 'Temple', 'Strand', 'ScarfKnot', 'ScarfTail', 'Eye'); TRUNKF = S_('Vest', 'Collar', 'Lapel', 'Placket', 'Belt', 'Sash', 'Midriff', 'Trousers', 'Cuff', 'Shoe'); ARMR = F[(fp == 'Arm.R') & ~np.isin(F, HV['R']).any(1)]; LEFTF = S_('Arm.L', 'Glove', 'GloveCuff', 'GloveStrap'); QUIVF = F[fb == 'Quiver']; XF_ = F[fp == 'X.Crossbow']
CB = np.char.startswith(PT, 'X.'); LEFTV = np.isin(PT, ('Glove', 'GloveCuff', 'GloveStrap')); RV = np.zeros(len(PT), bool); RV[HV['R']] = True
FORER = np.zeros(len(PT), bool); FORER[FORE['R']] = True
_s('crossbow-head', CB, HEADF); _s('crossbow-trunk', CB, TRUNKF); _s('crossbow-right arm', CB, ARMR); _s('crossbow-left arm', CB & (PT != 'X.Bolt'), F[np.isin(fp, ('Arm.L', 'GloveCuff', 'GloveStrap'))]); _s('left hand-crossbow', PT == 'Glove', XF_, .0015); _s('bolt and string-left hand', np.isin(PT, ('X.Bolt', 'X.StringL', 'X.StringR')), LEFTF); _s('left hand-body', LEFTV, np.concatenate([TRUNKF, HEADF])); _s('right hand-body', RV, np.concatenate([TRUNKF, HEADF])); _s('right forearm-body', FORER, np.concatenate([TRUNKF, HEADF])); _s('crossbow-quiver', CB, QUIVF); _s('left hand-quiver', LEFTV, QUIVF); _s('quiver-legs', np.char.startswith(PT, 'Quiver.T'), S_('Trousers', 'Cuff', 'Shoe')); _s('sash-legs', BASE == 'Tail', S_('Trousers', 'Cuff')); _s('legs', np.char.endswith(PT, '.L') & np.isin(BASE, ('Cuff', 'Shoe', 'Sole', 'Heel', 'Strap')), F[np.char.endswith(fp, '.R') & np.isin(fb, ('Cuff', 'Shoe', 'Sole', 'Heel', 'Strap'))])
def surf(X, faces, idx, m=.05):
    d, i, q, _, n = Tree(X, faces).near(X[idx], m); s = ((X[idx] - q) * n).sum(1); return np.where(i < 0, m, np.where(s < 0, -d, d)), q
SKINF = {'body': F[~XF & ~LIN & ~ARMF & (fb != 'Quiver') & (fb != 'Eye')], 'Arm.R': F[fp == 'Arm.R'], 'left': LEFTF, 'Quiver': F[fb == 'Quiver'], 'X': XF_}
def wind(X, faces, q):
    """winding number of the points q: about 1 inside, 0 outside; holds for shells with openings"""
    a, b, c = (X[faces[:, k]][None] - q[:, None] for k in range(3)); la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c)); nu = (a * np.cross(b, c)).sum(2); de = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb; return np.arctan2(nu, de).sum(1) / (2 * math.pi)
def shell(n): return SKINF['Arm.R' if n.endswith('right arm') else 'left' if n.endswith(('left arm', '-left hand')) else 'Quiver' if n.endswith('quiver') else 'X' if n.endswith('-crossbow') else 'body']
def depth_of(X, n, vs, fa):
    """deepest point of the vertices vs inside the closed form the faces belong to, metres"""
    s = surf(X, fa, vs)[0]; k = np.nonzero(s < -.0005)[0]
    if len(k) == 0: return 0.
    k = k[np.abs(wind(X, shell(n), X[vs[k]])) > .5]; return float(-s[k].min()) if len(k) else 0.
def clash(R, p, bolt=None, pull=None, sets=None, turn_=None):
    X = attach.carried(r, r.skin(R, p), R, p, bolt, pull); out = {}
    for n, (vs, fa, tol) in SETS.items():
        if sets and n not in sets: continue
        w = [max(0., depth_of(X[f], n, vs, fa) - tol) for f in range(len(X))]; i = int(np.argmax(w)); out[n] = (round(1000 * w[i], 1), i, [f for f in range(len(w)) if w[f] > .001])
    return out
if __name__ == '__main__':
    d = np.load(P / f'work/{sys.argv[1]}.npz'); cs = sorted({k.split('|')[0] for k in d.files}) if sys.argv[2] == 'all' else sys.argv[2].split(','); bad = 0
    for c in cs:
        o = clash(d[c + '|R'], d[c + '|p'], *((d[c + '|bolt'], d[c + '|pull']) if c + '|bolt' in d.files else (None, None)))
        for k, v in o.items():
            if v[0] > 1: bad += 1; print(f'{c:9s} {k:28s} {v[0]:5.1f} mm deep, worst frame {v[1]}; frames {v[2]}')
        print(c, 'clear:', ', '.join(k for k, v in o.items() if v[0] <= 1))
    print('CLASH', bad, 'pairs over 1 mm')
