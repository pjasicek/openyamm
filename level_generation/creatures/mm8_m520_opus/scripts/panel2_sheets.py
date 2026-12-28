"""panel2_sheets.py [V1 V2 ...]: one before/after sheet per point of panel 1 -> work/sheets_panel2/V*.png. Upper row(s) panel 1, lower row(s) now; both drawn from the GLB with its own maps."""
import sys
from glbfilm import *
a = G(P / 'review/panel1/candidate/mm8_m520.glb', P / 'review/panel1/candidate/mm8_m520_boulder_opus.glb'); b = G(P / 'export/mm8_m520.glb', P / 'export/mm8_m520_boulder.glb'); OUT = P / 'work/sheets_panel2'; OUT.mkdir(exist_ok=True); want = sys.argv[1:]
def sheet(n, rows, size=300):
    """rows: lists of (clip, frame, az, el, at, span, shift)"""
    if want and n not in want: return
    K = []; w = max(len(r) for r in rows)
    for r in rows:
        for g, t in ((a, 'panel 1'), (b, 'now')): K += [g.shot(c, f, az, el, at, sp, size, shift=sh, lab=f'{t} {c} {f}') for c, f, az, el, at, sp, sh in r]
    strip(K, w, OUT / f'{n}.png'); print(n, flush=True)
O = (0, 0, 0); A = lambda f, az, at, sp, el=8, sh=O, c='Attack': (c, f, az, el, at, sp, sh)
sheet('V1', [[A(f, 140, 'B_L_UpperArm', .9) for f in (20, 25, 27, 29, 31, 33)], [A(f, -140, 'B_R_UpperArm', .9) for f in (20, 25, 27, 29, 31, 33)]])
sheet('V2', [[A(0, 180, 'B_R_UpperArm', .42, 5, (0, 0, -.12), 'Standing'), A(3, -160, 'B_R_UpperArm', .42, 5, (0, 0, -.12), 'Jog')] + [A(f, -160, 'B_R_UpperArm', .42, 5, (0, 0, -.08)) for f in (9, 15, 29, 38)]])
sheet('V3', [[(c, f, 90, 0, (0, .22, .3), 1.3, O) for f in fr] for c, fr in (('Walking', (6, 8, 9, 10, 11, 12)), ('Jog', (0, 2, 3, 4, 5, 6)), ('Sprint', (0, 1, 2, 3, 4, 5)))])
sheet('V4', [[('Death', f, 150, 10, 'B_Pelvis', .9, (0, 0, -.05)) for f in (12, 13, 14, 15, 16, 17, 18)]])
sheet('V5', [[('Sprint', f, 170, 0, 'B_Pelvis', .62, (0, 0, -.13)) for f in (12, 14, 15)] + [('Sprint', 4, -170, 0, 'B_Pelvis', .62, (0, 0, -.13)), ('Jog', 17, 170, 0, 'B_Pelvis', .62, (0, 0, -.13)), ('Attack', 24, 170, 0, 'B_Pelvis', .62, (0, 0, -.13))]])
sheet('V6', [[A(f, 0, (0, -.7, .4), 1.5) for f in (5, 6, 7, 8, 9, 10, 11, 12)], [A(f, 60, (0, -.7, .4), 1.5, 15) for f in (5, 6, 7, 8, 9, 10, 11, 12)]], 260)
sheet('V7', [[('Walking', 0, 90, 0, 'B_Pelvis', .55, (0, 0, .02)), ('Walking', 16, -90, 0, 'B_Pelvis', .55, (0, 0, .02)), ('Walking', 8, 60, 0, 'B_Pelvis', .55, (0, 0, .02)), ('Standing', 0, -120, 0, 'B_Pelvis', .55, (0, 0, .02)), ('Standing', 0, 0, 0, 'B_Pelvis', .55, (0, 0, .02))]])
sheet('V8', [[('Standing', 0, az, 0, f'B_{s}_Forearm', .75, (0, 0, -.18)) for s, az in (('L', 0), ('L', 90), ('R', 0), ('R', -90))] + [('Attack', 29, 0, 0, 'B_L_Hand', .6, O)]])
sheet('V9', [[('Standing', 0, 0, 0, (0, 0, .87), 1.85, O), ('Standing', 0, 0, 0, (0, 0, 1.12), .9, O), ('Standing', 0, 0, 0, 'B_Head', .45, (0, 0, .06)), ('Standing', 0, 180, 0, (0, 0, 1.12), .9, O)]], 420)
sheet('V10', [[('Standing', 0, 0, 0, (0, 0, .87), 1.85, O), ('Standing', 0, 180, 0, (0, 0, .87), 1.85, O), ('Standing', 0, 0, 0, 'B_Head', .36, (0, 0, .04)), ('Standing', 0, 30, 0, 'B_L_Foot', .7, (0, 0, .15))]], 420)
