"""Boards of STOP C2, painted near model in its poses, back faces left out as in the game: c2paint.py [head hands weave corpse side attack] [draft]. Writes review/claude/stopC2/."""
import os, sys; W_ = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from look2 import *
from PIL import ImageDraw; from boards import font
OUT = P / 'review/claude/stopC2'; MC = {}
def mat_(r): MC.setdefault(r, matrices(r)); return MC[r]
def bone(r, f, k): return mat_(r)[f][ids.index('B_' + k), :3, 3] * .001
def ang(d): d = np.asarray(d, float); return np.degrees(np.arctan2(d[0], -d[1])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))
def pic(r, f, d, at_, w, res=700, t=None, tier=0, o=(0, 0, 0)):
    c = bone(r, f, at_) + o if isinstance(at_, str) else np.asarray(at_, float); az, el = ang(d); a = shot(scene(mat_(r)[f]), az, el, c, w, res, tier, cull=True); im = Image.fromarray((a * 255 + .5).astype('u1')); ImageDraw.Draw(im).text((10, 8), t or f'{r} {f}', fill='white', font=font(18)); return np.asarray(im)
def board(rows, n): a = np.concatenate([np.concatenate(r, 1) for r in rows], 0); Image.fromarray(a).save(OUT / n); print(n, a.shape, flush=True)
if __name__ == '__main__':
    if 'head' in W_:
        im = np.asarray(Image.open(P / 'review/lead_native/head.png').convert('RGB')).astype(float); bg = np.median(im[:40, :100].reshape(-1, 3), 0); MM = .8154; w = scene(mat_('Standing')[0]); top = 1.770; import nb; rows = [[], []]
        ps = json.loads((P / 'work/mesh.json').read_text())[1]; lab = np.concatenate([np.repeat(k, len(q)) for k, q, *_ in ps[:-1]]); cap = w[:len(lab)][lab == 'Cap'] * .001; top = cap[:, 2].max()
        for t, k, mir, d in (('front', 0, 0, (0, -1, 0)), ('three-quarter', 1, 0, (-.7, -.72, 0)), ('his right', 2, 0, (-1, 0, 0)), ('behind, three-quarter', 3, 0, (-.7, .72, 0)), ('back', 4, 0, (0, 1, 0)), ('his left (sprite mirrored)', 2, 1, (1, 0, 0))):
            a = im[:, k * 840:(k + 1) * 840]; q = np.abs(a - bg).sum(2) > 45; y0 = int(np.argmax(q.sum(1) > 20)); c = np.mean([np.flatnonzero(q[y]).mean() for y in range(y0 + 15, y0 + 60)]); L_ = int(np.clip(c - 215, 0, 410)); p = a[y0:y0 + 430, L_:L_ + 430]; p = np.pad(p, ((0, 430 - len(p)), (0, 0), (0, 0)), mode='edge'); off = L_ + 215 - c
            if mir: p = p[:, ::-1]; off = -off
            r = np.cross(-np.array(d, float) / np.linalg.norm(d), (0, 0, 1)); r /= np.linalg.norm(r); X = cap @ r; cx = (X.min() + X.max()) / 2 + off * MM / 1000; h = 430 * MM / 1000; at_ = r * cx + np.array([0, 0, top - h / 2]); im2 = Image.fromarray(p.astype('u1')).resize((680, 680), Image.LANCZOS); ImageDraw.Draw(im2).text((10, 8), 'sprite, ' + t, fill='white', font=font(18)); rows[0].append(np.asarray(im2)); rows[1].append(pic('Standing', 0, d, at_, h, 680, t))
        board(rows, 'head_six_sides.png')
    if 'hands' in W_:
        st = [pic('Standing', 0, d, f'{b}_Hand', .27, 700, f'stand, {n}', o=(0, 0, -.06)) for b, x, n in (('R', -1, 'right'), ('L', 1, 'left')) for d in ((x, -.4, .05), (.2, -1, .05), (-x, -.5, .15))]
        gr = [pic('Attack', f, d, 'R_Hand', .30, 700, f'grip, Attack {f}, {n}') for f, d, n in ((14, (-.8, -1, .1), 'front'), (17, (-.8, -1, .1), 'front'), (17, (1, -.4, .1), 'inner side'), (17, (0, -.2, 1), 'above'), (17, (-.6, .9, .2), 'behind'), (17, (.4, -.5, -.9), 'below'))]
        hi = [pic('Hit', f, d, f'{b}_Hand', .34, 700, f'Hit {f} {b}') for f, b, d in ((6, 'L', (.3, -1, .5)), (8, 'L', (1, -.2, .3)), (8, 'R', (-.3, -1, .4)))] + [pic('Dead', 0, d, f'{b}_Hand', .30, 700, f'corpse {b}') for b, d in (('R', (-.3, -.2, 1)), ('L', (.3, -.2, 1)))] + [pic('Jog', 5, (-1, -.4, .1), 'R_Hand', .30, 700, 'Jog 5 R')]; board([st, gr, hi], 'hands_and_grip.png')
    if 'weave' in W_:
        J = [((0, -1, .1), (0, -.2, 1.22), 'chest'), ((-.8, -.7, .3), (-.24, -.02, 1.33), 'shoulder'), ((-1, -.3, .1), (-.33, 0, 1.08), 'sleeve'), ((.2, -1, .05), (.1, -.2, .55), 'skirt')]; board([[pic('Standing', 0, d, c, .24, 820, t + (', 24 cm wide' if i == 0 else ''), i) for d, c, t in J] for i in range(3)], 'weave_close.png')
    if 'corpse' in W_:
        c = (0, -.15, .15); J = [((-1, .1, .5), c, 2.1, 'from his right'), ((1, .1, .5), c, 2.1, 'from his left'), ((0, .5, 1), c, 2.1, 'from above'), ((.3, 1, .4), (0, 0, .15), 1.7, 'from the head')]; K_ = [((-.6, .3, 1), 'R_UpperArm', .55, 'right armpit'), ((-1, -.3, .1), 'R_UpperArm', .55, 'right side, low'), ((0, .6, 1), 'Neck', .45, 'nape and collar'), ((.9, -.8, .2), 'Neck', .45, 'throat')]
        board([[pic('Dead', 0, d, a, w, 760, t) for d, a, w, t in r] for r in (J, K_)], 'corpse_four_sides.png')
    if 'side' in W_:
        for r, fs, c, w, k in (('Attack', (6, 10, 13, 15, 17, 19, 21, 23, 26, 31), (0, -.2, .95), 2.05, 5), ('Hit', (2, 4, 6, 8, 10, 13, 16, 19, 22, 25), (0, 0, .92), 1.9, 5), ('Jog', (0, 2, 4, 6, 8, 10, 12, 14, 16, 18), (0, -.02, .9), 1.85, 5)): a = [pic(r, f, (-1, 0, .05), c, w, 560, f'{r} {f}' + ('  HIT' if r == 'Attack' and f == 17 else '')) for f in fs]; board([a[i:i + k] for i in range(0, len(a), k)], f'{r.lower()}_side.png')
    if 'attack' in W_:
        board([[pic('Attack', f, (0, -1, .05), (0, -.2, .95), 2.05, 560) for f in (6, 10, 14, 17, 20)], [pic('Attack', f, (.6, -.8, .1), 'L_Forearm', .55, 560) for f in (15, 17, 19, 21, 23)]], 'attack_front_and_left_elbow.png')
