"""Claude round, cloth step 1: the garments' cages without the old sine ripples, same vertex order, quads and weights as shape.py makes (its functions are run with Blender left out).
Writes work/plain.npz: per part <key>_v (metres), <key>_f (quads, -1 for triangles), <key>_m (material per face), and work/plain_weights.json."""
import sys, types, json, re
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; src = (P / 'scripts/shape.py').read_text(); src = src[src.index('parts=[]'):src.index('from portrait import')]
def cut(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old); src = src.replace(old, new)
cut("            p[:2]+=np.array([sin(a),-cos(a)])*delta\n    loft('Doublet'", "    loft('Doublet'")
cut("p*=1+.026*sin(3*j*pi/8+t*4)+.02*sin(5*j*pi/8-t*5)", "pass")
cut("fold=(17*sin(4*a+.58*sin(2*a)-.7*f)+8*sin(8*a-.9*f)+3*cos(5*a))*f", "fold=0")
src = src.replace("    hand(s,b,wr)\n", "")
# stop A2: no corner in the belt for the club; the purse as wide as on the sprite, right under the belt; the club with the sprite's shoulder and heavy knob. gear.py lays belt and purse on the cloth
cut("        row[21,0]-=[45,62,62,45][i]\n        row[20,0]-=16\n        row[22,0]-=16\n", "        pass\n")
cut("(904,225,182,-27),(911,238,191,-27),(976,237,192,-28),(981,225,180,-28)", "(908,225,182,-27),(915,238,191,-27),(971,237,192,-28),(977,225,180,-28)")
cut("bag(oval(14,[(712,47,19),(723,81,39),(749,100,52),(792,98,51),\n                                     (813,81,31),(819,71,22)]))", "bag(oval(14,[(733,70,18),(744,103,34),(771,121,44),(812,119,42),\n                                     (838,106,30),(845,92,21)]))")
cut("bag(oval(14,[(777,54,10,-49),(791,91,16,-39),(817,98,28,-14),\n                                      (825,87,28,-6)]))", "bag(oval(14,[(797,66,9,-42),(812,109,14,-34),(843,120,26,-11),\n                                      (852,108,26,-4)]))")
cut("(65,16.3,16.3),(115,17,17),", "(65,16.3,16.3),(118,17,17),")
cut("(160,18,18),(207,21,21),(249,27,26),(281,18,17),(300,20,19),(321,38,36),", "(168,18.5,18.5),(207,21,21),(223,33.5,33),(329,34,33.5),(340,28.5,28.5),(351,37,36.5),")
cut("(344,40,37),(410,39,36),(430,33,32),(443,16,15)", "(374,47.5,46.5),(402,47.5,46.5),(429,38,37),(443,26,25)")      # final review 1: straight grip, straight thicker section, ring groove, ball knob, one clean end, as on mer1sta2
cut("p[:2]*=1+.11*sin(5*j+i*.16)+.07*cos(3*j+.08*i)", "p[:2]*=1+(.030*sin(5*j+i*.16)+.020*cos(3*j+.08*i))"); cut("p[0]+=sin(i*.89)*2.7", "pass"); cut("p[2]+=5*sin(j*2.7+.6*i)", "pass")
# final review 1: the cuff is a real opening 25 mm higher (it ended at the wrist joint: a bent hand lay on its closed end), the fold of the elbow is shallower
cut("(1.72,54),(1.77,48),(1.80,49),(1.97,44),(1.99,39),(1.96,29)]", "(1.60,57),(1.655,52),(1.685,53.5),(1.855,49),(1.872,44),(1.60,39)]")
cut("[0,0,0,0,0,0,0,0,0,.07,-.04,-.20,.06,-.02,0,0,0,0,0,0,0,0][i]", "[0,0,0,0,0,0,0,0,0,.05,-.02,-.12,.04,-.01,0,0,0,0,0,0,0,0][i]")
np_ = np; OUT, WT = {}, {}
g = dict(np=np, sin=np.sin, cos=np.cos, pi=np.pi, exp=np.exp, sqrt=np.sqrt, bpy=None, bmesh=None, P=P, json=json); exec(compile(src, 'shape_plain', 'exec'), g)
def surface(name, v, faces, colors, n, w):
    v = np.asarray(v, float).reshape(-1, 3); nc = len(colors); OUT[name + '_v'] = v / 1000; keep = [k for k, f in enumerate(faces) if len(f) <= 4]; OUT[name + '_f'] = np.array([(list(faces[k]) + [-1])[:4] for k in keep]); OUT[name + '_m'] = np.array([colors[k] for k in keep], 'U12'); ws = []
    for a, p in enumerate(v): d = w(a // n, a % n, p) if callable(w) else w; d = {d: 1} if isinstance(d, str) else d; ws.append({k: float(q) for k, q in d.items() if q > 1e-6})
    WT[name] = ws; OUT[name + '_n'] = n
g['surface'] = surface; g['body'](); g['skirt'](); [g['limb'](s, k) for s, k in ((-1, 'R'), (1, 'L'))]; g['coat'](); g['club']()
old = json.loads((P / 'work/astra_last/mesh.json').read_text())[1]; o = {p[0]: p for p in old}
for k in WT:
    a, b = OUT[k + '_v'] * 1000, np.array(o[k][1]); assert len(a) == len(b), k; same = max(abs(sum(abs(x.get(q, 0) - y.get(q, 0)) for q in set(x) | set(y))) for x, y in zip(WT[k], o[k][4])); print(k, len(a), 'faces', len(OUT[k + '_f']), 'largest move mm', np.abs(a - b).max().round(1), 'weights differ by', round(same, 4))
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---- thickness against the sprite (thickness.py), before the cloth is simulated
D = OUT['Doublet_v']; tr = np.arange(len(D)) < len(D) - 588; k = tr & (D[:, 1] < -.03); z = D[:, 2]; f = smooth(.955, 1.02, z) * smooth(1.27, 1.16, z); D[k, 1] = -.03 + (D[k, 1] + .03) * (1 - .085 * f[k]); k = tr & (D[:, 1] > .0); D[k, 1] *= 1 - .07 * f[k]      # belly 12 % too deep in profile
rg = np.where(tr, 0, (np.arange(len(D)) - (len(D) - 588)) % 294 // 14 + 1)
for q in range(2):
    a = len(D) - 588 + 294 * q
    for r in range(17, 22): i = a + 14 * (r - 1) + np.arange(14); c = D[i].mean(0); D[i] = c + (D[i] - c) * .93      # cuffs 14 % too thick
    for r, k_ in (((9, 1.04), (10, .95), (11, 1.06), (12, .94), (13, 1.04), (14, 1.03), (15, 1.03), (16, 1.02)), ((9, 1.02), (10, 1.04), (11, .95), (12, 1.05), (13, .96), (14, 1.03), (15, 1.03), (16, 1.02)))[q]:      # stop A2: folds at the elbow in the game mesh; the left forearm was 13 % too thin
        i = a + 14 * (r - 1) + np.arange(14); c = D[i].mean(0); inner_ = .5 + .5 * smooth(.02, -.03, D[i][:, 1] - c[1]); f_ = 1 + (k_ - 1) * (inner_ if r < 14 else np.ones(14)); lf_ = int(D[i][0, 0] > 0); D[i] = c + (D[i] - c) * (f_ * ([1.0, 1.02][lf_] if r < 11 else [1.09, 1.10][lf_]))[:, None]
    i = a + 14 * 4 + np.arange(14); c = D[i].mean(0); low_ = smooth(0, -.06, D[i][:, 2] - c[2]) * smooth(.02, -.02, (D[i][:, 0] - c[0]) * np.sign(c[0])); D[i] = c + (D[i] - c) * (1 - .14 * low_)[:, None]      # the sleeve is pinched in the armpit behind its band
for b, sx in (('R_Boot', -1), ('L_Boot', 1)):              # shafts 25 % too thin, foot 14 % too short
    B = OUT[b + '_v']; z = B[:, 2]; sh = smooth(.135, .20, z) * smooth(.58, .46, z); B[:, 0] = .133 * sx + (B[:, 0] - .133 * sx) * (1 + .27 * sh); B[:, 1] *= 1 + .22 * sh + .10 * smooth(.20, .13, z) * smooth(.075, .105, z); toe = np.maximum(0, -B[:, 1] - .07) * smooth(.12, .08, z); B[:, 1] -= .24 * toe
for b in ('R_Boot', 'L_Boot'):                             # review of stop A2: the ankle from the side was 29 % too thin: the shaft slopes down to the instep instead of being tied in above it
    B = OUT[b + '_v'].reshape(-1, OUT[b + '_n'], 3)
    for r, fr_, bk_ in ((6, 1.04, 1.03), (7, 1.36, 1.08), (8, 1.72, 1.22), (9, 1.40, 1.12), (10, 1.62, 1.24), (11, 1.12, 1.0), (12, 1.08, 1.05)): B[r, :, 1] *= np.where(B[r, :, 1] < 0, fr_, bk_)
    for r, a_ in ((8, .45), (9, .5), (10, .5), (11, .5)): m_ = B[r, :, 2].mean(); t_ = (m_ - B[r - 1, :, 2].mean()) / (B[r + 1, :, 2].mean() - B[r - 1, :, 2].mean()); q_ = B[r - 1] * (1 - t_) + B[r + 1] * t_; B[r, :, :2] += (q_ - B[r])[:, :2] * a_; B[r, :, 2] += (m_ + (q_[:, 2] - q_[:, 2].mean()) - B[r, :, 2]) * .6      # final review 1: the folds of the shaft at half height in the outline
R_ = OUT['Robe_v']; R_[:, 1] += .014 * smooth(.87, .62, R_[:, 2])      # the skirt hung 18 to 38 mm too far forward: half of that back, the stance stays
R_[:, 1] -= smooth(.0, .085, R_[:, 1]) * np.interp(R_[:, 2], [.80, .90, .955], [0, .012, .021])      # review of stop A2: the skirt's waist behind stood 20 mm off the tunic, and the belt with it like the rim of a tray
zz, xx = D[:, 2].copy(), np.abs(D[:, 0]); up = smooth(1.27, 1.39, zz); rr = np.hypot(D[:, 0], D[:, 1] + .012); wd = smooth(.20, .10, rr) * up; back_ = smooth(-.02, .05, D[:, 1])
D[:, 2] += up * (np.interp(xx, [0, .05, .10, .14, .20, .24, .26, .285], [.043, .036, .030, .036, .035, .026, .016, .0]) * (1 - .15 * back_)); D[:, 0] *= 1 + .21 * wd; D[:, 1] = -.012 + (D[:, 1] + .012) * (1 + .17 * wd)      # stop A2: the sprite's neckline lies 25 to 45 mm higher and is wider, the shoulders slope from there
z_, xm = D[:, 2], smooth(.31, .23, np.abs(D[:, 0])); D[:, 1] -= xm * smooth(.0, .09, D[:, 1]) * np.interp(z_, [.985, 1.035, 1.06, 1.09, 1.13, 1.20, 1.30, 1.37, 1.42, 1.47], [0, .026, .030, .031, .029, .024, .021, .021, .024, .004]); D[:, 1] += xm * smooth(-.03, -.12, D[:, 1]) * np.interp(z_, [1.24, 1.31, 1.38, 1.42, 1.450, 1.465], [0, .006, .016, .022, .010, 0])      # stop A2, outline over the sprite from the side: upper back and upper chest stood 20 to 38 mm out
# final review 1: the neckline is a wide V that runs out onto the shoulders (sprite: trim 336 mm wide, 212 deep; it was 232 and 154). NK = middle of the trim, columns 0 (front) to 14 (back)
NK = np.array([(0, -106, 1435), (36, -104, 1440), (71, -97, 1449), (102, -84, 1458), (126, -64, 1467), (143, -42, 1474), (152, -20, 1477), (153, 4, 1478), (145, 28, 1477), (130, 48, 1473), (109, 64, 1465), (83, 77, 1457), (56, 87, 1448), (28, 93, 1441), (0, 95, 1437)]) / 1000
n0 = len(D) - 588; NK = np.vstack([NK, (NK * [-1, 1, 1])[13:0:-1]]); R4 = D[n0 - 112:n0 - 84].copy(); cx_ = np.abs(NK[:, 0]) / .153
for r, t, lift in ((3, .667, .006), (2, .333, .006), (1, 0, 0)): D[n0 - 28 * r:n0 - 28 * (r - 1)] = NK * (1 - t) + R4 * t + np.c_[0 * cx_, np.where(NK[:, 1] < -.01, -.004, .003) * (lift > 0) * (1 - cx_), lift * cx_ ** 2 * .6 + .003 * (lift > 0)]
def consistent(F):                                         # neighbours run along their common edge in opposite directions (Blender did this in shape.py)
    F = [[int(i) for i in f if i >= 0] for f in F]; E = {}
    for k, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append(k)
    done = set(); n = 0
    for s in range(len(F)):
        if s in done: continue
        st = [s]; done.add(s)
        while st:
            k = st.pop(); f = F[k]
            for a, b in zip(f, f[1:] + f[:1]):
                for l in E[min(a, b), max(a, b)]:
                    if l not in done:
                        g_ = F[l]
                        if (a, b) in zip(g_, g_[1:] + g_[:1]): F[l] = g_[::-1]; n += 1
                        done.add(l); st.append(l)
    return np.array([(f + [-1])[:4] for f in F]), n
for k in WT: OUT[k + '_f'], n = consistent(OUT[k + '_f']); print(k, 'faces turned', n)
np.savez(P / 'work/plain.npz', **OUT); (P / 'work/plain_weights.json').write_text(json.dumps(WT))
