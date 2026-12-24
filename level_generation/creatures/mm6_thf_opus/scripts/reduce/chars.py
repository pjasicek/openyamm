"""Per character: world, file, monster ids of the tiers a/b/c, scale, weapon files, frozen moments, views (slot: moment, degrees turned from the camera, tier, corpse)."""
import sys; R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 0, 0), sq=('F_Stand', 35, 0, 0), ss=('F_Stand', 90, 0, 0), sb=('F_Stand', 180, 0, 0), wk=('F_Walk', 90, 0, 0), rn=('F_Run', 90, 0, 0), rb=('F_Run', 150, 0, 0), at=('F_Attack', 0, 0, 0), ab=('F_Attack', 180, 0, 0), dh=('F_Death', 90, 0, 0), dd=('F_Dead', 90, 0, 1))
CH = {'mm6_thf': dict(world='mm6', actor=255, ids=(637, 638, 639), scale=93.26, dir=R + 'mm6_thf_opus', weapons=(), views=V, moments=dict(F_Stand=('Standing', .5), F_Walk=('Walk2', .28), F_Run=('Running', .1), F_Attack=('Attack2', .45), F_Death=('Death', .9), F_Dead=('Dead', .2)))}
SPOT = {'mm6': ('oute3.odm', 9000., 2700., 160.)}      # flat, x east along the line, camera south of it looking north
import os
_c = CH['mm6_thf']      # VIEWS=death or shirt: other frozen frames for close pictures
if os.environ.get('VIEWS') == 'death': _c['moments'] = {f'F_D{f}': ('Death', f * 1.25 / 38) for f in (16, 19, 21, 24, 29)}; _c['views'] = {f'd{f}{k}': (f'F_D{f}', t, 0, 1) for k, t in (('f', 0), ('r', 90), ('l', 270), ('b', 180)) for f in (16, 19, 21, 24, 29)}
if os.environ.get('VIEWS') == 'shirt': _c['moments'] = {f'F_A{f}': ('Attack2', f * .74 / 44) for f in (10, 16, 22, 28, 34)}; _c['views'] = {f'a{f}{k}': (f'F_A{f}', t, 0, 0) for k, t in (('b', 180), ('l', 145), ('r', 215)) for f in (10, 16, 22, 28, 34)}
if os.environ.get('VIEWS') == 'under': _c['moments'] = dict(F_S=('Standing', .5), F_A=('Attack2', 22 * .74 / 44)); _c['views'] = {f'{n}{t}': (f, t, 0, 0) for n, f in (('s', 'F_S'), ('a', 'F_A')) for t in (0, 35, 180, 215, 145)}

STRIP = dict(Attack=(.12, .22, .30, .375, .45, .60), Attack2=(.12, .22, .28, .34, .42, .56), AttackRanged=(.12, .25, .35, .417, .50, .64), Hit=(.06, .14, .24, .36, .50, .66))
if os.environ.get('VIEWS') in STRIP: _k = os.environ['VIEWS']; _c['moments'] = {f'F_{i}': (_k, s) for i, s in enumerate(STRIP[_k])}; _c['views'] = {f'c{i}{k}': (f'F_{i}', t, 0, 0) for k, t in (('f', 0), ('s', 90)) for i in range(6)}
if os.environ.get('VIEWS') == 'look': _c['moments'] = {f'F_{i}': (f'Look{i}', .5) for i in range(6)}; _c['views'] = {f'l{i}{"abc"[t]}': (f'F_{i}', 0, t, 0) for t in range(3) for i in (range(6) if t == 0 else range(3 * t - 2, 3 * t - 0))}
if os.environ.get('VIEWS') == 'dead': _c['moments'] = {'F_X': ('Dead', .5)}; _c['views'] = {f'x{t}{"abc"[k]}': ('F_X', t, k, 1) for k, q in ((0, (0, 90, 180, 270)), (1, (45, 225)), (2, (135, 315))) for t in q}
