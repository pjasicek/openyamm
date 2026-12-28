"""strip.py <out.png> <rig> <bill> <az:el,...|eye> <first-last-step> <cell px> <size m> <clips.npz[:clip]> [more clips...]: posed frames in rows, one row per clip file and view. Tip and hand paths are drawn with --path."""
from kit import *
from solve import GRIP, PAD
from PIL import Image, ImageDraw
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; way = '--path' in sys.argv; out, views, fr, cell, size = a[0], a[3].split(','), [int(x) for x in a[4].split('-')], int(a[5]), float(a[6]); body, bill = Rig(a[1]), Rig(a[2]); F = np.vstack([body.f, bill.f + len(body.v)]); col = np.vstack([colours(body), colours(bill)]); rows = []; J = {n: i for i, n in enumerate(body.names)}; tipv = bill.v[bill.v[:, 0].argmax()]
    for src in a[7:]:
        f, c = (src.rsplit(':', 1) + ['Attack'])[:2] if ':' in src else (src, 'Attack'); r, p = clips(f)[c]; fs = [i for i in range(fr[0], min(fr[1], len(r) - 1) + 1, fr[2])]; V = {i: np.vstack([body.skin(r[i], p[i]), bill.v @ r[i, J['Sword']].T + p[i, J['Sword']]]) for i in fs}; tip = p[:, J['Sword']] + r[:, J['Sword']] @ tipv
        hand = {k: p[:, J[f'B_{k}_Hand']] + r[:, J[f'B_{k}_Hand']] @ [0, GRIP, PAD * (-1 if k == 'L' else 1)] for k in 'LR'}
        for v in views:
            row = []
            for i in fs:
                if v == 'eye': az, el, at, sz, per = 0, 0, [0, -1.45, 1.45], .9, None
                else: az, el = [float(x) for x in v.split(':')[:2]]; at, sz, per = [0, -.25, .95 if el < 60 else 1.], size, 6.
                if v == 'eye': at = [0, -1.2, 1.40]; im = fast.draw(V[i], F, col, 0, 2, at, 2.0, cell, 2, persp=1.25)
                else: im = fast.draw(V[i], F, col, az, el, at, sz, cell, 2, persp=per)
                pic = Image.fromarray((im * 255).astype('u1')); d_ = ImageDraw.Draw(pic); d_.text((3, 2), f'{i / 30:.2f}', fill=(255, 235, 60))
                if way and v != 'eye':
                    R_, u_, D_ = fast.view_axes(az, el); X = lambda q: (lambda w: tuple(np.r_[cell / 2 + (w @ R_) * cell / sz * per / (per - w @ D_), cell / 2 - (w @ u_) * cell / sz * per / (per - w @ D_)]))(np.asarray(q) - at); d_.line([X(q) for q in tip[:i + 1]], fill=(255, 220, 40), width=2); [d_.line([X(q) for q in hand[k][:i + 1]], fill=cc, width=1) for k, cc in (('L', (90, 220, 120)), ('R', (255, 130, 80)))]
                row.append(np.array(pic))
            rows.append(np.concatenate(row, 1))
    w = max(x.shape[1] for x in rows); Image.fromarray(np.vstack([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows])).save(out); print('PICTURE', out, w, sum(len(x) for x in rows))
