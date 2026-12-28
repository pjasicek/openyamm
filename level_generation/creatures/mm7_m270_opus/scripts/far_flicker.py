"""far_flicker.py: does the mail or a thin part shimmer? One sample a pixel, 12 small shifts of the picture: mean colour change of a pixel between two shifts (0-255) and changing outline, per level at its largest size and smaller; and the mean colour of the mail alone per level (a switch must not change it)."""
from far_view import *
rng = np.random.default_rng(3); SH = rng.random((12, 2)) - .5
MAIL = ('Skirt', 'Coif', 'Sleeve', 'Dome')
for px, lv in ((550, (0, 1)), (220, (0, 1, 2)), (110, (0, 2, 3)), (88, (0, 2, 3)), (50, (0, 3))):
    for l in lv:
        m = level(l); r = []; q = []; mm = []
        for x in m:
            k = np.isin([str(s).split('.')[0] for s in x['lab']], MAIL)
            if k.any(): mm.append(dict(x, f=x['f'][k], n=x['n'][k], uv=x['uv'][k], lab=x['lab'][k]))
        for k, f, az in (('Standing', 0, 0), ('Standing', 0, 180), ('Jog', 5, 90), ('Attack', 13, 30)):
            R, p = at(k, f); ps = [pose(x, R, p) for x in m]; n = int(round(px * 2.1 / 1.9)); a = np.radians(az); right = np.array([np.cos(a), np.sin(a), 0]); c = centre(p)
            H = [picture(m, ps, az, 5, c + (s[0] * right + s[1] * np.array([0, 0, 1])) * 2.1 / n, 2.1, n, 1) for s in SH]; A = np.array([enc(np.clip(h[0], 0, 1)) * 255 for h in H]); B = np.array([h[1] for h in H]); on = B.min(0) > .5; dA = np.abs(np.diff(A, axis=0)).mean((0, 3)); r.append((dA[on].mean(), np.abs(np.diff(B, axis=0)).sum((1, 2)).mean() / B.sum((1, 2)).mean()))
            im, li = picture(mm, [pose(x, R, p) for x in mm], az, 5, c, 2.1, n, 4, bg=(0, 0, 0)); q.append(enc(np.clip(im.sum((0, 1)) / li.sum(), 0, 1)) * 255)
        r = np.array(r).mean(0); print(f'{px} px LOD{l}: colour change per pixel {r[0]:.1f}, outline {r[1]:.3f} | mail {np.mean(q, 0).round(0)} by view {[int(x.mean()) for x in q]}', flush=True)
