"""Flat placeholder maps for geometry tests of the splice: work/test_maps_{basecolor,metal_rough,normal}.png."""
from pathlib import Path
from PIL import Image

W = Path(__file__).resolve().parents[1] / 'work'
Image.new('RGB', (64, 64), (110, 80, 70)).save(W / 'test_maps_basecolor.png')
Image.new('RGB', (64, 64), (0, 200, 0)).save(W / 'test_maps_metal_rough.png')
Image.new('RGB', (64, 64), (128, 128, 255)).save(W / 'test_maps_normal.png')
