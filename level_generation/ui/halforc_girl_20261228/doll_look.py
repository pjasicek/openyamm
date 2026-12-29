"""usage: python doll_look.py <out.png> <layer dir ...>: every doll of girlb's layers in the poses A, B, C, enlarged."""
import os
import sys

from PIL import Image

HERE, TOOLS = os.getcwd(), '../mm6_doll_heads_20261219'
sys.path.insert(0, os.path.abspath(TOOLS))
os.chdir(TOOLS)
import doll

out, *folders = sys.argv[1:]
shown = [doll.pose_picture(41, os.path.join(HERE, f), None, p) for f in folders for p in 'ABC']
os.chdir(HERE)
sheet = Image.new('RGB', (len(shown) * 494, 1150))
for i, im in enumerate(shown):
    sheet.paste(im.crop((40, 90, 300, 700)).resize((490, 1150), Image.LANCZOS), (i * 494, 0))
sheet.save(out)
