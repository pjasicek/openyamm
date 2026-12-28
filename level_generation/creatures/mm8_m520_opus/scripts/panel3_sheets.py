"""panel3_sheets.py [X1 X2 free]: before/after sheets -> work/sheets_panel3/. Upper row(s) panel 2, lower row(s) now; both drawn from the GLB with its own maps."""
import sys
from glbfilm import *
a = G(P / 'review/panel2/candidate/mm8_m520.glb', P / 'review/panel2/candidate/mm8_m520_boulder_opus.glb'); b = G(P / 'export/mm8_m520.glb', P / 'export/mm8_m520_boulder.glb'); OUT = P / 'work/sheets_panel3'; OUT.mkdir(exist_ok=True); want = sys.argv[1:]
def sheet(n, rows, size=300):
    """rows: lists of (clip, frame, az, el, at, span, shift)"""
    if want and n not in want: return
    K = []; w = max(len(r) for r in rows)
    for r in rows:
        for g, t in ((a, 'panel 2'), (b, 'now')): K += [g.shot(c, f, az, el, at, sp, size, shift=sh, lab=f'{t} {c} {f}') for c, f, az, el, at, sp, sh in r]
    strip(K, w, OUT / f'{n}.png'); print(n, flush=True)
O = (0, 0, 0); A = lambda f, az, at, sp, el=8, sh=O, c='Attack': (c, f, az, el, at, sp, sh)
sheet('X1', [[A(f, az, (0, -.7, .4), 1.5, el) for f in (4, 5, 6, 7, 8, 9, 10, 11, 12)] for az, el in ((0, 8), (-90, 4))], 230)
sheet('X2', [[A(f, az, 'B_L_Hand', .42, 20, (0, 0, .06)) for f, az in ((6, 40), (7, 40), (8, 20), (9, 40))] + [('Standing', 0, 40, 5, 'B_L_Hand', .42, (0, 0, .06))], [A(f, -121, 'B_R_Hand', .42, 10, (0, 0, -.02)) for f in (17, 18, 19, 20)] + [A(26, -121, 'B_R_Hand', .42, 10, (0, 0, -.02))]])
sheet('free', [[A(18, -45, 'B_R_Finger53', .3, -20), A(19, -45, 'B_R_Finger53', .3, -20), A(25, -45, 'B_R_Finger53', .3, -20), ('Dead', 0, -90, 3, 'B_LoinBM2', .8, (0, 0, .1)), ('Death', 26, -90, 3, 'B_LoinBM2', .8, (0, 0, .1)), ('Standing', 0, 0, 0, (0, -.25, 1.9), .5, O), ('Standing', 0, 0, 0, 'B_L_Foot', .5, (0, 0, .08))]])
