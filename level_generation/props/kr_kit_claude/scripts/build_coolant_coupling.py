"""kr_coolant_coupling (route BP): a coolant coupling of intended view d03_v4 (the Fin crown, four near the corners):
a squat horizontal flanged cylinder with rib rings and a cyan sight-glass band, in two saddles on a chamfered plinth,
an elbow at each end bending down into a floor flange, a small valve wheel on top, four icicles under the elbows.
Long axis along x. About 728 x 300 x 412. Writes work/kr_coolant_coupling/geometry.glb and glow.json (the band).
Usage: blender -b --factory-startup --python build_coolant_coupling.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AZ = 244.0                                      # the body's axis height
B.reset()
body = B.revolve_x('body', [(-236, 0), (-236, 96), (-224, 150), (-200, 150), (-196, 132), (-120, 132), (-116, 142),
                            (-96, 142), (-92, 132), (-50, 132), (-48, 122), (48, 122), (50, 132), (92, 132),
                            (96, 142), (116, 142), (120, 132), (196, 132), (200, 150), (224, 150), (236, 96),
                            (236, 0)], 40, zc=AZ)
plinth = B.box('plinth', -240, -136, 0, 240, 136, 56)
B.finish_solid(plinth, bevel=6.0)
B.boolean(body, plinth, 'UNION')
for sx in (-1, 1):
    saddle = B.box('saddle', min(sx * 96, sx * 160), -118, 50, max(sx * 96, sx * 160), 118, 196)
    B.boolean(body, saddle, 'UNION')
    path = (B.line((sx * 220, 0, AZ), (sx * 240, 0, AZ), 1)
            + B.arc((sx * 240, 0, AZ - 64), 64, 90, 0, 8, u=(sx, 0, 0), v=(0, 0, 1))[1:]
            + B.line((sx * 304, 0, AZ - 64), (sx * 304, 0, 2), 3)[1:])
    B.boolean(body, B.sweep('elbow', path, 60, 24), 'UNION')
    flange = B.revolve_z('floor_flange', [(0, 0), (84, 0), (84, 18), (66, 26), (0, 26)], 32)
    B.place(flange, loc=(sx * 304, 0, 0))
    B.boolean(body, flange, 'UNION')
    collar = B.revolve_z('collar', [(0, 84), (72, 84), (72, 104), (0, 104)], 32)
    B.place(collar, loc=(sx * 304, 0, 0))
    B.boolean(body, collar, 'UNION')
stem = B.cylinder_rings('stem', 16, 360, 400, 12, 64, centre=(156, 0))
B.boolean(body, stem, 'UNION')
B.finish_solid(body, bevel=0)
wheel = B.torus('wheel', 42, 7, 28, 8)
B.place(wheel, loc=(156, 0, 400))
for spoke in (B.box('spoke', 156 - 42, -5, 396, 156 + 42, 5, 404), B.box('spoke', 151, -42, 396, 161, 42, 404)):
    B.boolean(wheel, spoke, 'UNION')
B.finish_solid(wheel, bevel=0)
icicles = []
for sx in (-1, 1):
    for y, length in ((-28, 58), (30, 44)):
        icicle = B.revolve_z('icicle', [(0, AZ - 60 - length), (9, AZ - 60 - 6), (11, AZ - 50), (0, AZ - 46)], 8)
        B.place(icicle, loc=(sx * 236, y, 0))
        B.finish_solid(icicle, bevel=0)
        icicles.append(icicle)
objs = [body, wheel] + icicles
B.write_glow('kr_coolant_coupling', [{'what': 'sight glass band', 'box': [-47, -123, AZ - 123, 47, 123, AZ + 123]}],
             objs)
B.export(os.path.join(KIT, 'work', 'kr_coolant_coupling', 'geometry.glb'), objs)
