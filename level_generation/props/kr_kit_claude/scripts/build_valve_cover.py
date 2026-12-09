"""kr_valve_cover (route BP): a coolant valve cover of D03's Coolant gallery (two at the channels, 80 hit points): a pale
alloy housing standing against the wall on a wider plinth, its top sloping back to the wall, a round domed hatch with
a riveted rim (the rivets are painted) and a hub, a four-spoke valve wheel on the hub, a framed cyan sight glass above
the hatch. Back flat at y = +80 (Blender +y is the back). About 384 x 178 x 384. Writes
work/kr_valve_cover/geometry.glb and glow.json (the glass).
Usage: blender -b --factory-startup --python build_valve_cover.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACK, HZ = 80.0, 180.0                         # the wall plane, the hatch's centre height
B.reset()
housing = B.prism_yz('housing', [(BACK, 44), (-36, 44), (-36, 336), (-22, 360), (20, 378), (BACK, 384)], -168, 168)
B.finish_solid(housing, bevel=4.0)
plinth = B.box('plinth', -192, -64, 0, 192, BACK, 46)
B.finish_solid(plinth, bevel=6.0)
B.boolean(housing, plinth, 'UNION')
hatch = B.revolve_y('hatch', [(0, -30), (112, -30), (112, -38), (118, -42), (118, -50), (106, -54), (90, -62),
                              (62, -70), (32, -74), (0, -75)], 48, centre=(0, 0, HZ))
B.boolean(housing, hatch, 'UNION')
hub = B.revolve_y('hub', [(0, -68), (20, -68), (20, -90), (14, -95), (0, -95)], 20, centre=(0, 0, HZ))
B.boolean(housing, hub, 'UNION')
frame = B.box('frame', -100, -46, 298, 100, -30, 328)
B.boolean(housing, frame, 'UNION')
glass = B.box('glass', -88, -49, 304, 88, -40, 322)
B.boolean(housing, glass, 'UNION')
B.finish_solid(housing, bevel=0)
wheel = B.torus('wheel', 70, 8, 36, 8)
B.place(wheel, rot=(90, 0, 0), loc=(0, -88, HZ))
for spoke in (B.box('spoke', -70, -92, HZ - 5, 70, -84, HZ + 5), B.box('spoke', -5, -92, HZ - 70, 5, -84, HZ + 70)):
    B.boolean(wheel, spoke, 'UNION')
B.finish_solid(wheel, bevel=0)
objs = [housing, wheel]
B.write_glow('kr_valve_cover', [{'what': 'sight glass', 'box': [-88, -49.5, 304, 88, -48.5, 322]}], objs)
B.export(os.path.join(KIT, 'work', 'kr_valve_cover', 'geometry.glb'), objs)
