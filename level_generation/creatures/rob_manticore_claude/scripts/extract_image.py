"""Write a GLB's embedded image to a PNG. Usage: extract_image.py <glb> <image index> <out png>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

Glb(sys.argv[1]).image(int(sys.argv[2])).save(sys.argv[3])
