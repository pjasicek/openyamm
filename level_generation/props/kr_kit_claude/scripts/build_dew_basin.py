"""kr_dew_basin (route BP): the dew basin of painting p05, a wide shallow bowl with a rolled rim on a slender fluted
pedestal and a round foot, 384 across and 224 tall, the water a disc just under the rim (painted with the rest; its
cyan is picked up as glow). Writes work/kr_dew_basin/geometry.glb.
Usage: blender -b --factory-startup --python build_dew_basin.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bp_lib as B  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B.reset()
# (r, z) from the foot's middle, up the outside, over the rim and down the inside of the bowl.
profile = [(0, 0), (100, 0), (104, 5), (102, 16), (88, 22), (64, 30), (40, 42), (32, 58), (28, 84), (27, 108),
           (31, 124), (36, 130), (31, 138), (40, 148), (70, 162), (110, 176), (150, 190), (178, 203), (190, 212),
           (192, 219), (188, 224), (180, 223), (174, 216), (150, 205), (100, 194), (50, 189), (0, 188)]
bowl = B.revolve_z('basin', profile, 48)
B.finish_solid(bowl, bevel=0)
water = B.revolve_z('water', [(0, 205), (170, 205), (170, 211), (0, 211)], 48)
B.finish_solid(water, bevel=0)
B.export(os.path.join(KIT, 'work', 'kr_dew_basin', 'geometry.glb'), [bowl, water])
