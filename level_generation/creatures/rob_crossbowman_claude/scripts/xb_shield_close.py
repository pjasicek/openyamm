#!/usr/bin/env python3
"""Crossbowman (lane L6b): B's shield close-up sheet review/shield/shield_b_close.png: the review viewer's
b_stand_back shot (review/shots, l6_shots.sh) cropped round the shield and enlarged, beside the shield's face texture
(review/shield/shield_b_basecolor.png, xb_shield.py). (A Blender render of work/l6b/view3 would show the quiver,
which the engine and the viewer hide.)  Usage: xb_shield_close.py"""
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
shot = Image.open(HERE / 'review' / 'shots' / 'b_stand_back.png').convert('RGB')
crop = shot.crop((380, 80, 680, 380)).resize((640, 640), Image.Resampling.LANCZOS)
tex = Image.open(HERE / 'review' / 'shield' / 'shield_b_basecolor.png').convert('RGB')
face = tex.crop((0, 0, 718, 1024)).resize((449, 640), Image.Resampling.LANCZOS)
sheet = Image.new('RGB', (640 + 8 + face.width, 640 + 22), (28, 28, 28))
sheet.paste(crop, (0, 22))
sheet.paste(face, (648, 22))
d = ImageDraw.Draw(sheet)
d.text((4, 5), 'viewer b_stand_back (Standing 0), shield crop', fill=(255, 255, 160))
d.text((652, 5), 'shield face texture (stand-in paint)', fill=(255, 255, 160))
out = HERE / 'review' / 'shield' / 'shield_b_close.png'
sheet.save(out)
print('SHIELD CLOSE', out, sheet.size)
