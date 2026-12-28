"""More pictures of stop C1: c1views.py [head arms cuffs skirt]. Posed game mesh, back faces left out as in the game. Writes review/claude/stopC1/."""
import os, sys; W_ = sys.argv[1:]; os.environ['CULL'] = '1'; os.environ['OLDSTATE'] = 'stopB_state'; sys.argv = ['x']
from posedpics import *
OUT = P / 'review/claude/stopC1'
def lab_(a, t): im = Image.fromarray(a); ImageDraw.Draw(im).text((8, 6), t, fill='white', font=font(17)); return np.asarray(im)
def shoot(r, f, d, at_, w, t='', h=560, o=(0, 0, 0), ao=6):
    m = NEW.M(r)[f]; c = m[NEW.ids.index('B_' + at_), :3, 3] * .001 + o if isinstance(at_, str) else at_; return lab_(small(view(NEW.ms(m), d, center=c, wide=w, h=2 * h, ao=ao)), t or f'{r} {f}')
if 'head' in W_:
    MM, K = .8154, 2.; im = np.asarray(Image.open(P / 'review/lead_native/head.png').convert('RGB')).astype(float); bg = np.median(im[:40, :100].reshape(-1, 3), 0); m = NEW.M('Standing')[0]; ms = NEW.ms(m); top = max(x[0][np.unique(x[1]), 2].max() for x in ms if x[2] == '~Cap'); cols = []
    import shot as S; D_ = S.W / 'parts'; S.COL.update({'cap': PC['Cap'], 'band': PC['Cap'], 'hair': PC['Crop'], 'brow': (.2, .12, .07), 'Tunic': T_, 'Gold': PC['Binding'], 'Lining': (.05, .08, .06), 'Blue': PC['Collar'], 'skin': S_}); fine = []
    for k in ('Skin', 'Eye.L', 'Eye.R', 'Hair', 'Locks', 'Brows', 'Cap', 'Doublet', 'Collar', 'Binding'): d = np.load(D_ / f'{k}.npz'); fine.append((d['v'], d['f'], d['m']))
    ft = np.load(D_ / 'Cap.npz')['v'][:, 2].max()
    for t, k, mir, d in (('front', 0, 0, (0, -1, 0)), ('three-quarter', 1, 0, (-.7, -.72, 0)), ('his right', 2, 0, (-1, 0, 0)), ('behind, three-quarter', 3, 0, (-.7, .72, 0)), ('back', 4, 0, (0, 1, 0)), ('his left (sprite mirrored)', 2, 1, (1, 0, 0))):
        a = im[:, k * 840:(k + 1) * 840]; q = np.abs(a - bg).sum(2) > 45; y0 = int(np.argmax(q.sum(1) > 20)); c = np.mean([np.flatnonzero(q[y]).mean() for y in range(y0 + 15, y0 + 60)]); L = int(np.clip(c - 215, 0, 410)); pic = a[y0:y0 + 380, L:L + 430]; pic = np.pad(pic, ((0, 380 - len(pic)), (0, 0), (0, 0)), mode='edge'); off = L + 215 - c
        if mir: pic = pic[:, ::-1]; off = -off
        r = np.cross(-np.array(d, float) / np.linalg.norm(d), (0, 0, 1)); r /= np.linalg.norm(r); hw = 215 * MM / 1000; g = []
        for M_, tp in ((ms, top), (fine, ft)):
            cv = np.concatenate([x[0] for x in M_ if (x[2] if isinstance(x[2], str) else str(x[2][0])) in ('~Cap', 'band', 'cap')]) if M_ is fine else M_[[x[2] for x in M_].index('~Cap')]; X = (cv @ r) if M_ is fine else cv[0][np.unique(cv[1])] @ r; cx = (X.min() + X.max()) / 2 + off * MM / 1000; g.append(small(view(M_, d, box=(cx - hw, cx + hw, tp - 380 * MM / 1000, tp), h=int(380 * K), ao=10)))
        p2 = np.asarray(Image.fromarray(pic.astype('u1')).resize((g[0].shape[1], g[0].shape[0]), Image.LANCZOS)); cols.append(vcat([lab_(p2, t), lab_(g[0], 'game mesh'), lab_(g[1], 'detailed mesh')]))
    save(hcat(cols), OUT / 'head_six_sides.png')
if 'arms' in W_:                                           # each armhole from outside, from above and from below
    J = [('Attack', f) for f in (12, 15, 17, 19, 21)] + [('Hit', 6), ('Hit', 10), ('Dead', 0)]
    for b, s in (('R', -1), ('L', 1)):
        dirs = lambda r: ((s, -.35, .1), (s * .3, -.4, 1), (s * .8, -.5, -.7)) if r != 'Dead' else ((s, .1, .35), (s * .2, .5, 1), (s * .8, -.7, .25)); save(hcat([vcat([shoot(r, f, d, f'{b}_UpperArm', .52, f'{b} {r} {f}  ' + n, 420) for d, n in zip(dirs(r), ('outside', 'above', 'below'))]) for r, f in J]), OUT / f'armhole_{"right" if b == "R" else "left"}.png')
if 'cuffs' in W_:                                          # into the opening: along the forearm from the hand, and from two sides
    J = [('Attack', f) for f in (12, 15, 17, 19, 21)] + [('Hit', 6), ('Hit', 10), ('Dead', 0)]; r2 = []
    for b, s in (('R', -1), ('L', 1)):
        c_ = []
        for r, f in J:
            m = NEW.M(r)[f]; H, E = (m[NEW.ids.index(f'B_{b}_{k}'), :3, 3] for k in ('Hand', 'Forearm')); d = (H - E) / np.linalg.norm(H - E); sd = np.cross(d, [0, 0, 1.]); sd /= np.linalg.norm(sd); up = np.cross(sd, d); at_ = (H - d * 30) * .001; c_.append(vcat([shoot(r, f, tuple(x), at_, .26, f'{b} {r} {f}', 420) for x in (d * .75 + up * .66, d * .75 - up * .66, d * .55 + sd * s * .83)]))
        r2.append(hcat(c_))
    save(vcat(r2), OUT / 'cuffs.png')
if 'skirt' in W_:
    c = (0, -.05, .62); w = 1.45; R_ = [[('Attack', f) for f in (6, 10, 13, 16, 18, 21, 25, 30)], [('Walk2', f) for f in range(0, 32, 4)], [('Jog', f) for f in (0, 3, 5, 8, 10, 13, 15, 18)]]; save(vcat([hcat([shoot(r, f, d, c, w, h=420) for r, f in row]) for row in R_ for d in ((0, 1, .1), (-1, 0, .05))]), OUT / 'skirt_behind_and_side.png')
if 'hit' in W_:
    save(vcat([hcat([shoot('Hit', f, d, (0, 0, .95), 2.0, h=560) for f in (3, 6, 9, 12, 16, 21)]) for d in ((0, -1, .05), (-1, 0, .05), (0, 1, .1))]), OUT / 'hit_three_sides.png')
