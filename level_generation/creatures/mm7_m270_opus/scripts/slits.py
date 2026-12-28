"""Second daylight gate (panel round 3, points 13 and 14): narrow strips of background between two parts of the armour, seen with back faces culled as in the game. backface.py only counts a line of sight that meets a back face first; an open seam between two
sheets has none. A strip = background narrower than 9 mm with armour on both sides. 0.6 mm a pixel, close view of the trunk, every frame, 22 views. FLANK: plates, tiers and arches among themselves; WING: a wing (plate, inside or gold edge) against the trunk's plates.
slits.py [clip ...] [state=folder] [step=n] [pic=folder: the worst pictures]"""
import sys; from multiprocessing import get_context
import numpy as np
from scipy import ndimage as nd
A = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sys.argv = sys.argv[:1]; from quick import Scene
VIEW = ('37/0', '-37/0', '52/-5', '-52/-5', '66/-25', '-66/-25', '82/0', '-82/0', '100/10', '-100/10', '118/0', '-118/0', '128/25', '-128/25', '140/-15', '-140/-15', '152/10', '-152/10', '166/30', '-166/30', '180/5', '180/45')
SIZE, RES = .66, 1100; MM = SIZE / RES * 1000; S = Scene(kw.get('state')); S.c = dict(S.c); S.g = dict(S.g); S.tex = [t[::64, ::64] for t in S.tex]; NAME = np.array(S.PN + ['Staff', 'none']); LAB = np.r_[S.p, np.full(len(S.S[1]), len(S.PN)), len(S.PN) + 1]
st = lambda *n: np.array([x.startswith(n) for x in NAME[LAB]]); WING = st('Wing.', 'WingIn', 'Trim.wing', 'Under.wing', 'Fill.wing', 'Trim.arm'); TRUNK = st('Plate', 'Tier', 'Trim.arch', 'Under.arch', 'Under.plate', 'Strap', 'Core', 'Belt', 'Fill.'); TRUNK &= ~WING; yy, xx = np.mgrid[-8:9, -8:9]; DISK = yy ** 2 + xx ** 2 <= 56; NEAR = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.2
def one(a):
    cl, f = a; o = []
    for w in VIEW:
        S.shot(cl, f, w, 'B_Spine1+0,0,.0', SIZE, RES, 1); ids = S.ids.reshape(RES, RES); bg = ids < 0; big = nd.binary_opening(np.pad(bg, 12, constant_values=True), DISK)[12:-12, 12:-12]; thin = bg & ~big; L, n = nd.label(thin, np.ones((3, 3)))
        if not n: continue
        for i, s in enumerate(nd.find_objects(L), 1):
            m = L[s] == i; ar = m.sum() * MM * MM; ln = max(m.shape) * MM
            if ar < 1.0 or ln < 3: continue
            t = tuple(slice(max(q.start - 6, 0), q.stop + 6) for q in s); m = L[t] == i; r = nd.binary_dilation(m, NEAR) & ~bg[t]; q = ids[t][r]; wi, tr = WING[q].mean(), TRUNK[q].mean()
            if wi + tr < .85: continue          # hair-thin wedges against arm, sleeve or shaft are only the outline's corners
            # two banks: the strip's rim must fall into two parts or run right round it
            rl, k = nd.label(nd.binary_dilation(m, np.ones((3, 3))) & ~m & ~bg[t], np.ones((3, 3))); k = sum((rl == j).sum() * MM > 3 for j in range(1, k + 1)); closed = not (nd.binary_dilation(m, np.ones((3, 3))) & big[t]).any()
            if not (closed or k > 1): continue
            u, c = np.unique(LAB[q], return_counts=True); o.append((ar, 'WING' if wi > .12 else 'FLANK', w, ln, ' | '.join(NAME[u[np.argsort(-c)][:4]]), (s[0].start, s[1].start), closed))
    return cl, f, o
if __name__ == '__main__':
    J = [(c, k) for c in A or ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead') for k in range(0, len(S.c[c + '|R']), int(kw.get('step', 1)) * (10 if c in ('Standing', 'Fidget') else 16 if c == 'Dead' else 1))]
    with get_context('fork').Pool(8) as po: R = po.map(one, J, chunksize=2)
    al = [(x[0], c, f, *x[1:]) for c, f, o in R for x in o]; n = len(J) * len(VIEW); bad = 0
    for K in ('FLANK', 'WING'):
        q = sorted((x for x in al if x[3] == K), key=lambda x: -x[0]); per = {}; [per.__setitem__(x[1], per.get(x[1], 0) + 1) for x in q]; par = {}; [par.__setitem__(x[6], par.get(x[6], 0) + 1) for x in q]; bad += len(q); print(f'{K}: {len(q)} strips in {n} pictures, mm2 {sum(x[0] for x in q):.0f}', per); [print('   ', round(x[0], 1), 'mm2', x[1], f'f{x[2]}', x[4], f'{x[5]:.0f} mm long', x[6], x[7], 'closed' if x[8] else 'open end') for x in q[:10]]; print('    between', sorted(par.items(), key=lambda x: -x[1])[:8])
        if 'pic' in kw:
            from PIL import Image
            from pathlib import Path
            Path(kw['pic']).mkdir(exist_ok=True); D = Scene(kw.get('state')); seen = set()
            for x in q:
                if (x[1], x[4]) in seen or len(seen) > 5: continue
                seen.add((x[1], x[4])); im = np.asarray(D.shot(x[1], x[2], x[4], 'B_Spine1+0,0,.0', SIZE, RES, 1)).copy(); im[D.ids.reshape(RES, RES) < 0] = (255, 0, 200); r, c = x[7]; r, c = np.clip(r - 120, 0, RES - 360), np.clip(c - 160, 0, RES - 360); Image.fromarray(im[r:r + 360, c:c + 360]).save(f'{kw["pic"]}/{K}_{len(seen)}_{x[1]}{x[2]}_{x[4].replace("/", "_")}.png')
    m, l = sum(x[0] for x in al) / n, max([x[5] for x in al] or [0]); print(f'SLITS {"PASSED" if m < .6 and l < 26 else "FAILED"}: {bad} strips, {m:.2f} mm2 a picture (limit .6), longest {l:.0f} mm (limit 26); the state before panel 3 has 23 mm2 and 77 mm. The rest is real air between the overhanging arch and the belt')
