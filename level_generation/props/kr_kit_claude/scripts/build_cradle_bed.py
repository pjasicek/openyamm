"""kr_cradle_bed (route BP): the Cradle's bed of painting p01, built where the fifteen rows expect it
(cradle/build_cradle.py: R_OUT 280, R_IN 236, rim 112, soil 92): a ring wall with a plinth band and a rounded top, the
soil disc, the arm's ceramic pedestal behind right, and the lamp post with its lantern cap on the rim front left
(intended view first_v6; the lantern's glass and the arm are separate parts). Writes work/kr_cradle_bed/geometry.glb.
Usage: blender -b --factory-startup --python build_cradle_bed.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R_OUT, R_IN, H_RIM, H_SOIL = 280.0, 236.0, 112.0, 92.0
B.reset()
ring = B.revolve_z('ring', [(R_IN, 0), (R_OUT, 0), (R_OUT, 18), (R_OUT - 6, 24), (R_OUT - 7, 100), (R_OUT - 12, 109),
                            (R_OUT - 20, H_RIM), (R_IN + 12, H_RIM), (R_IN + 4, 108), (R_IN, 100)], 64, closed=True)
soil = B.revolve_z('soil', [(0, H_SOIL - 30), (R_IN + 2, H_SOIL - 30), (R_IN + 2, H_SOIL), (40, H_SOIL + 3),
                            (0, H_SOIL + 3)], 64)
# The lamp on its post on the rim, front left (intended view first_v6): the post and the lantern's cap; the glass
# between them is the row's lens part (build_cradle.py LENS).
PA = math.radians(250)
PX, PY = (R_IN + R_OUT) / 2 * math.cos(PA), (R_IN + R_OUT) / 2 * math.sin(PA)
post = B.revolve_z('post', [(0, H_RIM - 4), (14, H_RIM - 4), (14, H_RIM + 8), (7, H_RIM + 12), (7, H_RIM + 54),
                            (12, H_RIM + 56), (12, H_RIM + 60), (0, H_RIM + 60)], 10)
cap = B.revolve_z('cap', [(0, H_RIM + 88), (15, H_RIM + 88), (15, H_RIM + 92), (6, H_RIM + 102), (3, H_RIM + 108),
                          (0, H_RIM + 108)], 10)
for ob in (post, cap):
    for v in ob.data.vertices:
        v.co.x += PX
        v.co.y += PY
# The arm's base column on the rim, behind and to the right (+X, +Y at 50 degrees): the arm's two parts pivot on it.
A0 = math.radians(50)
BX, BY = (R_IN + R_OUT) / 2 * math.cos(A0), (R_IN + R_OUT) / 2 * math.sin(A0)
column = B.revolve_z('column', [(0, H_RIM - 6), (46, H_RIM - 6), (46, H_RIM + 30), (40, H_RIM + 42), (28, H_RIM + 47),
                                (0, H_RIM + 48)], 20)
for v in column.data.vertices:
    v.co.x += BX
    v.co.y += BY
B.boolean(ring, column, 'UNION')
B.finish_solid(soil, bevel=0)
B.boolean(ring, post, 'UNION')
B.finish_solid(ring, bevel=2.0)
B.finish_solid(cap, bevel=0)
B.export(os.path.join(KIT, 'work', 'kr_cradle_bed', 'geometry.glb'), [ring, soil, cap])
