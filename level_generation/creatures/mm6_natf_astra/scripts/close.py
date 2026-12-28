"""Close clay pictures from the exported file, Standing frame 0: close.py <out.png> <what> with what = head, hip, shoulder, arm, hands, legs, shield; grey"""
from stage import *
import sys
out, what = sys.argv[1:3]; col = len(sys.argv) > 3
s = Stage(P / 'export/mm6_natf.glb', {'LeafShield': P / 'export/mm6_natf_shield_astra.glb', 'ForearmBlade': P / 'export/mm6_natf_blade_astra.glb'}).load('Standing'); pt = lambda n: s.point(n, 0)
SET = {'head': ((0, 0, 1.62), .50, (0, -35, -90, 180, 35, 90), 0, []), 'hip': ((0, 0, .93), .62, (0, -45, -90, 180, 45, 90), 0, ['ForearmBlade']), 'shoulder': (tuple(pt('B_R_UpperArm') + [0, 0, -.02]), .5, (0, -45, -90, -135, 180, 45), 5, []),
 'arm': (tuple(pt('B_R_Hand') * .6 + pt('B_R_Forearm') * .4), .45, (0, -45, -90, -135, 180, 60), 0, ['ForearmBlade']), 'handR': (tuple(pt('B_R_Hand') + [0, 0, -.06]), .26, (0, -60, -120, 180, 120, 60), 0, ['ForearmBlade']), 'handL': (tuple(pt('B_L_Hand')), .30, (0, -60, -120, 180, 120, 60), 10, ['LeafShield']),
 'legs': ((0, 0, .42), .95, (0, -45, -90, 180, 45, 90), 0, []), 'chest': ((0, 0, 1.36), .55, (0, -45, -90, 180, 45, 90), 10, [])}
at, size, az, el, keep = SET[what]; board([s.pic(0, a, el, at=at, size=size, res=620, wh=1, ss=2, keep=keep, mono=not col) for a in az], 3, out, [f'{a}' for a in az])
