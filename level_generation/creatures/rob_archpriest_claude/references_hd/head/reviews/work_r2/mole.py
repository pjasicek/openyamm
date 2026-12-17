from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head/'
W = R + 'reviews/work_r2/'
boxes = {'01_front': (440, 450, 840, 750), '03_left': (220, 400, 520, 700), '04_right': (760, 400, 1060, 700)}
out = Image.new('RGB', (1200, 450))
x = 0
for n, b in boxes.items():
    c = Image.open(R + n + '.png').convert('RGB').crop(b)
    c = c.resize((int(c.width * 1.5 * 0.75), int(c.height * 1.5 * 0.75)))
    out.paste(c, (x, 0))
    x += c.width + 10
out.save(W + 'mole.png')
# body master front head
b = Image.open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/clean/01_front.png')
print(b.size)
