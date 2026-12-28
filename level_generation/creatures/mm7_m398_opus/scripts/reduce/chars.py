"""The skeleton warrior for film.py, cmp.py and tri.py (copies from mm6_mfp_opus/scripts/reduce, runs from work/private_game). views: (moment, degrees turned from the camera, tier, corpse)."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 1, 0), ss=('F_Stand', 90, 1, 0), sb=('F_Stand', 180, 1, 0), sq=('F_Stand', 330, 1, 0), wk=('F_Walk', 0, 1, 0), ws=('F_Walk', 90, 1, 0), rn=('F_Run', 330, 1, 0), sp=('F_Sprint', 90, 1, 0), aw=('F_Wind', 0, 1, 0), at=('F_Attack', 0, 1, 0), ab=('F_Attack', 90, 1, 0), ar=('F_Attack', 180, 1, 0), dh=('F_Death', 0, 1, 0), dl=('F_Death2', 330, 1, 0), dd=('F_Dead', 0, 1, 1), af=('F_Stand', 330, 0, 0), cf=('F_Stand', 330, 2, 0))
CH = {'mm7_m398': dict(world='mm7', actor=142, ids=(397, 398, 399), scale=125.67, dir=R + 'mm7_m398_opus', views=V, moments=dict(F_Stand=('Standing', .5), F_Walk=('Walking', .333), F_Run=('Running', .1), F_Sprint=('Sprint', .1), F_Wind=('Attack', .4), F_Attack=('Attack', .767), F_Death=('Death', .4), F_Death2=('Death', .6), F_Dead=('Dead', .5)))}
SPOT = {'mm7': ('out08.odm', -18200., 13400., 2400.)}
import os
if os.environ.get('SET') == 'motion':      # ten moments of the blow from the victim's side, for blow_sheet.py
    c = CH['mm7_m398']; fr = (3, 8, 13, 18, 21, 23, 25, 28, 33, 40); c['moments'] = {f'F_A{f:02d}': ('Attack', f / 30) for f in fr}; c['views'] = {f'a{f:02d}': (f'F_A{f:02d}', 30, 1, False) for f in fr}
