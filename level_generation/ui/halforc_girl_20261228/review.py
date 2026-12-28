"""Review sheet: portrait, the frame as the game shows it, head of the doll and the doll in its poses.

usage: python review.py <layer dir> <out.png>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE, TOOLS = os.getcwd(), '../mm6_doll_heads_20261219'
layers, out = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.path.insert(0, os.path.abspath(TOOLS))
os.chdir(TOOLS)
import doll  # noqa: E402
import portrait_frames as frames  # noqa: E402

poses = [doll.pose_picture(41, layers, None, p) for p in 'ABC']
os.chdir(HERE)
BACK, TEXT = (52, 48, 44), (230, 200, 60)
font = ImageFont.truetype('arialbd.ttf', 26)
master = Image.open('source/portrait_master.png').convert('RGB')
first = Image.fromarray(np.asarray(frames.lay(master, np.array([1, 1, 0, 0]))).astype(np.uint8), 'RGBA')
sheet = Image.new('RGB', (2560, 1010), BACK)
draw = ImageDraw.Draw(sheet)


def show(title, picture, x, size):
    draw.text((x + 6, 10), title, font=font, fill=TEXT)
    picture = picture.convert('RGBA').resize(size, Image.LANCZOS)
    sheet.paste(picture, (x, 50), picture)


show('Portrait (painting)', master, 10, (708, 948))
show('Portrait in the game (3x)', first, 730, (354, 474))
draw.text((736, 540), 'Doll, head', font=font, fill=TEXT)
sheet.paste(poses[0].crop((112, 100, 252, 268)).resize((354, 425), Image.LANCZOS), (730, 575))
for i, name in enumerate(('Doll, pose A', 'Doll, pose B', 'Doll, pose C')):
    draw.text((1106 + i * 485, 10), name, font=font, fill=TEXT)
    sheet.paste(poses[i].crop((45, 95, 300, 700)).resize((400, 949), Image.LANCZOS), (1100 + i * 485, 50))
sheet.save(out)
