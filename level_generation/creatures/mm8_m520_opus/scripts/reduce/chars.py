"""The cyclops for film.py, lodsheet.py and geomgate.py (runs from work/private_game). views: (moment, degrees turned from the camera, tier, corpse)."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 0, 0), ss=('F_Stand', 90, 0, 0), sb=('F_Stand', 180, 0, 0), sq=('F_Stand', 330, 0, 0), wk=('F_Walk', 330, 0, 0), ws=('F_Walk', 90, 0, 0), rn=('F_Run', 60, 0, 0), ap=('F_Pick', 40, 0, 0), at=('F_Attack', 0, 0, 0), ab=('F_Attack', 90, 0, 0), ar=('F_Attack', 200, 0, 0), dh=('F_Death', 0, 0, 0), dl=('F_Death2', 330, 0, 0), dd=('F_Dead', 0, 0, 1), bf=('F_Stand', 330, 1, 0), bb=('F_Stand', 160, 1, 0), cf=('F_Stand', 330, 2, 0), cb=('F_Stand', 160, 2, 0))
CH = {'mm8_m520': dict(world='mm8', actor=142, ids=(91, 92, 93), scale=(127.474,) * 3, dir=R + 'mm8_m520_opus', views=V, moments=dict(F_Stand=('Standing', .667), F_Walk=('Walking', .333), F_Run=('Running', .2), F_Pick=('Attack', .267), F_Attack=('Attack', .633), F_Death=('Death', .433), F_Death2=('Death', .9), F_Dead=('Dead', 0.)))}
SPOT = {'mm8': ('out08.odm', -18200., 13400., 2400.)}
import os
if os.environ.get('ROCK'):      # the pickup, f2 to f9, from the front and from his side
    V = {f'{w}{f}': (f'F_R{f}', t, 0, 0) for w, t in (('f', 20), ('s', 90)) for f in range(2, 10)}; CH['mm8_m520'].update(views=V, moments={f'F_R{f}': ('Attack', f / 30) for f in range(2, 10)})
