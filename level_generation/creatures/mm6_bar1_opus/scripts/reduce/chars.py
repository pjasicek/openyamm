"""The swordswoman for film.py and cmp.py (runs from work/private_game). views: (moment, degrees turned from the camera, tier, corpse)."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 0, 0), ss=('F_Stand', 90, 0, 0), sb=('F_Stand', 180, 0, 0), sq=('F_Stand', 330, 0, 0), wk=('F_Walk', 90, 0, 0), jg=('F_Jog', 330, 0, 0), sp=('F_Sprint', 90, 0, 0), a1=('F_AtkUp', 0, 0, 0), a2=('F_AtkUp', 200, 0, 0), a3=('F_AtkHit', 0, 0, 0), a4=('F_AtkHit', 90, 0, 0), c1=('F_CastUp', 0, 0, 0), c2=('F_CastOut', 90, 0, 0), ht=('F_Hit', 0, 0, 0), dh=('F_Death', 30, 0, 0), dd=('F_Dead', 90, 0, 1), bf=('F_Stand', 330, 1, 0), bb=('F_Stand', 180, 1, 0), cf=('F_Stand', 330, 2, 0))
M = dict(F_Stand=('Standing', .5), F_Walk=('Walking', .2), F_Jog=('Jog', .133), F_Sprint=('Sprint', .4), F_AtkUp=('Attack', .433), F_AtkHit=('Attack', .6), F_CastUp=('Cast', .433), F_CastOut=('Cast', .633), F_Hit=('Hit', .167), F_Death=('Death', .533), F_Dead=('Dead', .0))
import os
if os.environ.get('VIEWS') == 'sky':      # walk and run from four sides with nothing but sky behind (film.py option sky=1): holes at belt, armpit and fur edge
    T = dict(Walking=(0., .2, .367, .567), Jog=(0., .133, .3, .433), Sprint=(0., .1, .233, .367)); V = {}; M = {}
    for a, (n, t) in zip('wjs', T.items()):
        for i, q in enumerate(t): M[f'F_{a}{i}'] = (n, q); V[f'{a}{i}'] = (f'F_{a}{i}', (0, 90, 180, 270)[i], 0, 0)
CH = {'mm6_bar1': dict(world='mm6', actor=255, ids=(478, 479, 480), scale=98.9, dir=R + 'mm6_bar1_opus', views=V, moments=M)}
SPOT = {'mm6': ('oute3.odm', 9000., 2700., 160.)}      # flat, x east along the line, camera south of it looking north
