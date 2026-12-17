"""Head multiview uploads in the body's order (front, left, back, right): the master profile (02, face to the image's
right, as the body's 04_right) is the right view; the left view is its mirror (the head is symmetric: hair ties both
sides). Writes uploads/head_{front,left,back,right}.png."""
from pathlib import Path

from PIL import Image, ImageOps

N = Path(__file__).resolve().parents[1]
H = N / 'references_hd' / 'head'
U = N / 'uploads'
Image.open(H / '00_front.png').save(U / 'head_front.png')
Image.open(H / '03_back.png').save(U / 'head_back.png')
prof = Image.open(H / '02_profile.png')
prof.save(U / 'head_right.png')
ImageOps.mirror(prof).save(U / 'head_left.png')
print('HEADVIEWS', sorted(p.name for p in U.glob('head_*.png')))
