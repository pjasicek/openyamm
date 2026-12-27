"""Both shoulders at rest and with the arm at its highest: shoulder_pics.py -> review/stopa/shoulders.png. Rows: stand, wind-up of the attack, the pushing hand of the cast, the look round of the fidget."""
from posed import *
c = np.load(P / 'work/clips.npz'); rows = []
hi_ = lambda n, s: int(c[n + '|p'][:, ix[f'B_{s}_Forearm']][:, 2].argmax())
for n, f in (('Standing', 0), ('Attack', hi_('Attack', 'R')), ('Attack', hi_('Attack', 'L')), ('Cast', 17)):
    R, p = c[n + '|R'][f], c[n + '|p'][f]; o = p[ix['B_Spine1']] + [0, 0, .06]; ms = meshes(R, p); rows.append(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=o, wide=.62, h=1000, ao=8)) for d in ('front', 'right', 'qbr', 'back', 'qb', 'left')])); print(n, f)
shot.save(shot.vcat(rows), P / 'review/stopa/shoulders.png')
