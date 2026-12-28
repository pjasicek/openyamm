"""fixes.py: one small before and one after picture per fault of CLAUDE_FIXES.md into review/claude/fixes/ (same view, key and scale for both)"""
from ren import *
OUT = P / 'review/claude/fixes'; OUT.mkdir(parents=True, exist_ok=True); NEW = Fig(P / 'export/mm7_m302_c.glb'); FIG = dict(before=Fig(), after=NEW); S = (300, 330)
AZ = dict(front=0, right=-90, left=90, q1=-45, q2=45, back=180)
def film(name, clip, view, keys, H=1.9, t=(0, .80, .1)):
    for w, f in FIG.items():
        c = victim(H=1.8, target=(0, .8, .2)) if view == 'eye' else cam(AZ[view], 4, t, H); r = []
        for k in keys: X, N = f.pose(f.at(clip, k / 30)); r.append(label(shot(X, N, f.F, f.col, c, S), f'{w} {clip} {k / 30:.2f} s'))
        sheet([r], OUT / f'{name}_{w}.jpg')
def close(name, bone, off, az, H, clip='Standing', sec=0, size=(420, 420), only=None):
    for w, f in FIG.items():
        M = f.at(clip, sec); X, N = f.pose(M); q = M[bone][:3, 3] + np.array(off); o = None if only is None else np.flatnonzero(np.isin(f.parts, only)[f.F].all(1)); sheet([[label(shot(X, N, f.F, f.col, cam(a, e, q, H, 1.4), size, only=o), f'{w} {a}/{e}') for a, e in az]], OUT / f'{name}_{w}.jpg')
film('f01_face_covered', 'Attack', 'eye', (17, 18, 19, 20, 22)); film('f02_no_weight', 'Attack', 'right', (4, 10, 15, 20, 24, 32)); film('f03_beard_board', 'Attack', 'left', (12, 16, 20, 24, 30))
close('f04_beard_slab', 'B_Head', (0, -.12, .05), ((0, 0), (-45, 0), (-90, 0)), .62); close('f05_nape_and_burn', 'B_Head', (0, 0, 0), ((-90, 0), (-135, 5), (180, 0)), .45)
close('f06_fleece_tubes', 'B_Spine2', (-.05, -.02, .05), ((-40, 5), (0, -5)), .60); close('f07_hand_mitten', 'B_L_Hand', (0, -.06, 0), ((90, 5), (20, 5), (180, 5)), .28)
close('f08_studs_cuff', 'B_L_Forearm', (0, -.05, 0), ((60, 25), (0, 10)), .32); close('f09_brows', 'B_Head', (0, .03, .1), ((0, 0), (-35, 0)), .26); close('f10_limbs', 'B_Pelvis', (0, .05, 0), ((0, 0), (-90, 0)), 1.40, size=(460, 560))
film('f11_hit', 'Hit', 'right', (2, 4, 6, 9, 13)); film('f12_death_legs', 'Death', 'right', (12, 17, 18, 19, 21), 1.6, (0, .55, -.3)); film('f13_run', 'Jog', 'right', (0, 5, 10, 15, 19), 1.7); film('f14_fidget', 'Fidget', 'q2', (10, 20, 40, 52), 1.5, (0, .7, 0))
# second round: before = the mesh and the clips of STOP A
FIG = dict(before=Fig(W / 'stop_a_state/mm7_m302_c.glb'), after=NEW)
close('f19_limbs_native', 'B_Pelvis', (0, .05, 0), ((0, 0), (-90, 0)), 1.40, size=(460, 560)); film('f20_beard_gravity', 'Death', 'right', (12, 14, 16, 17, 19, 36), 1.6, (0, .55, -.3)); film('f21_dead_time', 'Attack', 'left', (24, 26, 28, 30, 32, 34)); film('f22_hit_leg', 'Hit', 'right', (4, 6, 8, 10, 12))
close('f24_fleece', 'B_Spine2', (0, .10, 0), ((-45, 0), (-90, 0), (180, 0)), .62); close('f25_boots', 'B_L_Calf', (0, -.10, 0), ((0, 0), (90, 0), (-45, 0)), .52); close('f26_temple_gap', 'B_Head', (0, -.02, .05), ((0, 0), (30, 15)), .34); film('f28_corpse_feet', 'Dead', 'left', (0,), 1.2, (0, .3, .1))
import stop_a as A
H = {'before': None, 'after': A.High(P / 'export/mm7_m302_c.glb')}; X, N = H['after'].pose(H['after'].at('Standing', 0)); f = H['after']; q = f.at('Standing', 0)['B_Head'][:3, 3]; sheet([[label(shot(X, N, f.F, f.col, cam(a, 0, q, .5, 1.4), (420, 420)), f'after detailed {a}/0') for a in (0, -90, -135, 180)]], OUT / 'f23_cap_after.jpg')
