"""The wind-up from the player's eye (1.65 m high, 1.9 m away): windup.py -> review/stopa/windup_player.png; the cast and the corpse beside it: cast_player.png, corpse.png."""
from posed import *
c = np.load(P / 'work/clips.npz'); eye = lambda n, f: shot.small(shot.view(meshes(c[n + '|R'][f], c[n + '|p'][f]), shot.DIR['front'], center=(0, -.2, 1.05), wide=2.6, h=1200, persp=((0, -2.6, 1.65), (0, 0, 1.15), 62), ao=6))
shot.save(shot.vcat([shot.hcat([eye('Attack', f) for f in fs]) for fs in ((4, 6, 8, 10), (12, 13, 14, 15), (16, 17, 18, 20))]), P / 'review/stopa/windup_player.png')
shot.save(shot.vcat([shot.hcat([eye('Cast', f) for f in fs]) for fs in ((6, 10, 13, 15), (17, 20, 24, 32))]), P / 'review/stopa/cast_player.png')
R, p = c['Dead|R'][0], c['Dead|p'][0]; o = p[ix['B_Spine']] * [1, 1, 0] + [0, 0, .25]; ms = meshes(R, p); shot.save(shot.vcat([shot.hcat([shot.small(shot.view(ms, d, center=o, wide=w, h=1400, ao=10)) for d in q]) for q, w in ((((0, -1, .35), (0, 1, .35), (0, -.02, 1)), 2.1), (((1, -.2, .5), (-1, -.2, .5), (-.5, .7, .6)), 1.5))]), P / 'review/stopa/corpse.png')
