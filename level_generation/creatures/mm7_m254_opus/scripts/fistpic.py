"""Fist of the rigged mesh from four sides: fistpic.py out.png; finger angles from posed.FIST or scripts/fist.json"""
import sys
from posed import *
R = BR[None].copy(); s = 'L'; F = json.loads((P / 'scripts/fist.json').read_text()) if (P / 'scripts/fist.json').exists() else None
fingers(R, s, np.array(F['hinge'], float), np.array(F['base'], float)) if F else fingers(R, s, np.array(FIST, float)); rolls(R); halves(R); v = skin(R, fk(R, Bp[:1]))[0]; h = ix['B_L_Hand']; H = BR[h]; c = Bp[h] - H[:, 0] * .07; sel = np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Hand.L', 'Bracer.L')]); ff = FC[sel[FC].all(1)]
shot.save(shot.hcat([shot.small(shot.view([(v, ff, MATS[sel[FC].all(1)])], d, up=-H[:, 0] * -1, center=c, wide=.26, h=1100)) for d in (H[:, 2], -H[:, 2], H[:, 1], -H[:, 1], -H[:, 0] + .01 * H[:, 2])]), sys.argv[1])
