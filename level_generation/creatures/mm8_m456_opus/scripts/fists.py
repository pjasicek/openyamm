"""Both fists of the stand, close, from the workshop's data (picture turned to the game's side): fists.py out.png [grip.json]"""
import json, sys
from posed import *
G = json.loads(Path(sys.argv[2] if len(sys.argv) > 2 else P / 'scripts/grip.json').read_text()); R = BR[None].copy(); THUMB['R'] = np.array(G['base']); fingers(R, 'R', np.array(G['hinge'])[None])
L = json.loads((P / 'scripts/fist_free.json').read_text()) if (P / 'scripts/fist_free.json').exists() else None
if L: THUMB['L'] = np.array(L['base']); fingers(R, 'L', np.array(L['hinge'])[None])
p = fk(R, Bp[0][None]); o = []
for s in 'RL':
    wr, F_, A_, N_ = g['hand' + s]; c = p[0, ix[f'B_{s}_Hand']] + F_ * .075; row = []
    for d in (N_, -N_, F_ * .8 + N_ * .6, A_ + F_ * .3, A_ * .6 + N_ * .6 + F_ * .5): row.append(shot.small(shot.view(meshes(R[0], p[0], props=s == 'R', only=(f'Hand.{s}', f'Forearm.{s}')), d, up=A_ if abs(unit(d) @ A_) < .9 else -F_, center=c, wide=.20, h=1000))[:, ::-1])
    o.append(shot.hcat(row))
shot.save(shot.vcat(o), sys.argv[1])
