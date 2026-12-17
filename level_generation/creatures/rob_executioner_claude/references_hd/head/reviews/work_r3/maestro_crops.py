from PIL import Image
import os

SRC = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1024/stand'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head/reviews/work_r3'

tiles = []
for i in range(3):
    im = Image.open(os.path.join(SRC, f'xm1024sa{i}.png')).convert('RGBA')
    print(i, im.size, im.mode)
    crop = im.crop((40, 35, 200, 135))
    big = crop.resize((crop.width * 6, crop.height * 6), Image.NEAREST)
    bg = Image.new('RGBA', big.size, (128, 128, 128, 255))
    bg.alpha_composite(big)
    bg.convert('RGB').save(os.path.join(OUT, f'maestro_sa{i}_x6.png'))
    tiles.append(bg)

# Eye/flame colour sample in front view
im = Image.open(os.path.join(SRC, 'xm1024sa0.png')).convert('RGBA')
px = im.load()
hot = []
for y in range(35, 135):
    for x in range(40, 200):
        r, g, b, a = px[x, y]
        if a > 0 and r > 200 and g > 100 and b < 120:
            hot.append((x, y, r, g, b))
print('hot px in sa0', len(hot))
for h in hot[:60]:
    print(h)
