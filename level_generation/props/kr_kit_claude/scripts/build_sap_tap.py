"""kr_sap_tap (route BP): the sap tap of intended view d06_v3 (the Sap cistern's west wall): a riveted verdigris flange
disc flat on the wall, a thick spout curving down with a small cross handle on its bend, a bone-white bowl of glowing
amber sap on the floor under it and a thin amber stream between them. Back flat at y = +128 (Blender +y is the back);
the front faces -y. About 264 x 262 x 416. Writes work/kr_sap_tap/geometry.glb and glow.json (sap surface, stream).
Usage: blender -b --factory-startup --python build_sap_tap.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B.reset()
BACK, CZ, BY = 128.0, 304.0, -10.0           # wall plane, the flange's centre height, the bowl's centre (y)
flange = B.revolve_y('flange', [(0, BACK), (112, BACK), (112, 118), (104, 110), (94, 108), (92, 102), (50, 100),
                                (44, 94), (34, 86), (0, 84)], 48, centre=(0, 0, CZ))
path = (B.line((0, 92, CZ), (0, 30, CZ), 4) + B.arc((0, 30, CZ - 40), 40, 90, 0, 8, u=(0, -1, 0), v=(0, 0, 1))[1:]
        + B.line((0, BY, CZ - 40), (0, BY, 226), 3)[1:] + [(0, BY, 219)])
radii = [22] * (len(path) - 1) + [27]
spout = B.sweep('spout', path, 22, 16, radii=radii)
stem = B.cylinder_rings('stem', 7, 312, 352, 10, 64, centre=(0, 16))
bar_x = B.box('bar_x', -34, 9, 346, 34, 23, 357)
bar_y = B.box('bar_y', -7, -18, 346, 7, 50, 357)
for part in (spout, stem, bar_x, bar_y):
    B.boolean(flange, part, 'UNION')
B.finish_solid(flange, bevel=0)
bowl = B.revolve_z('bowl', [(0, 0), (74, 0), (78, 6), (74, 14), (56, 22), (46, 34), (42, 58), (48, 72), (70, 90),
                            (100, 106), (118, 118), (124, 126), (123, 134), (116, 136), (110, 130), (90, 124),
                            (50, 120), (0, 119)], 48)
B.place(bowl, loc=(0, BY, 0))
B.finish_solid(bowl, bevel=0)
sap = B.revolve_z('sap', [(0, 121), (112, 121), (112, 127), (0, 127)], 48)
B.place(sap, loc=(0, BY, 0))
B.finish_solid(sap, bevel=0)
stream = B.cylinder_rings('stream', 8, 124, 224, 12, 34, centre=(0, BY))
B.finish_solid(stream, bevel=0)
objs = [flange, bowl, sap, stream]
B.write_glow('kr_sap_tap', [
    {'what': 'sap surface', 'box': [-113, BY - 113, 126.5, 113, BY + 113, 127.5], 'up': 0.9},
    {'what': 'stream', 'box': [-9, BY - 9, 124, 9, BY + 9, 226]},
], objs)
B.export(os.path.join(KIT, 'work', 'kr_sap_tap', 'geometry.glb'), objs)
