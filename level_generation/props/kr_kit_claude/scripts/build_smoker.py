"""kr_smoker (route BP): the hive smoker of intended view d05_v3 (three on the Apiary's dance floor): a squat flared
bronze furnace with four arched buttress feet and arched niches between them, a collar, a drum (its smoke holes are
painted), a flared rim round a shallow open top whose grate glows with embers, and two loop handles at its sides.
About 446 x 412 x 372. Writes work/kr_smoker/geometry.glb and glow.json (the grate).
Usage: blender -b --factory-startup --python build_smoker.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B.reset()
body = B.revolve_z('smoker', [(0, 0), (200, 0), (206, 8), (204, 20), (192, 30), (170, 52), (150, 84), (136, 116),
                              (130, 146), (134, 152), (134, 172), (116, 180), (112, 190), (110, 330), (118, 340),
                              (124, 352), (124, 364), (116, 372), (104, 370), (98, 358), (96, 340), (0, 336)], 40)
# Arched niches between the feet (cut first, so the feet stand proud of them).
ARCH = [(52, -10), (52, 64)] + [(52 * math.cos(math.radians(a)), 64 + 52 * math.sin(math.radians(a)))
                               for a in range(20, 161, 20)] + [(-52, 64), (-52, -10)]
for k in range(4):
    niche = B.prism_yz('niche', ARCH, 150, 230)
    B.place(niche, rot=(0, 0, 90 * k))
    B.boolean(body, niche)
for k in range(4):
    foot = B.prism_xz('foot', [(96, 0), (214, 0), (214, 26), (196, 40), (150, 96), (132, 150), (96, 150)], -24, 24)
    B.place(foot, rot=(0, 0, 45 + 90 * k))
    B.boolean(body, foot, 'UNION')
for side in (0, 180):
    path = B.line((100, 0, 160), (119, 0, 167), 1) + B.arc((146, 0, 225), 64, -115, 115, 18)[1:] + \
        B.line((119, 0, 283), (98, 0, 286), 1)[1:]
    handle = B.sweep('handle', path, 13, 12)
    B.place(handle, rot=(0, 0, side))
    B.boolean(body, handle, 'UNION')
B.finish_solid(body, bevel=0)
B.write_glow('kr_smoker', [{'what': 'ember grate', 'box': [-97, -97, 334, 97, 97, 338.5], 'up': 0.9}], [body])
B.export(os.path.join(KIT, 'work', 'kr_smoker', 'geometry.glb'), [body])
