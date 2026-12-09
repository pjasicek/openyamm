"""kr_cable_anchor (route BP): a cable anchor of intended view d06_v5 (the crown, four, 500 hit points): a verdigris
bell-shaped bollard with stepped shoulders and two curved side fins on a rounded square plinth, a cyan lamp boss low on
its front, a shackle ring on its dome, a bronze socket and the braided rope cable (64 thick) rising straight up to
2,528 (lane D's built cable stops 32 under the crown's 2,560 ceiling too). Only the cable's lowest eighth is built
and painted; the export repeats it. About 320 x 320 x 2,528. Writes work/kr_cable_anchor/geometry.glb and glow.json (the lens).
Usage: blender -b --factory-startup --python build_cable_anchor.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP, LZ = 2528.0, 118.0                         # the cable's top, the lamp's height
B.reset()
body = B.revolve_z('anchor', [(0, 40), (136, 40), (136, 64), (124, 76), (122, 170), (130, 182), (126, 196),
                              (104, 214), (100, 270), (108, 282), (104, 294), (84, 310), (78, 350), (60, 372),
                              (36, 384), (0, 388)], 48)
plinth = B.box('plinth', -160, -160, 0, 160, 160, 48)
B.finish_solid(plinth, bevel=12.0, segments=2)
B.boolean(body, plinth, 'UNION')
for side in (0, 180):
    fin = B.prism_xz('fin', [(100, 44), (164, 44), (164, 72), (148, 110), (130, 170), (112, 240), (96, 240)], -22, 22)
    B.place(fin, rot=(0, 0, side))
    B.boolean(body, fin, 'UNION')
boss = B.revolve_y('lamp', [(0, -100), (46, -100), (48, -130), (42, -138), (30, -140), (28, -142), (18, -150),
                            (0, -153)], 32, centre=(0, 0, LZ))
B.boolean(body, boss, 'UNION')
B.finish_solid(body, bevel=0)
shackle = B.torus('shackle', 44, 13, 32, 12)
B.place(shackle, rot=(90, 0, 0), loc=(0, 0, 420))
B.finish_solid(shackle, bevel=0)
socket = B.revolve_z('socket', [(0, 470), (22, 470), (32, 486), (42, 510), (42, 548), (35, 558), (0, 560)], 24)
B.finish_solid(socket, bevel=0)
# Painted as one short piece of cable (STUB) so the views show the anchor large; the export stage copies it seven
# times upward to 2,528 sharing its UVs (props.json `repeat_up`, scripts/blend_stage.py).
STUB = 556.0 + (TOP - 556.0) / 8
cable = [B.cylinder_rings('cable', 32, 556.0, STUB, 16, 62)]
B.finish_solid(cable[0], bevel=0)
objs = [body, shackle, socket] + cable
B.write_glow('kr_cable_anchor', [{'what': 'lamp lens', 'box': [-31, -154, LZ - 31, 31, -139.5, LZ + 31]}], objs)
B.export(os.path.join(KIT, 'work', 'kr_cable_anchor', 'geometry.glb'), objs)
