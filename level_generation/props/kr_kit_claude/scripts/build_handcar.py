"""kr_handcar (route BP): a halt's handcar after painting p03: a flat cart deck of bone-white plates on four
bronze wheels with axles, a pump pedestal in the middle and a long lever with a brass ball, 768 long, 384 wide and
320 tall at the ball. The rail fence round the deck is plain bronze rods added at export (props.json `rods`, written
here into work/kr_handcar/rods.json in map units). Writes work/kr_handcar/geometry.glb.
Usage: blender -b --factory-startup --python build_handcar.py"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(KIT, 'work', 'kr_handcar')
B.reset()
deck = B.box('deck', -372, -176, 72, 372, 176, 102)
B.boolean(deck, B.box('skirt', -330, -140, 48, 330, 140, 74), 'UNION')
parts = []
for sx in (-1, 1):
    for sy in (-1, 1):
        y0 = sy * 150
        # A wheel: a disc along Y (revolve about X turned into Y by building it as a prism of a 20-gon in XZ).
        ring = [(sx * 250 + 50 * math.cos(2 * math.pi * k / 20), 50 + 50 * math.sin(2 * math.pi * k / 20))
                for k in range(20)]
        w = B.prism_xz(f'wheel{sx}{sy}', ring, min(y0, y0 + sy * 22), max(y0, y0 + sy * 22))
        hub = [(sx * 250 + 16 * math.cos(2 * math.pi * k / 10), 50 + 16 * math.sin(2 * math.pi * k / 10))
               for k in range(10)]
        h = B.prism_xz('hub', hub, min(y0 + sy * 18, y0 + sy * 30), max(y0 + sy * 18, y0 + sy * 30))
        B.boolean(w, h, 'UNION')
        parts.append(w)
    axle = [(sx * 250 + 8 * math.cos(2 * math.pi * k / 8), 50 + 8 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    parts.append(B.prism_xz(f'axle{sx}', axle, -150, 150))
ped = B.prism_xz('pedestal', [(-56, 100), (56, 100), (34, 196), (-34, 196)], -44, 44)
parts.append(ped)
pivot = B.prism_xz('pivot', [(14 * math.cos(2 * math.pi * k / 12), 206 + 14 * math.sin(2 * math.pi * k / 12))
                             for k in range(12)], -30, 30)
parts.append(pivot)
B.union_all(deck, parts)
# The lever (a square rod tilted up toward +X) and its ball.
a = math.radians(38)
L = 150.0
lever = B.prism_xz('lever', [(-8, 200), (8, 200), (8 + L * math.cos(a), 200 + L * math.sin(a)),
                             (-8 + L * math.cos(a) - 2, 200 + L * math.sin(a) + 4)], -7, 7)
ball = B.revolve_z('ball', [(0, -16), (11, -13), (16, 0), (11, 13), (0, 16)], 12)
for v in ball.data.vertices:
    v.co.x += L * math.cos(a) + 4
    v.co.z += 200 + L * math.sin(a) + 18
B.boolean(lever, ball, 'UNION')
B.boolean(deck, lever, 'UNION')
B.finish_solid(deck, bevel=2.5)
lo, hi = B.bounds([deck])
B.export(os.path.join(OUT, 'geometry.glb'), [deck])
# The fence: posts and two rails round the deck, open in the middle of both long sides (p03: a rail fence).
rods = []
top, mid, base = 214.0, 162.0, 102.0
xs = [-360, -200, -60]
for sy in (-1, 1):
    y = sy * 164
    for side in (-1, 1):
        pts = [side * x for x in xs]
        for x in pts:
            rods.append([[x, y, base], [x, y, top], 5])
        rods.append([[pts[0], y, top], [pts[-1], y, top], 4])
        rods.append([[pts[0], y, mid], [pts[-1], y, mid], 3.5])
for sx in (-1, 1):
    x = sx * 360
    rods.append([[x, -164, top], [x, 164, top], 4])
    rods.append([[x, -164, mid], [x, 164, mid], 3.5])
    rods.append([[x, 0, base], [x, 0, top], 5])
json.dump({'rods': rods, 'height': hi.z - lo.z}, open(os.path.join(OUT, 'rods.json'), 'w'), indent=1)
print('HANDCAR height', hi.z - lo.z, 'rods', len(rods))
