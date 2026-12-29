"""usage: python ingame.py <dir with shot_*.png of all_poses.sh> <out.png>: the five weapon poses side by side."""
import sys

from PIL import Image, ImageDraw, ImageFont

folder, out = sys.argv[1:]
NAMES = {'none': 'no weapon', 'sword': 'sword', 'shield': 'sword and shield', 'two': 'two-handed sword',
         'dual': 'two swords'}
sheet = Image.new('RGB', (500 * len(NAMES), 990), (20, 20, 20))
draw, font = ImageDraw.Draw(sheet), ImageFont.truetype('arial.ttf', 24)
for i, (name, text) in enumerate(NAMES.items()):
    sheet.paste(Image.open(f'{folder}/shot_{name}.png').convert('RGB').crop((1740, 150, 2240, 1100)), (500 * i, 40))
    draw.text((500 * i + 10, 8), text, fill=(230, 230, 230), font=font)
sheet.save(out)
