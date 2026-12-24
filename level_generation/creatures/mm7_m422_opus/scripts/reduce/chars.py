"""The vampire for film.py and cmp.py: world, monster ids of the tiers, scale, frozen moments, views (moment, degrees turned from the camera, tier, corpse)."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 0, 0), ss=('F_Stand', 90, 0, 0), sb=('F_Stand', 180, 0, 0), wk=('F_Walk', 90, 0, 0), rn=('F_Run', 90, 0, 0), rb=('F_Run', 150, 0, 0), at=('F_Attack', 0, 0, 0), ab=('F_Attack', 180, 0, 0), dh=('F_Death', 90, 0, 0), dd=('F_Dead', 90, 0, 1), bf=('F_Stand', 0, 1, 0), bb=('F_Stand', 180, 1, 0), cf=('F_Stand', 0, 2, 0), cb=('F_Stand', 180, 2, 0))
CH = {'mm7_m422': dict(world='mm7', actor=142, ids=(415, 416, 417), scale=119.3, dir=R + 'mm7_m422_opus', weapons=(), views=V, moments=dict(F_Stand=('Standing', .5), F_Walk=('Walking', .2), F_Run=('Jog', .3), F_Attack=('Attack', .7), F_Death=('Death', .8), F_Dead=('Dead', .5)))}
SPOT = {'mm7': ('out08.odm', -18200., 13400., 2400.)}      # flat, x east along the line, camera south of it looking north
