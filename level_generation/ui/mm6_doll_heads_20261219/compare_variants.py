"""Side-by-side sheet of doll.py variants: python compare_variants.py <row> <out.png> <work dir>..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import conform, doll, poses

row, out, dirs = int(sys.argv[1]), sys.argv[2], [Path(d) for d in sys.argv[3:]]
point = conform.original_points(row)
names = poses.assets(row)
portrait = doll.portrait_name(row)
columns = [('alt', doll.pose_picture(row, dirs[0] / 'base', point, 'A'))]
columns += [(d.name.split('_')[-1].replace('orig', 's2'), doll.pose_picture(row, d / 'fitted', point, 'A')) for d in dirs]
bod_x, bod_y = point
zoom = []
for label, picture in columns:
    head = picture.crop((135, 95, 225, 203)).resize((300, 360), Image.LANCZOS)
    zoom.append(head)
face = doll.on_grey(Image.open(poses.ICONS / f'{portrait}01.png').convert('RGBA'), (52, 48, 44)).resize((270, 360))
width = 280 + len(columns) * 360
sheet = Image.new('RGB', (width, 756 + 400), (25, 25, 25))
sheet.paste(face, (0, 0))
draw = ImageDraw.Draw(sheet)
for i, ((label, picture), head) in enumerate(zip(columns, zoom)):
    x = 280 + i * 360
    sheet.paste(picture.crop((0, 0, 350, 756)), (x, 0))
    sheet.paste(head, (x + 25, 770))
    draw.text((x + 10, 10), label, fill=(255, 255, 0))
sheet.save(out)
print(out)
