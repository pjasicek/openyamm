"""kr_wax_vat (route BP): a wax vat of D05's Wax works (lane D's request): a squat round ceramic vat on a foot ring,
two raised bronze bands and a thick rolled rim (its honeycomb relief and wax runs are painted), molten glowing wax
24 under the rim. About 584 x 584 x 288. Writes work/kr_wax_vat/geometry.glb and glow.json (the wax surface).
Usage: blender -b --factory-startup --python build_wax_vat.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B.reset()
vat = B.revolve_z('vat', [(0, 0), (240, 0), (248, 6), (250, 20), (244, 28), (256, 40), (272, 70), (280, 98),
                          (286, 104), (286, 126), (281, 132), (283, 168), (288, 174), (288, 194), (283, 200),
                          (282, 240), (286, 250), (290, 256), (292, 272), (288, 284), (278, 288), (262, 286),
                          (256, 276), (254, 264), (180, 264), (90, 264), (0, 264)], 56)
B.finish_solid(vat, bevel=0)
B.write_glow('kr_wax_vat', [{'what': 'molten wax', 'box': [-255, -255, 262, 255, 255, 266], 'up': 0.9}], [vat])
B.export(os.path.join(KIT, 'work', 'kr_wax_vat', 'geometry.glb'), [vat])
