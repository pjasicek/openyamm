"""What the game leaves out (back faces) in magenta, export, Standing frame 0, part colours: hole_look.py <out.png>"""
from stage import *
import sys
s = Stage(P / 'export/mm6_natf.glb', {'LeafShield': P / 'export/mm6_natf_shield_astra.glb', 'ForearmBlade': P / 'export/mm6_natf_blade_astra.glb'}).load('Standing')
V, F, c = s.scene(0, keep=[])
CAM = [(0, -25, (0, 0, 1.55), .45), (0, 10, (0, 0, 1.55), .45), (30, -10, (0, 0, 1.55), .45), (-60, -25, (.1, 0, .85), .55), (60, -10, (.1, 0, .85), .55), (120, -10, (0, 0, .85), .6), (-120, -10, (0, 0, .85), .6), (120, -25, (-.2, 0, 1.45), .5), (-60, 0, (-.1, 0, .95), .6)]
board([view(V, F, c, a, e, at=at, size=z, res=620, wh=1, ss=2, cull=True) for a, e, at, z in CAM], 3, sys.argv[1], [f'{a} {e}' for a, e, _, _ in CAM])
