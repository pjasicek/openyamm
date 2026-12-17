import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
WORK = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r2/'

box = (440, 400, 800, 800)
b = Image.open(BASE + '01_front.png').convert('RGBA')
bg = Image.new('RGBA', b.size, (128, 128, 128, 255))
bflat = Image.alpha_composite(bg, b).convert('RGB')
edges = bflat.convert('L').filter(ImageFilter.FIND_EDGES)
e = np.array(edges)
outs = [bflat.crop(box)]
for d in (A, C):
    p = Image.alpha_composite(bg, Image.open(d + '01_front.png').convert('RGBA')).convert('RGB')
    outs.append(p.crop(box))
    arr = np.array(p).astype(float) * 0.75
    m = e > 40
    arr[m] = (0, 255, 0)
    outs.append(Image.fromarray(arr.astype(np.uint8)).crop(box))
W = box[2] - box[0]
H = box[3] - box[1]
sheet = Image.new('RGB', (W * len(outs), H), (0, 0, 0))
for i, o in enumerate(outs):
    sheet.paste(o, (i * W, 0))
sheet = sheet.resize((sheet.width * 2 // 2, sheet.height))
# grid lines every 20 px with labels
dr = ImageDraw.Draw(sheet)
for y in range(0, H, 20):
    dr.line([(0, y), (6, y)], fill=(255, 255, 0))
    if y % 40 == 0:
        dr.text((8, y - 5), str(box[1] + y), fill=(255, 255, 0))
sheet.save(WORK + 'face_sheet.png')
print(sheet.size)
