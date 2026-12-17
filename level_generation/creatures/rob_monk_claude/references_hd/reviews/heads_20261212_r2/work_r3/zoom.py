import numpy as np
from PIL import Image, ImageFilter

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/01_front.png'
SETS = {'A': ROOT + 'rob_monk_claude/references_hd/head/01_front.png',
        'C': ROOT + 'rob_monk_claude/references_hd/head/tier_c/01_front.png'}
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'

bim = Image.open(BASE).convert('RGBA')
bed = np.array(bim.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float) > 20
box = (560, 560, 700, 670)
tiles = []
for s in ('A', 'C'):
    o = np.array(Image.open(SETS[s]).convert('RGB'))
    o[bed] = (0, 255, 0)
    for y in range(box[1], box[3], 10):
        o[y, box[0]:box[2]] = (o[y, box[0]:box[2]] * 0.6 + np.array([0, 160, 255]) * 0.4).astype(np.uint8)
    tiles.append(Image.fromarray(o).crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST))
sheet = Image.new('RGB', (tiles[0].width * 2 + 10, tiles[0].height))
sheet.paste(tiles[0], (0, 0))
sheet.paste(tiles[1], (tiles[0].width + 10, 0))
sheet.save(WORK + 'nose_mouth_AC.png')
