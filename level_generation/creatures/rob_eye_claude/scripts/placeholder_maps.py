"""Flat placeholder maps (<prefix>_basecolor/_metal_rough/_normal.png) for motion tests before the paint lands.
Usage: placeholder_maps.py <prefix> <r> <g> <b>"""
import sys
from PIL import Image

prefix = sys.argv[1]
rgb = tuple(int(v) for v in sys.argv[2:5])
Image.new('RGB', (256, 256), rgb).save(prefix + '_basecolor.png')
Image.new('RGB', (256, 256), (255, 200, 0)).save(prefix + '_metal_rough.png')
Image.new('RGB', (256, 256), (128, 128, 255)).save(prefix + '_normal.png')
