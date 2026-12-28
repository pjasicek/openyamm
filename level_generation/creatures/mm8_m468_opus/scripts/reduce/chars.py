"""The vampire for film.py, cmp.py and tri.py (runs from work/private_game). views: (moment, degrees turned from the camera, tier, corpse). SET=motion: ten moments of the claw blow."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 1, 0), ss=('F_Stand', 90, 1, 0), sb=('F_Stand', 180, 1, 0), sq=('F_Stand', 330, 1, 0), wk=('F_Walk', 0, 1, 0), ws=('F_Walk', 90, 1, 0), rn=('F_Run', 330, 1, 0), sp=('F_Sprint', 90, 1, 0), aw=('F_Wind', 0, 1, 0), at=('F_Attack', 0, 1, 0), ab=('F_Attack', 90, 1, 0), ca=('F_Cast', 0, 1, 0), dh=('F_Death', 0, 1, 0), dl=('F_Death2', 330, 1, 0), dd=('F_Dead', 0, 1, 1), af=('F_Stand', 330, 0, 0), cf=('F_Stand', 330, 2, 0))
CH = {'mm8_m468': dict(world='mm8', actor=142, ids=(52, 53, 54), scale=114.479, dir=R + 'mm8_m468_opus', views=V, moments=dict(F_Stand=('Standing', .5), F_Walk=('Walking', .333), F_Run=('Running', .1), F_Sprint=('Sprint', .1), F_Wind=('Attack', .3), F_Attack=('Attack', .5), F_Cast=('Cast', .6), F_Death=('Death', .5), F_Death2=('Death', 1.2), F_Dead=('Dead', .5)))}
SPOT = {'mm8': ('out08.odm', -18200., 13400., 2400.)}
import os
if os.environ.get('SET') == 'motion':
    c = CH['mm8_m468']; fr = (2, 5, 8, 11, 13, 15, 17, 20, 25, 32); c['moments'] = {f'F_A{f:02d}': ('Attack', f / 30) for f in fr}; c['views'] = {f'a{f:02d}': (f'F_A{f:02d}', 30, 1, False) for f in fr}
