from PIL import Image, ImageDraw

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head/'
W = R + 'reviews/work_r2/'
boxes = {'01_front': (420, 330, 860, 740), '03_left': (200, 330, 640, 740), '04_right': (640, 330, 1080, 740)}
out = Image.new('RGB', (440 * 3, 410), (0, 0, 0))
for i, (n, b) in enumerate(boxes.items()):
    im = Image.open(R + n + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (90, 90, 90, 255))
    bg.alpha_composite(im)
    c = bg.convert('RGB').crop(b)
    d = ImageDraw.Draw(c)
    for y in range(350, 740, 25):
        yy = y - b[1]
        col = (0, 255, 255) if y % 50 == 0 else (0, 110, 110)
        d.line([(0, yy), (440, yy)], fill=col)
        if y % 50 == 0:
            d.text((2, yy + 1), str(y), fill=(255, 255, 0))
    out.paste(c, (i * 440, 0))
out.save(W + 'face_grid.png')
